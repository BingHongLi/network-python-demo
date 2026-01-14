"""
配置管理模組
管理系統配置的讀取和儲存，支援環境變數和模式切換
"""
import json
import os
from dotenv import load_dotenv
from logger_config import logger

# 載入 .env 檔案
load_dotenv()

class ConfigManager:
    """配置管理類別"""
    
    def __init__(self, config_file='config.json'):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置檔案路徑
        """
        self.config_file = config_file
        
        # 從環境變數讀取模式
        self.env_mode = os.getenv('ENV_MODE', 'local').lower()
        
        # 根據環境模式設定預設配置
        if self.env_mode == 'aws':
            # AWS S3 模式
            # 檢查是否提供了 AWS 憑證
            aws_access_key = os.getenv('AWS_ACCESS_KEY_ID', '')
            aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY', '')
            
            # 如果未提供憑證，則使用 IAM Role 模式
            use_iam_role = not bool(aws_access_key)
            
            self.default_config = {
                "env_mode": "aws",
                "endpoint_url": None,  # AWS S3 不需要 endpoint_url
                "region": os.getenv('AWS_REGION', 'ap-northeast-1'),
                "aws_access_key_id": aws_access_key,
                "aws_secret_access_key": aws_secret_key,
                "use_iam_role": use_iam_role,
                "use_localstack": False,
                "favorite_buckets": [],
                "default_upload_path": "uploads/",
                "default_download_path": "downloads/"
            }
        else:
            # LocalStack 模式（預設）
            self.default_config = {
                "env_mode": "local",
                "endpoint_url": os.getenv('LOCALSTACK_ENDPOINT', 'http://localhost:4566'),
                "region": os.getenv('LOCALSTACK_REGION', 'us-east-1'),
                "aws_access_key_id": "test",
                "aws_secret_access_key": "test",
                "use_iam_role": False,
                "use_localstack": True,
                "favorite_buckets": [],
                "default_upload_path": "uploads/",
                "default_download_path": "downloads/"
            }
        
        self.config = self.load_config()
    
    def load_config(self):
        """
        載入配置檔案，如果不存在則使用預設配置
        
        Returns:
            dict: 配置字典
        """
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                logger.info(f"配置檔案載入成功: {self.config_file}")
                return config
            except Exception as e:
                logger.error(f"載入配置檔案失敗: {e}")
                return self.default_config.copy()
        else:
            # 在容器環境中（ENV_MODE=aws），直接使用預設配置而不嘗試寫入文件
            if self.env_mode == 'aws':
                logger.info("AWS 模式：使用預設配置（不寫入配置檔案）")
                return self.default_config.copy()
            else:
                logger.info("配置檔案不存在，建立預設配置")
                self.save_config(self.default_config)
                return self.default_config.copy()
    
    def save_config(self, config=None):
        """
        儲存配置到檔案
        
        Args:
            config: 要儲存的配置字典，如果為 None 則儲存當前配置
        
        Returns:
            bool: 儲存是否成功
        """
        if config is None:
            config = self.config
        
        # 在 AWS 模式下，如果配置文件不存在，不嘗試創建（容器環境優化）
        if self.env_mode == 'aws' and not os.path.exists(self.config_file):
            logger.info("AWS 模式：跳過配置文件寫入（容器環境）")
            return True
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            logger.info(f"配置已儲存到: {self.config_file}")
            return True
        except Exception as e:
            logger.warning(f"儲存配置失敗（非致命錯誤）: {e}")
            return False
    
    def get(self, key, default=None):
        """
        取得配置值
        
        Args:
            key: 配置鍵
            default: 預設值
        
        Returns:
            配置值
        """
        return self.config.get(key, default)
    
    def set(self, key, value):
        """
        設定配置值並儲存
        
        Args:
            key: 配置鍵
            value: 配置值
        
        Returns:
            bool: 設定是否成功
        """
        self.config[key] = value
        return self.save_config()
    
    def add_favorite_bucket(self, bucket_name):
        """
        新增常用 bucket
        
        Args:
            bucket_name: bucket 名稱
        """
        if bucket_name not in self.config['favorite_buckets']:
            self.config['favorite_buckets'].append(bucket_name)
            self.save_config()
            logger.info(f"已新增常用 bucket: {bucket_name}")
    
    def remove_favorite_bucket(self, bucket_name):
        """
        移除常用 bucket
        
        Args:
            bucket_name: bucket 名稱
        """
        if bucket_name in self.config['favorite_buckets']:
            self.config['favorite_buckets'].remove(bucket_name)
            self.save_config()
            logger.info(f"已移除常用 bucket: {bucket_name}")
    
    def switch_to_localstack(self, endpoint_url=None):
        """
        切換到 LocalStack 模式
        
        Args:
            endpoint_url: LocalStack endpoint URL，若為 None 則使用預設值
        """
        self.config['env_mode'] = 'local'
        self.config['use_localstack'] = True
        self.config['endpoint_url'] = endpoint_url or 'http://localhost:4566'
        self.config['region'] = 'us-east-1'
        self.config['aws_access_key_id'] = 'test'
        self.config['aws_secret_access_key'] = 'test'
        self.save_config()
        logger.info(f"已切換到 LocalStack 模式: {self.config['endpoint_url']}")
    
    def switch_to_aws(self, region=None, access_key_id=None, secret_access_key=None):
        """
        切換到真實 AWS S3 模式
        
        Args:
            region: AWS region
            access_key_id: AWS access key（若不提供則使用 IAM Role）
            secret_access_key: AWS secret key
        """
        self.config['env_mode'] = 'aws'
        self.config['use_localstack'] = False
        self.config['endpoint_url'] = None
        
        if region:
            self.config['region'] = region
        
        # 如果提供了憑證，則使用明文憑證模式
        if access_key_id:
            self.config['aws_access_key_id'] = access_key_id
            self.config['use_iam_role'] = False
            if secret_access_key:
                self.config['aws_secret_access_key'] = secret_access_key
        else:
            # 未提供憑證，使用 IAM Role 模式
            self.config['aws_access_key_id'] = ''
            self.config['aws_secret_access_key'] = ''
            self.config['use_iam_role'] = True
        
        self.save_config()
        auth_mode = "IAM Role" if self.config.get('use_iam_role', False) else "明文憑證"
        logger.info(f"已切換到 AWS S3 模式: region={self.config['region']}, 認證方式={auth_mode}")
    
    def switch_to_aws_iam(self, region=None):
        """
        切換到 AWS S3 模式（使用 IAM Role 自動授權）
        
        Args:
            region: AWS region
        """
        self.config['env_mode'] = 'aws'
        self.config['use_localstack'] = False
        self.config['endpoint_url'] = None
        self.config['aws_access_key_id'] = ''
        self.config['aws_secret_access_key'] = ''
        self.config['use_iam_role'] = True
        
        if region:
            self.config['region'] = region
        
        self.save_config()
        logger.info(f"已切換到 AWS S3 模式（IAM Role）: region={self.config['region']}")
    
    def is_localstack_mode(self):
        """
        檢查是否為 LocalStack 模式
        
        Returns:
            bool: 是否為 LocalStack 模式
        """
        return self.config.get('use_localstack', self.config.get('env_mode') == 'local')

# 建立全域配置管理器實例
config_manager = ConfigManager()
