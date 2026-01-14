# 使用 Python 3.12.10 作為基礎映像
FROM python:3.12.10-slim

# 設定工作目錄
WORKDIR /app

# 複製 requirements.txt 到容器
COPY requirements.txt .

# 安裝 Python 依賴套件
RUN pip install --no-cache-dir -r requirements.txt

# 複製應用程式代碼到容器
COPY . .

# 暴露應用程式使用的端口
EXPOSE 8080

# 設定環境變數
ENV FLASK_APP=web_app.py
ENV FLASK_ENV=production
ENV ENV_MODE=aws
ENV AWS_REGION=ap-northeast-1

# 啟動應用程式
CMD ["python", "web_app.py"]
