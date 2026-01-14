"""
Flask Web 應用 - S3 檔案管理系統
提供 Web UI 介面和 REST API
"""
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from werkzeug.utils import secure_filename
import os
import tempfile
from s3_manager import s3_manager, S3ManagerException
from config_manager import config_manager
from logger_config import logger

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB 上傳限制
app.config['UPLOAD_FOLDER'] = 'uploads'

# 確保上傳目錄存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ==================== 頁面路由 ====================

@app.route('/')
def index():
    """首頁 - Dashboard"""
    try:
        # 取得 bucket 統計
        buckets_result = s3_manager.list_buckets()
        bucket_count = len(buckets_result['data']) if buckets_result['success'] else 0
        
        # 檢查連線狀態
        connection_status = "已連接" if buckets_result['success'] else "未連接"
        
        return render_template('index.html', 
                             bucket_count=bucket_count,
                             connection_status=connection_status,
                             endpoint_url=config_manager.get('endpoint_url'))
    except Exception as e:
        logger.error(f"首頁載入錯誤: {e}")
        return render_template('index.html', 
                             bucket_count=0,
                             connection_status="錯誤",
                             endpoint_url=config_manager.get('endpoint_url'))

@app.route('/buckets')
def buckets_page():
    """Bucket 管理頁面"""
    return render_template('buckets.html')

@app.route('/browser/<bucket_name>')
def browser_page(bucket_name):
    """檔案瀏覽器頁面"""
    return render_template('browser.html', bucket_name=bucket_name)

@app.route('/upload')
def upload_page():
    """上傳頁面"""
    return render_template('upload.html')

@app.route('/settings')
def settings_page():
    """設定頁面"""
    return render_template('settings.html')

# ==================== Bucket API ====================

