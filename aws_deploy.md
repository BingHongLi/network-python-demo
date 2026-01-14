# AWS ECR 部署指南

本文檔說明如何將應用程式部署到 AWS ECR (Elastic Container Registry)，並為後續的 App Runner 手動部署做好準備。

---

## 📋 前置準備

### 1. 安裝 AWS CLI

確保已經安裝 AWS CLI，可以使用以下命令檢查：

```powershell
aws --version
```

如果未安裝，請前往 [AWS CLI 官方網站](https://aws.amazon.com/cli/) 下載並安裝。

### 2. 配置 AWS 憑證

配置您的 AWS 憑證（Access Key 和 Secret Key）：

```powershell
aws configure
```

輸入以下資訊：

- **AWS Access Key ID**: 您的 Access Key
- **AWS Secret Access Key**: 您的 Secret Key
- **Default region name**: 例如 `ap-northeast-1`（東京）或 `ap-southeast-1`（新加坡）
- **Default output format**: `json`

---

## 🚀 部署步驟

### 步驟 1: 創建 ECR Repository

首先，在 AWS ECR 中創建一個新的 repository 來存放您的 Docker 映像檔。

```powershell
aws ecr create-repository --repository-name network-engineer-demo --region ap-northeast-1
```

> **注意**：本文檔使用東京區（`ap-northeast-1`），您可以根據需求修改 `--repository-name` 和 `--region`。

執行成功後，會返回 repository 的詳細資訊，包括 `repositoryUri`，請記下這個 URI，稍後會用到。

範例輸出：

```json
{
  "repository": {
    "repositoryArn": "arn:aws:ecr:ap-northeast-1:123456789012:repository/network-engineer-demo",
    "registryId": "123456789012",
    "repositoryName": "network-engineer-demo",
    "repositoryUri": "123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/network-engineer-demo",
    "createdAt": "2026-01-15T01:00:00+08:00"
  }
}
```

### 步驟 2: 登入到 ECR

使用 AWS CLI 登入到 ECR registry。**執行以下單行命令即可自動完成登入**，無需手動輸入任何密碼（命令會自動使用您在 `aws configure` 中配置的憑證）：

```powershell
aws ecr get-login-password --region ap-northeast-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.ap-northeast-1.amazonaws.com
```

> **重要**：請將 `123456789012.dkr.ecr.ap-northeast-1.amazonaws.com` 替換為您實際的 ECR registry URI（步驟 1 中獲得的 `repositoryUri`）。

> **說明**：這個命令會自動獲取登入 token 並完成 Docker 登入，整個過程完全自動化。

成功後會顯示：`Login Succeeded`

### 步驟 3: 構建 Docker 映像檔

在專案根目錄下構建 Docker 映像檔：

```powershell
docker build -t network-engineer-demo .
```

> **說明**：這個命令會使用專案中的 `Dockerfile` 構建映像檔。

### 步驟 4: 標記 Docker 映像檔

將本地的 Docker 映像檔標記為 ECR repository 的格式：

```powershell
docker tag network-engineer-demo:latest 123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/network-engineer-demo:latest
```

> **重要**：請將 `123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/network-engineer-demo` 替換為您實際的 repository URI。

### 步驟 5: 推送映像檔到 ECR

將標記好的映像檔推送到 ECR：

```powershell
docker push 123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/network-engineer-demo:latest
```

> **重要**：請將 URI 替換為您實際的 repository URI。

推送完成後，您可以在 AWS ECR Console 中看到您的映像檔。

### 步驟 6: 驗證映像檔已上傳

使用以下命令列出 ECR repository 中的所有映像檔：

```powershell
aws ecr list-images --repository-name network-engineer-demo --region ap-northeast-1
```

您應該會看到剛剛推送的映像檔。

---

## 🔧 後續步驟：手動部署到 App Runner

完成 ECR 部署後，您可以手動在 AWS Console 中創建 App Runner 服務：

### 1. 前往 AWS App Runner Console

登入 AWS Management Console，搜尋並進入 **App Runner**。

### 2. 創建新服務

點擊 **Create service** 按鈕。

### 3. 配置來源

- **Repository type**: 選擇 **Container registry**
- **Provider**: 選擇 **Amazon ECR**
- **Container image URI**: 輸入您的 ECR 映像檔 URI，例如：
  ```
  123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/network-engineer-demo:latest
  ```
- **Deployment trigger**: 選擇 **Manual** 或 **Automatic**（建議先選 Manual）

### 4. 配置服務設定

- **Service name**: 輸入服務名稱，例如 `network-engineer-demo-service`
- **Virtual CPU & memory**: 根據需求選擇（預設 1 vCPU, 2 GB 即可）
- **Port**: 設定為 `8080`（與 Dockerfile 中的 EXPOSE 一致）

### 5. 配置 IAM Role 權限（重要）

> **重要提示**：此應用程式需要存取 AWS S3，因此必須配置正確的 IAM Role。

1. 在 **Security** 部分，找到 **Instance role**
2. 選擇 **Create new service role** 或選擇現有的 IAM Role
3. 確保該 Role 具有以下權限：
   - `AmazonS3FullAccess`（或根據需求自訂更細緻的 S3 權限）

如果您選擇自訂權限，最小權限集合應包括：

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:ListBucket",
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": ["arn:aws:s3:::*"]
    }
  ]
}
```

### 6. 配置健康檢查（選填）

如果需要，可以配置健康檢查路徑，例如 `/` 或 `/about-me`。

### 7. 創建服務

檢查所有設定無誤後，點擊 **Create & deploy** 按鈕。

App Runner 會自動部署您的應用程式，並提供一個公開的 URL 供訪問。

---

## 📝 常用命令參考

### 更新映像檔並重新推送

當您的應用程式有更新時，可以使用以下命令重新構建並推送：

```powershell
# 重新構建映像檔
docker build -t network-engineer-demo .

