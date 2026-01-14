"""
測試 IAM Role 配置功能
"""
import os
import sys

# 設定環境變數來測試不同模式
print("=" * 60)
print("測試 1: LocalStack 模式")
print("=" * 60)

os.environ['ENV_MODE'] = 'local'
if 'AWS_ACCESS_KEY_ID' in os.environ:
    del os.environ['AWS_ACCESS_KEY_ID']
if 'AWS_SECRET_ACCESS_KEY' in os.environ:
    del os.environ['AWS_SECRET_ACCESS_KEY']

# 重新載入模組
if 'config_manager' in sys.modules:
    del sys.modules['config_manager']
if 's3_manager' in sys.modules:
    del sys.modules['s3_manager']

from config_manager import config_manager

print(f"環境模式: {config_manager.get('env_mode')}")
print(f"使用 LocalStack: {config_manager.get('use_localstack')}")
print(f"使用 IAM Role: {config_manager.get('use_iam_role')}")
print(f"Region: {config_manager.get('region')}")
print(f"Endpoint: {config_manager.get('endpoint_url')}")

print("\n" + "=" * 60)
print("測試 2: AWS 模式 - IAM Role（無憑證）")
print("=" * 60)

os.environ['ENV_MODE'] = 'aws'
os.environ['AWS_REGION'] = 'ap-northeast-1'
if 'AWS_ACCESS_KEY_ID' in os.environ:
    del os.environ['AWS_ACCESS_KEY_ID']
if 'AWS_SECRET_ACCESS_KEY' in os.environ:
    del os.environ['AWS_SECRET_ACCESS_KEY']

# 重新載入模組
if 'config_manager' in sys.modules:
    del sys.modules['config_manager']
if 's3_manager' in sys.modules:
    del sys.modules['s3_manager']

from config_manager import ConfigManager
cm_iam = ConfigManager()

print(f"環境模式: {cm_iam.get('env_mode')}")
print(f"使用 LocalStack: {cm_iam.get('use_localstack')}")
print(f"使用 IAM Role: {cm_iam.get('use_iam_role')}")
print(f"Region: {cm_iam.get('region')}")
print(f"Access Key ID: {'(未設定)' if not cm_iam.get('aws_access_key_id') else '(已設定)'}")

print("\n" + "=" * 60)
print("測試 3: AWS 模式 - 明文憑證")
print("=" * 60)

os.environ['ENV_MODE'] = 'aws'
os.environ['AWS_REGION'] = 'ap-northeast-1'
os.environ['AWS_ACCESS_KEY_ID'] = 'test-access-key'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'test-secret-key'

# 重新載入模組
if 'config_manager' in sys.modules:
    del sys.modules['config_manager']
if 's3_manager' in sys.modules:
    del sys.modules['s3_manager']

from config_manager import ConfigManager as CM3
cm_cred = CM3()

print(f"環境模式: {cm_cred.get('env_mode')}")
print(f"使用 LocalStack: {cm_cred.get('use_localstack')}")
print(f"使用 IAM Role: {cm_cred.get('use_iam_role')}")
print(f"Region: {cm_cred.get('region')}")
print(f"Access Key ID: {cm_cred.get('aws_access_key_id')}")

print("\n" + "=" * 60)
print("✅ 所有測試完成")
print("=" * 60)
