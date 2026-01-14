"""
S3 管理模組
封裝所有 S3 操作功能
"""
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
import os
from logger_config import logger
from config_manager import config_manager

class S3ManagerException(Exception):
    """S3 管理器自訂例外"""
    pass

class S3Manager:
    """S3 管理類別"""
    
    def __init__(self, endpoint_url=None):
        """
        初始化 S3 管理器
        
        Args:
            endpoint_url: LocalStack endpoint URL，若為 None 則從配置讀取
        """
        # 讀取配置
        self.use_localstack = config_manager.is_localstack_mode()
        self.use_iam_role = config_manager.get('use_iam_role', False)
        self.region = config_manager.get('region', 'us-east-1')
        self.aws_access_key_id = config_manager.get('aws_access_key_id', 'test')
        self.aws_secret_access_key = config_manager.get('aws_secret_access_key', 'test')
        
        # 只在 LocalStack 模式下使用 endpoint_url
        if self.use_localstack:
            if endpoint_url is None:
                endpoint_url = config_manager.get('endpoint_url', 'http://localhost:4566')
            self.endpoint_url = endpoint_url
        else:
            self.endpoint_url = None  # AWS S3 不使用 endpoint_url
        
        # 建立 S3 客戶端參數
        client_params = {
            'service_name': 's3',
            'region_name': self.region
        }
        
        # 只在非 IAM Role 模式下才提供憑證
        if not self.use_iam_role:
            client_params['aws_access_key_id'] = self.aws_access_key_id
            client_params['aws_secret_access_key'] = self.aws_secret_access_key
        
        # 只在 LocalStack 模式下設定 endpoint_url 和特殊配置
        if self.use_localstack and self.endpoint_url:
            client_params['endpoint_url'] = self.endpoint_url
            client_params['config'] = Config(s3={'addressing_style': 'path'})
        
        # 建立 S3 客戶端
        try:
            self.s3_client = boto3.client(**client_params)
            
            # 組合模式資訊
            if self.use_localstack:
                mode_info = f"LocalStack ({self.endpoint_url})"
            elif self.use_iam_role:
                mode_info = f"AWS S3 ({self.region}) - IAM Role"
            else:
                mode_info = f"AWS S3 ({self.region}) - 明文憑證"
            
            logger.info(f"S3 客戶端初始化成功: {mode_info}")
        except Exception as e:
            logger.error(f"S3 客戶端初始化失敗: {e}")
            raise S3ManagerException(f"無法連接到 S3 服務: {e}")
    
    def _handle_response(self, success, message, data=None):
        """
        統一的回應格式
        
        Args:
            success: 操作是否成功
            message: 訊息
            data: 額外資料
        
        Returns:
            dict: 格式化的回應
        """
        return {
            "success": success,
            "message": message,
            "data": data
        }
    
    # ==================== Bucket 管理 ====================
    
    def list_buckets(self):
        """
        列出所有 buckets
        
        Returns:
            dict: 包含 bucket 列表的回應
        """
        try:
            response = self.s3_client.list_buckets()
            buckets = [
                {
                    "name": bucket['Name'],
                    "creation_date": bucket['CreationDate'].isoformat()
                }
                for bucket in response.get('Buckets', [])
            ]
            logger.info(f"成功列出 {len(buckets)} 個 buckets")
            return self._handle_response(True, f"找到 {len(buckets)} 個 buckets", buckets)
        except ClientError as e:
            error_msg = f"列出 buckets 失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def create_bucket(self, bucket_name):
        """
        創建 bucket
        
        Args:
            bucket_name: bucket 名稱
        
        Returns:
            dict: 操作結果
        """
        try:
            self.s3_client.create_bucket(Bucket=bucket_name)
            logger.info(f"成功創建 bucket: {bucket_name}")
            return self._handle_response(True, f"成功創建 bucket: {bucket_name}", {"bucket_name": bucket_name})
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'BucketAlreadyExists' or error_code == 'BucketAlreadyOwnedByYou':
                error_msg = f"Bucket 已存在: {bucket_name}"
            else:
                error_msg = f"創建 bucket 失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def delete_bucket(self, bucket_name, force=False):
        """
        刪除 bucket
        
        Args:
            bucket_name: bucket 名稱
            force: 是否強制刪除（先清空內容）
        
        Returns:
            dict: 操作結果
        """
        try:
            # 如果 force 為 True，先刪除所有物件
            if force:
                objects = self.list_objects(bucket_name)
                if objects['success'] and objects['data']:
                    for obj in objects['data']:
                        self.delete_object(bucket_name, obj['key'])
            
            self.s3_client.delete_bucket(Bucket=bucket_name)
            logger.info(f"成功刪除 bucket: {bucket_name}")
            return self._handle_response(True, f"成功刪除 bucket: {bucket_name}")
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchBucket':
                error_msg = f"Bucket 不存在: {bucket_name}"
            elif error_code == 'BucketNotEmpty':
                error_msg = f"Bucket 不是空的，無法刪除: {bucket_name}"
            else:
                error_msg = f"刪除 bucket 失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def bucket_exists(self, bucket_name):
        """
        檢查 bucket 是否存在
        
        Args:
            bucket_name: bucket 名稱
        
        Returns:
            bool: bucket 是否存在
        """
        try:
            self.s3_client.head_bucket(Bucket=bucket_name)
            return True
        except ClientError:
            return False
    
    # ==================== 檔案操作 ====================
    
    def upload_file(self, file_path, bucket_name, object_name=None):
        """
        上傳檔案到 S3
        
        Args:
            file_path: 本地檔案路徑
            bucket_name: bucket 名稱
            object_name: S3 物件名稱（若為 None 則使用檔名）
        
        Returns:
            dict: 操作結果
        """
        if object_name is None:
            object_name = os.path.basename(file_path)
        
        try:
            self.s3_client.upload_file(file_path, bucket_name, object_name)
            logger.info(f"成功上傳檔案: {file_path} -> s3://{bucket_name}/{object_name}")
            return self._handle_response(
                True, 
                f"成功上傳檔案: {object_name}",
                {"bucket": bucket_name, "key": object_name}
            )
        except ClientError as e:
            error_msg = f"上傳檔案失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
        except FileNotFoundError:
            error_msg = f"檔案不存在: {file_path}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def upload_folder(self, folder_path, bucket_name, prefix=""):
        """
        批次上傳資料夾
        
        Args:
            folder_path: 資料夾路徑
            bucket_name: bucket 名稱
            prefix: S3 前綴（資料夾路徑）
        
        Returns:
            dict: 操作結果
        """
        uploaded_files = []
        failed_files = []
        
        try:
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    local_path = os.path.join(root, file)
                    relative_path = os.path.relpath(local_path, folder_path)
                    s3_key = os.path.join(prefix, relative_path).replace('\\', '/')
                    
                    result = self.upload_file(local_path, bucket_name, s3_key)
                    if result['success']:
                        uploaded_files.append(s3_key)
                    else:
                        failed_files.append(s3_key)
            
            logger.info(f"批次上傳完成: 成功 {len(uploaded_files)}, 失敗 {len(failed_files)}")
            return self._handle_response(
                True,
                f"上傳完成: 成功 {len(uploaded_files)} 個檔案，失敗 {len(failed_files)} 個檔案",
                {"uploaded": uploaded_files, "failed": failed_files}
            )
        except Exception as e:
            error_msg = f"批次上傳失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def download_file(self, bucket_name, object_name, local_path):
        """
        從 S3 下載檔案
        
        Args:
            bucket_name: bucket 名稱
            object_name: S3 物件名稱
            local_path: 本地儲存路徑
        
        Returns:
            dict: 操作結果
        """
        try:
            # 確保目錄存在
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            self.s3_client.download_file(bucket_name, object_name, local_path)
            logger.info(f"成功下載檔案: s3://{bucket_name}/{object_name} -> {local_path}")
            return self._handle_response(
                True,
                f"成功下載檔案: {object_name}",
                {"local_path": local_path}
            )
        except ClientError as e:
            error_msg = f"下載檔案失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def list_objects(self, bucket_name, prefix="", max_keys=1000):
        """
        列出 bucket 中的物件
        
        Args:
            bucket_name: bucket 名稱
            prefix: 前綴過濾
            max_keys: 最大返回數量
        
        Returns:
            dict: 包含物件列表的回應
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=bucket_name,
                Prefix=prefix,
                MaxKeys=max_keys
            )
            
            objects = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    objects.append({
                        "key": obj['Key'],
                        "size": obj['Size'],
                        "last_modified": obj['LastModified'].isoformat()
                    })
            
            logger.info(f"列出 {len(objects)} 個物件 from {bucket_name}")
            return self._handle_response(
                True,
                f"找到 {len(objects)} 個檔案",
                objects
            )
        except ClientError as e:
            error_msg = f"列出物件失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def search_objects(self, bucket_name, keyword):
        """
        搜尋物件（前綴匹配）
        
        Args:
            bucket_name: bucket 名稱
            keyword: 搜尋關鍵字
        
        Returns:
            dict: 匹配的物件列表
        """
        all_objects = self.list_objects(bucket_name)
        if not all_objects['success']:
            return all_objects
        
        matched = [
            obj for obj in all_objects['data']
            if keyword.lower() in obj['key'].lower()
        ]
        
        return self._handle_response(
            True,
            f"找到 {len(matched)} 個匹配的檔案",
            matched
        )
    
    def delete_object(self, bucket_name, object_name):
        """
        刪除物件
        
        Args:
            bucket_name: bucket 名稱
            object_name: 物件名稱
        
        Returns:
            dict: 操作結果
        """
        try:
            self.s3_client.delete_object(Bucket=bucket_name, Key=object_name)
            logger.info(f"成功刪除物件: s3://{bucket_name}/{object_name}")
            return self._handle_response(True, f"成功刪除檔案: {object_name}")
        except ClientError as e:
            error_msg = f"刪除物件失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def get_object_info(self, bucket_name, object_name):
        """
        取得物件資訊
        
        Args:
            bucket_name: bucket 名稱
            object_name: 物件名稱
        
        Returns:
            dict: 物件資訊
        """
        try:
            response = self.s3_client.head_object(Bucket=bucket_name, Key=object_name)
            info = {
                "size": response['ContentLength'],
                "last_modified": response['LastModified'].isoformat(),
                "content_type": response.get('ContentType', 'unknown')
            }
            return self._handle_response(True, "取得物件資訊成功", info)
        except ClientError as e:
            error_msg = f"取得物件資訊失敗: {e}"
            logger.error(error_msg)
            return self._handle_response(False, error_msg)
    
    def get_bucket_size(self, bucket_name):
        """
        計算 bucket 總大小
        
        Args:
            bucket_name: bucket 名稱
        
        Returns:
            int: bucket 大小（bytes）
        """
        objects = self.list_objects(bucket_name)
        if not objects['success']:
            return 0
        
        total_size = sum(obj['size'] for obj in objects['data'])
        return total_size

# 建立全域 S3 管理器實例
s3_manager = S3Manager()