@app.route('/api/buckets', methods=['GET'])
def api_list_buckets():
    """API: 列出所有 buckets"""
    try:
        result = s3_manager.list_buckets()
        return jsonify(result)
    except Exception as e:
        logger.error(f"API 錯誤 (list_buckets): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/buckets', methods=['POST'])
def api_create_bucket():
    """API: 創建 bucket"""
    try:
        data = request.get_json()
        bucket_name = data.get('bucket_name')
        
        if not bucket_name:
            return jsonify({"success": False, "message": "缺少 bucket 名稱"}), 400
        
        result = s3_manager.create_bucket(bucket_name)
        return jsonify(result)
    except Exception as e:
        logger.error(f"API 錯誤 (create_bucket): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/buckets/<bucket_name>', methods=['DELETE'])
def api_delete_bucket(bucket_name):
    """API: 刪除 bucket"""
    try:
        force = request.args.get('force', 'false').lower() == 'true'
        result = s3_manager.delete_bucket(bucket_name, force=force)
        return jsonify(result)
    except Exception as e:
        logger.error(f"API 錯誤 (delete_bucket): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# ==================== 檔案 API ====================

@app.route('/api/files/<bucket_name>', methods=['GET'])
def api_list_files(bucket_name):
    """API: 列出 bucket 中的檔案"""
    try:
        prefix = request.args.get('prefix', '')
        keyword = request.args.get('keyword', '')
        
        if keyword:
            result = s3_manager.search_objects(bucket_name, keyword)
        else:
            result = s3_manager.list_objects(bucket_name, prefix=prefix)
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"API 錯誤 (list_files): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/upload/single', methods=['POST'])
def api_upload_single():
    """API: 單一檔案上傳"""
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "message": "沒有選擇檔案"}), 400
        
        file = request.files['file']
        bucket_name = request.form.get('bucket_name')
        object_name = request.form.get('object_name', file.filename)
        
        if not bucket_name:
            return jsonify({"success": False, "message": "缺少 bucket 名稱"}), 400
        
        if file.filename == '':
            return jsonify({"success": False, "message": "檔案名稱為空"}), 400
        
        # 儲存到暫存目錄
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)
        
        # 上傳到 S3
        result = s3_manager.upload_file(temp_path, bucket_name, object_name)
        
        # 刪除暫存檔案
        os.remove(temp_path)
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"API 錯誤 (upload_single): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/upload/batch', methods=['POST'])
def api_upload_batch():
    """API: 批次上傳"""
    try:
        if 'files[]' not in request.files:
            return jsonify({"success": False, "message": "沒有選擇檔案"}), 400
        
        files = request.files.getlist('files[]')
        bucket_name = request.form.get('bucket_name')
        prefix = request.form.get('prefix', '')
        
        if not bucket_name:
            return jsonify({"success": False, "message": "缺少 bucket 名稱"}), 400
        
        uploaded = []
        failed = []
        
        for file in files:
            if file.filename == '':
                continue
            
            try:
                filename = secure_filename(file.filename)
                temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(temp_path)
                
                object_name = os.path.join(prefix, filename).replace('\\', '/')
                result = s3_manager.upload_file(temp_path, bucket_name, object_name)
                
                os.remove(temp_path)
                
                if result['success']:
                    uploaded.append(filename)
                else:
                    failed.append(filename)
            except Exception as e:
                logger.error(f"批次上傳單一檔案錯誤: {e}")
                failed.append(filename)
        
        return jsonify({
            "success": True,
            "message": f"上傳完成: 成功 {len(uploaded)} 個，失敗 {len(failed)} 個",
            "data": {"uploaded": uploaded, "failed": failed}
        })
    except Exception as e:
        logger.error(f"API 錯誤 (upload_batch): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/download/<bucket_name>/<path:object_name>')
def api_download_file(bucket_name, object_name):
    """API: 下載檔案"""
    try:
        # 下載到暫存目錄
        temp_file = tempfile.NamedTemporaryFile(delete=False)
        temp_path = temp_file.name
        temp_file.close()
        
        result = s3_manager.download_file(bucket_name, object_name, temp_path)
        
        if result['success']:
            # 取得原始檔名
            filename = os.path.basename(object_name)
            return send_file(temp_path, as_attachment=True, download_name=filename)
        else:
            return jsonify(result), 404
    except Exception as e:
        logger.error(f"API 錯誤 (download_file): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/files/<bucket_name>/<path:object_name>', methods=['DELETE'])
def api_delete_file(bucket_name, object_name):
    """API: 刪除檔案"""
    try:
        result = s3_manager.delete_object(bucket_name, object_name)
        return jsonify(result)
    except Exception as e:
        logger.error(f"API 錯誤 (delete_file): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# ==================== 配置 API ====================

@app.route('/api/config', methods=['GET'])
def api_get_config():
    """API: 取得配置"""
    try:
        return jsonify({
            "success": True,
            "data": config_manager.config
        })
    except Exception as e:
        logger.error(f"API 錯誤 (get_config): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/config', methods=['PUT'])
def api_update_config():
    """API: 更新配置"""
    try:
        data = request.get_json()
        
        for key, value in data.items():
            config_manager.set(key, value)
        
        return jsonify({
            "success": True,
            "message": "配置更新成功"
        })
    except Exception as e:
        logger.error(f"API 錯誤 (update_config): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/config/switch-mode', methods=['POST'])
def api_switch_mode():
    """API: 切換環境模式"""
    global s3_manager
    try:
        data = request.get_json()
        mode = data.get('mode', '').lower()
        
        if mode == 'localstack':
            config_manager.switch_to_localstack()
            # 重新初始化 S3 管理器
            from s3_manager import S3Manager
            s3_manager = S3Manager()
            return jsonify({
                "success": True,
                "message": "已切換到 LocalStack 模式"
            })
        elif mode == 'aws':
            config_manager.switch_to_aws()
            # 重新初始化 S3 管理器
            from s3_manager import S3Manager
            s3_manager = S3Manager()
            return jsonify({
                "success": True,
                "message": "已切換到 AWS S3 模式"
            })
        else:
            return jsonify({
                "success": False,
                "message": "無效的模式"
            }), 400
    except Exception as e:
        logger.error(f"API 錯誤 (switch_mode): {e}")
        return jsonify({"success": False, "message": str(e)}), 500

# ==================== 錯誤處理 ====================

@app.errorhandler(404)
def not_found(e):
    """404 錯誤處理"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    """500 錯誤處理"""
    logger.error(f"伺服器錯誤: {e}")
    return render_template('500.html'), 500

# ==================== 主程式 ====================

if __name__ == '__main__':
    logger.info("啟動 S3 檔案管理系統 Web 應用")
    app.run(host='0.0.0.0', port=8080, debug=True)
