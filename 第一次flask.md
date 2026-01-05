# 第一次 Flask 專案規格文件

## 專案目標

建立一個簡單的 Flask HTTP 應用程式，當用戶訪問 `localhost:8080/about-me` 時，會在網頁上顯示「證偉會影分身」的文字。

## 所需套件

- **Flask**: Python 的輕量級 web 框架
- 版本建議：Flask 3.x (最新穩定版)

## 實作步驟

### 1. 環境準備

- [ ] 確認目前的虛擬環境是否已啟動
- [ ] 安裝 Flask 套件到虛擬環境中
  ```bash
  pip install flask
  ```
- [ ] 更新 `requirements.txt` 檔案，加入 Flask 依賴

### 2. 建立 Flask 應用程式

- [ ] 建立主程式檔案 `app.py`（或其他您指定的名稱）
- [ ] 在檔案中撰寫以下內容：
  - 匯入 Flask 模組
  - 建立 Flask 應用實例
  - 定義路由 `/about-me`
  - 設定路由處理函式，回傳「證偉會影分身」文字
  - 設定應用在 port 8080 上執行

### 3. 程式碼結構（預期）

```python
from flask import Flask

app = Flask(__name__)

@app.route('/about-me')
def about_me():
    return '證偉會影分身'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
```

### 4. 測試與驗證

- [ ] 啟動 Flask 應用程式
- [ ] 開啟瀏覽器訪問 `http://localhost:8080/about-me`
- [ ] 確認頁面顯示「證偉會影分身」文字

## 專案檔案結構

```
network_engineer_demo/
├── venv/                    # 虛擬環境（已存在）
├── requirements.txt         # 套件依賴清單
├── app.py                   # Flask 主程式（新建）
└── 第一次flask.md           # 本規格文件
```

## 執行方式

1. 啟動虛擬環境（如果尚未啟動）

   ```bash
   .\venv\Scripts\activate
   ```

2. 安裝依賴

   ```bash
   pip install -r requirements.txt
   ```

3. 執行應用程式

   ```bash
   python app.py
   ```

4. 訪問網址
   - 開啟瀏覽器，前往 `http://localhost:8080/about-me`

## 預期結果

- 瀏覽器頁面顯示純文字：**證偉會影分身**
- 終端機顯示 Flask 開發伺服器運行訊息
- 可以看到訪問請求的 log

## 備註

- `debug=True` 模式會在程式碼變更時自動重新載入
- 開發階段建議使用 debug 模式，正式環境需移除
- 如需要更美觀的 HTML 頁面而非純文字，可以後續調整為回傳 HTML 模板

## 待確認事項

1. ✅ 路由路徑：`/about-me`
2. ✅ 顯示文字：「證偉會影分身」
3. ✅ Port：8080
4. ❓ 是否需要 HTML 頁面或純文字即可？
5. ❓ 主程式檔名是否要叫 `app.py`？
6. ❓ 是否需要其他路由（如首頁 `/`）？
