# S3 檔案管理系統使用指南

## 系統簡介

這是一個基於 LocalStack 的 S3 檔案管理系統，提供完整的 Web UI 介面來管理 S3 buckets 和檔案。

## 系統需求

- Python 3.7+
- Docker（用於運行 LocalStack）
- 現代瀏覽器（Chrome、Firefox、Edge 等）

## 安裝步驟

### 1. 啟動 LocalStack

```powershell
docker run -d --name localstack -p 4566:4566 -e SERVICES=s3 localstack/localstack:latest
```

驗證 LocalStack 是否正常運行：

```powershell
docker ps
docker logs localstack
```

### 2. 安裝 Python 相依套件

```powershell
pip install -r requirements.txt
```

### 3. 啟動 Web 應用

```powershell
python web_app.py
```

應用將在 `http://localhost:5000` 啟動

## 功能說明

### 🏠 Dashboard（首頁）

- 顯示系統連線狀態
- 顯示 Bucket 數量統計
- 提供快速操作按鈕

### 🗂️ Bucket 管理

**功能：**

- 列出所有 buckets
- 創建新 bucket
- 刪除 bucket（支援強制刪除）
- 點擊 bucket 進入檔案瀏覽器

**操作步驟：**

1. 點擊側邊欄「Buckets」
2. 點擊「➕ 創建 Bucket」按鈕
3. 輸入 bucket 名稱（僅限小寫字母、數字、連字號）
4. 點擊「創建」

### 📁 檔案瀏覽器

**功能：**

- 瀏覽 bucket 中的所有檔案
- 搜尋檔案（即時過濾）
- 下載檔案
- 刪除檔案

**操作步驟：**

1. 在 Bucket 管理頁面點擊「查看檔案」
2. 使用搜尋框過濾檔案
3. 點擊「下載」或「刪除」按鈕

### ⬆️ 上傳檔案

**單一檔案上傳：**

1. 選擇目標 bucket
2. 點擊上傳區域或拖放檔案
3. 點擊「上傳檔案」

**批次上傳：**

1. 選擇目標 bucket
2. 點擊批次上傳區域選擇多個檔案
3. 確認檔案列表
4. 點擊「批次上傳」

### ⚙️ 系統設定

**可配置項目：**

- LocalStack Endpoint URL
- AWS Region
- 查看常用 buckets
- 查看日誌檔案位置

## 目錄結構

```
network_engineer_demo/
├── web_app.py              # Flask 主應用
├── s3_manager.py           # S3 操作核心
├── config_manager.py       # 配置管理
├── logger_config.py        # 日誌系統
├── config.json             # 配置檔（自動生成）
├── requirements.txt        # 相依套件
├── templates/              # HTML 模板
│   ├── base.html
│   ├── index.html
│   ├── buckets.html
│   ├── browser.html
│   ├── upload.html
│   └── settings.html
├── static/                 # 靜態資源
│   ├── css/style.css
│   └── js/main.js
├── logs/                   # 日誌（自動生成）
│   └── s3_manager.log
└── uploads/                # 暫存目錄（自動生成）
```

## API 端點

### Bucket API

- `GET /api/buckets` - 列出所有 buckets
- `POST /api/buckets` - 創建 bucket
- `DELETE /api/buckets/<name>` - 刪除 bucket

### 檔案 API

- `GET /api/files/<bucket>` - 列出檔案（支援 `keyword` 參數搜尋）
- `POST /api/upload/single` - 單一檔案上傳
- `POST /api/upload/batch` - 批次上傳
- `GET /api/download/<bucket>/<key>` - 下載檔案
- `DELETE /api/files/<bucket>/<key>` - 刪除檔案

### 配置 API

- `GET /api/config` - 取得配置
- `PUT /api/config` - 更新配置

## 使用 AWS CLI 驗證

您可以使用 AWS CLI 來驗證 S3 操作：

```powershell
# 列出 buckets
aws --endpoint-url=http://localhost:4566 s3 ls

# 列出檔案
aws --endpoint-url=http://localhost:4566 s3 ls s3://bucket-name

# 上傳檔案
aws --endpoint-url=http://localhost:4566 s3 cp local-file.txt s3://bucket-name/

# 下載檔案
aws --endpoint-url=http://localhost:4566 s3 cp s3://bucket-name/file.txt ./downloaded-file.txt
```

## 常見問題

### Q1: LocalStack 無法連接？

**解決方案：**

1. 確認 Docker 容器正在運行：`docker ps`
2. 檢查容器日誌：`docker logs localstack`
3. 確認 port 4566 沒有被其他程式占用

### Q2: 上傳失敗？

**可能原因：**

- Bucket 不存在
- 檔案過大（預設限制 500MB）
- 網路連接問題

**解決方案：**

- 先創建 bucket
- 檢查檔案大小
- 查看日誌檔案 `logs/s3_manager.log`

### Q3: 刪除 Bucket 失敗？

**原因：** Bucket 內還有檔案

**解決方案：** 使用強制刪除功能（會自動清空內容）

### Q4: 配置檔案在哪裡？

配置檔案為 `config.json`，首次運行時自動生成。

### Q5: 如何查看日誌？

日誌檔案位於 `logs/s3_manager.log`，記錄所有操作和錯誤訊息。

## 技術細節

### LocalStack 連接配置

```python
s3_client = boto3.client(
    's3',
    endpoint_url='http://localhost:4566',
    aws_access_key_id='test',
    aws_secret_access_key='test',
    region_name='us-east-1',
    config=Config(s3={'addressing_style': 'path'})
)
```

### 預設配置

```json
{
  "endpoint_url": "http://localhost:4566",
  "region": "us-east-1",
  "aws_access_key_id": "test",
  "aws_secret_access_key": "test",
  "favorite_buckets": [],
  "default_upload_path": "uploads/",
  "default_download_path": "downloads/"
}
```

## 系統特色

✅ **現代化 Web UI** - 美觀、易用的介面設計  
✅ **完整功能** - Bucket 管理、檔案操作、搜尋、批次上傳  
✅ **配置管理** - 持久化配置存儲  
✅ **日誌記錄** - 完整的操作日誌  
✅ **響應式設計** - 支援桌面和行動裝置  
✅ **即時反饋** - Toast 通知和進度顯示

## 聯絡與支援

遇到問題請查看：

1. 日誌檔案：`logs/s3_manager.log`
2. LocalStack 文檔：https://docs.localstack.cloud/
3. boto3 文檔：https://boto3.amazonaws.com/v1/documentation/api/latest/index.html

---

**版本：** 1.0  
**最後更新：** 2026-01-12
