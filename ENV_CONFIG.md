# S3 檔案管理系統 - 環境配置說明

## 環境模式說明

本系統支援三種認證模式：

### 1. LocalStack 模式（本地開發）

- **用途**: 本地開發和測試
- **優點**:
  - 不需要 AWS 帳號
  - 不會產生費用
  - 快速測試
- **配置**: 使用測試憑證（test/test）

### 2. AWS S3 模式 - IAM Role（推薦）

- **用途**: AWS 環境部署（EC2、ECS、Lambda）
- **優點**:
  - 最安全的認證方式
  - 無需管理憑證
  - 自動憑證輪換
  - 符合 AWS 最佳實踐
- **配置**: 不需要提供憑證，系統自動使用 IAM Role

### 3. AWS S3 模式 - 明文憑證

- **用途**: 本地開發或無法使用 IAM Role 的環境
- **優點**:
  - 連接真實的 AWS S3
  - 適合本地測試
- **配置**: 需要提供 AWS Access Key 和 Secret Key

## 環境配置方法

### 方法一：使用環境變數（推薦）

1. 複製 `.env.example` 為 `.env`：

   ```powershell
   Copy-Item .env.example .env
   ```

2. 編輯 `.env` 檔案：

   **LocalStack 模式：**

   ```env
   ENV_MODE=local
   LOCALSTACK_ENDPOINT=http://localhost:4566
   LOCALSTACK_REGION=us-east-1
   ```

   **AWS S3 模式（IAM Role）：**

   ```env
   ENV_MODE=aws
   AWS_REGION=ap-northeast-1
   # 不設定 AWS_ACCESS_KEY_ID 和 AWS_SECRET_ACCESS_KEY
   # 系統會自動使用 IAM Role
   ```

   **AWS S3 模式（明文憑證）：**

   ```env
   ENV_MODE=aws
   AWS_REGION=ap-northeast-1
   AWS_ACCESS_KEY_ID=your-actual-access-key-id
   AWS_SECRET_ACCESS_KEY=your-actual-secret-access-key
   ```

3. 重新啟動應用：
   ```powershell
   python web_app.py
   ```

### 方法二：透過 Web UI 切換

1. 訪問系統設定頁面：`http://localhost:5000/settings`
2. 點擊「環境模式」區塊的按鈕：
   - 🖥️ LocalStack - 切換到本地開發環境
   - ☁️ AWS S3 - 切換到正式雲端環境
3. 系統會自動重新連線

## 安全建議

### AWS 認證方式優先順序

**🥇 最佳實踐：使用 IAM Role（強烈推薦）**

- ✅ 在 EC2、ECS、Lambda 等 AWS 環境中
- ✅ 不需要手動配置憑證
- ✅ 系統自動從 Instance Metadata Service 取得臨時憑證
- ✅ 憑證自動輪換，更安全
- ✅ 符合 AWS 安全最佳實踐

**配置方式：**

```env
ENV_MODE=aws
AWS_REGION=ap-northeast-1
# 不要設定 AWS_ACCESS_KEY_ID 和 AWS_SECRET_ACCESS_KEY
```

**🥈 推薦：使用環境變數（本地開發）**

1. 在 `.env` 檔案中設定憑證
2. 將 `.env` 加入 `.gitignore`
3. 不同環境使用不同的 `.env` 檔案

**❌ 不建議：直接在 Web UI 輸入憑證**

- 憑證會被儲存在 `config.json`
- 可能會被意外提交到版本控制
- 安全性較低

## 環境變數參考

| 變數名稱                | 說明              | 範例值                                     |
| ----------------------- | ----------------- | ------------------------------------------ |
| `ENV_MODE`              | 環境模式          | `local` 或 `aws`                           |
| `LOCALSTACK_ENDPOINT`   | LocalStack 端點   | `http://localhost:4566`                    |
| `LOCALSTACK_REGION`     | LocalStack Region | `us-east-1`                                |
| `AWS_REGION`            | AWS Region        | `ap-northeast-1`                           |
| `AWS_ACCESS_KEY_ID`     | AWS Access Key    | `AKIAIOSFODNN7EXAMPLE`                     |
| `AWS_SECRET_ACCESS_KEY` | AWS Secret Key    | `wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY` |

## 部署到 AWS 環境

### 方案 A：使用 IAM Role（推薦）

1. **在 AWS 中建立 IAM Role**

   - 為您的 EC2/ECS/Lambda 建立 IAM Role
   - 附加 S3 存取政策（如 `AmazonS3FullAccess` 或自訂政策）

2. **設定環境變數**

   ```bash
   export ENV_MODE=aws
   export AWS_REGION=ap-northeast-1
   # 不要設定 AWS_ACCESS_KEY_ID 和 AWS_SECRET_ACCESS_KEY
   ```

3. **啟動應用**

   ```bash
   python web_app.py
   ```

   系統會自動使用 IAM Role 進行認證。

### 方案 B：使用明文憑證

1. **設定環境變數**

   ```bash
   export ENV_MODE=aws
   export AWS_REGION=ap-northeast-1
   export AWS_ACCESS_KEY_ID=your-access-key
   export AWS_SECRET_ACCESS_KEY=your-secret-key
   ```

2. **或使用 .env 檔案**

   ```bash
   echo "ENV_MODE=aws" > .env
   echo "AWS_REGION=ap-northeast-1" >> .env
   echo "AWS_ACCESS_KEY_ID=your-access-key" >> .env
   echo "AWS_SECRET_ACCESS_KEY=your-secret-key" >> .env
   ```

3. **啟動應用**
   ```bash
   python web_app.py
   ```

## 常見問題

### Q: 如何確認目前使用哪個環境？

A: 訪問 Dashboard，查看「連線狀態」區塊：

- LocalStack: 顯示 `http://localhost:4566`
- AWS S3: 顯示 AWS Region

### Q: 切換環境後需要重啟嗎？

A: 透過 Web UI 切換會自動重新連線，不需手動重啟。但如果修改 `.env` 檔案，需要重啟應用。

### Q: LocalStack 和 AWS S3 的 Bucket 會衝突嗎？

A: 不會。LocalStack 和 AWS S3 是完全獨立的環境，Bucket 和檔案不會互相影響。

### Q: 可以同時使用兩個環境嗎？

A: 同一個應用實例只能連接一個環境。如果需要同時使用，請運行兩個應用實例（使用不同的 port）。

## .gitignore 建議

確保以下檔案被加入 `.gitignore`：

```gitignore
# 環境變數（包含敏感資訊）
.env

# 配置檔案（可能包含憑證）
config.json

# 日誌檔案
logs/
*.log

# 上傳暫存
uploads/
downloads/
```
