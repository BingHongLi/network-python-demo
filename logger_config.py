"""
日誌配置模組
設定系統日誌記錄，同時輸出到控制台和檔案
"""
import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger(name='s3_manager', log_dir='logs', log_file='s3_manager.log'):
    """
    設定並返回 logger 實例
    
    Args:
        name: logger 名稱
        log_dir: 日誌目錄
        log_file: 日誌檔案名稱
    
    Returns:
        logging.Logger: 配置好的 logger 實例
    """
    # 建立日誌目錄
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 建立 logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # 避免重複添加 handler
    if logger.handlers:
        return logger
    
    # 日誌格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台 handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 檔案 handler（帶輪替）
    log_path = os.path.join(log_dir, log_file)
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=5*1024*1024,  # 5MB
        backupCount=3,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger

# 建立全域 logger
logger = setup_logger()