# 標記映像檔
docker tag network-engineer-demo:latest 123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/network-engineer-demo:latest

# 推送到 ECR
docker push 123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/network-engineer-demo:latest
```

### 查看 ECR 中的映像檔

```powershell
aws ecr describe-images --repository-name network-engineer-demo --region ap-northeast-1
```

### 刪除舊的映像檔

```powershell
aws ecr batch-delete-image --repository-name network-engineer-demo --image-ids imageTag=old-tag --region ap-northeast-1
```

---

## ⚠️ 注意事項

1. **IAM 權限**：確保您的 AWS 使用者或角色具有以下權限：

   - `ecr:CreateRepository`
   - `ecr:GetAuthorizationToken`
   - `ecr:PutImage`
   - `ecr:InitiateLayerUpload`
   - `ecr:UploadLayerPart`
   - `ecr:CompleteLayerUpload`

2. **Region 一致性**：確保 ECR repository 和您將要部署的 App Runner 服務在同一個 AWS Region。

3. **環境變數**：如果您的應用程式需要連接到 AWS S3 或其他服務，請確保在 App Runner 中正確配置環境變數或使用 IAM Role。

4. **成本考量**：ECR 和 App Runner 都會產生費用，請參考 AWS 定價頁面了解詳情。

5. **Docker 映像檔大小**：目前的 Dockerfile 使用 `python:3.12.10-slim`，已經是較精簡的版本。如果需要進一步優化，可以考慮使用 Alpine 映像檔。

---

## 🔍 故障排除

### 問題 1: Docker 登入失敗

**錯誤訊息**：`Error response from daemon: Get https://123456789012.dkr.ecr....: unauthorized`

**解決方法**：

- 確認 AWS credentials 正確配置（執行 `aws configure list` 檢查）
- 重新執行登入命令
- 檢查 IAM 權限是否包含 `ecr:GetAuthorizationToken`

### 問題 2: 推送映像檔時顯示 "denied"

**錯誤訊息**：`denied: User: ... is not authorized to perform: ecr:PutImage`

**解決方法**：

- 檢查 IAM 使用者或角色是否具有正確的 ECR 權限
- 確認 repository 名稱正確

### 問題 3: App Runner 無法啟動容器

**可能原因**：

- Port 設定不正確（確保設定為 8080）
- 環境變數缺失
- 應用程式啟動腳本有誤

**解決方法**：

- 檢查 App Runner 日誌
- 確認 Dockerfile 中的 CMD 指令正確
- 測試本地 Docker 容器是否可以正常運行：
  ```powershell
  docker run -p 8080:8080 network-engineer-demo
  ```

---

## 📚 參考資源

- [AWS ECR 官方文檔](https://docs.aws.amazon.com/ecr/)
- [AWS App Runner 官方文檔](https://docs.aws.amazon.com/apprunner/)
- [Docker 官方文檔](https://docs.docker.com/)

---

**最後更新日期**：2026-01-15
