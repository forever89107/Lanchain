# LangChain OpenAI SSE Demo

這是一個使用 Python + LangChain + FastAPI 實現的 OpenAI API 串流 (SSE) demo，對應 SpringAI 的 ChatSseController 功能。

## 功能特點

- 使用 FastAPI 實現 RESTful API
- 使用 LangChain 串接 OpenAI API
- 支援 SSE (Server-Sent Events) 串流響應
- 對應 SpringAI 的 `ChatSseController.stream()` 方法

## 環境需求

- Python 3.8+
- OpenAI API Key

## 安裝步驟

編輯 `.env` 文件，填入你的 OpenAI API Key：
```
OPENAI_API_KEY=your_openai_api_key_here
```

## 執行

啟動服務：
```bash 
python main.py
```

或使用 uvicorn：
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

伺服器將在 `http://localhost:8080` 啟動（端口可在 `.env` 中的 `SERVER_PORT` 設定）

## API 使用

### 串流對話 API

**Endpoint:** `GET /api/chat/stream`

**參數:**
- `q` (query string): 用戶問題

**範例:**
```bash
# 使用 --get --data-urlencode 處理中文
curl -N --get --data-urlencode "q=什麼是Neo4J" "http://localhost:8080/api/chat/stream"

# 或使用英文
curl -N "http://localhost:8080/api/chat/stream?q=What is Neo4J"
```

**響應格式 (SSE):**
```
event: delta
data: Neo

event: delta
data: 4J

event: delta
data:  是...

event: done
data: done
```

### 測試範例

1. 使用 curl 測試：
```bash
# 中文問題（需要 URL 編碼）
curl -N --get --data-urlencode "q=什麼是Neo4J" "http://localhost:8080/api/chat/stream"

# 英文問題（無需編碼）
curl -N "http://localhost:8080/api/chat/stream?q=What is Neo4J"
```

2. 使用瀏覽器測試（瀏覽器會自動處理編碼）：
```
http://localhost:8080/api/chat/stream?q=什麼是Neo4J
```

3. 使用 JavaScript EventSource：
```javascript
const eventSource = new EventSource('http://localhost:8080/api/chat/stream?q=什麼是Neo4J');

eventSource.addEventListener('delta', (event) => {
    console.log('Received chunk:', event.data);
});

eventSource.addEventListener('done', (event) => {
    console.log('Stream completed');
    eventSource.close();
});

eventSource.addEventListener('error', (event) => {
    console.error('Error:', event);
    eventSource.close();
});
```

## 測試工具

### 自動化測試腳本

專案提供完整的測試腳本 `test_sse.sh`，可自動測試所有功能。

**執行測試：**
```bash
./test_sse.sh
```

**測試內容：**
1. ✅ 檢查服務狀態
2. ✅ 保存 SSE 串流到文件
3. ✅ 解析為純文字 (--to-text)
4. ✅ 解析為 JSON (--to-json)
5. ✅ 過濾特定事件 (--filter-event)
6. ✅ 管道處理測試

**預期輸出：**
```
==========================================
  SSE API 測試腳本
==========================================

🔍 檢查服務狀態...
✅ 服務運行中

📝 測試問題: 什麼是Neo4J

📥 測試 1: 保存 SSE 串流到文件...
✅ 已保存到 sse_test.log

📄 測試 2: 解析為純文字 (--to-text)
----------------------------------------
Neo4J 是一個圖形資料庫...（AI 回應內容）
----------------------------------------

📊 測試 3: 解析為 JSON (--to-json)
----------------------------------------
[
  {
    "event": "delta",
    "data": "Neo",
    "id": "",
    "retry": ""
  },
  ...
]
----------------------------------------

🔍 測試 4: 過濾 delta 事件
----------------------------------------
（只顯示內容，不含 done 事件）
----------------------------------------

🚀 測試 5: 直接用管道處理
----------------------------------------
Test successful! How can I assist you today?
----------------------------------------

🧹 清理測試文件...
✅ 已刪除 sse_test.log

==========================================
  ✅ 所有測試完成！
==========================================
```

### SSE 解析工具 (sse_parse.py)

`sse_parse.py` 是一個用於解析 SSE 串流日誌的工具。

**基本用法：**

1. **保存 SSE 串流到文件**

**注意：中文字符需要 URL 編碼，建議使用以下方式：**

```bash
# 方法 1: 使用 --get --data-urlencode 自動處理中文（推薦）
curl -N --get --data-urlencode "q=什麼是Neo4J" "http://localhost:8080/api/chat/stream" > sse.log

# 方法 2: 直接使用英文問題
curl -N "http://localhost:8080/api/chat/stream?q=What is Neo4J" > sse.log
```

2. **解析為純文字**
```bash
python sse_parse.py --to-text sse.log
```
輸出：完整的回應文字（合併所有 delta 事件的內容）

3. **解析為 JSON**
```bash
python sse_parse.py --to-json sse.log
```
輸出：結構化的事件陣列

4. **過濾特定事件**
```bash
# 只顯示 delta 事件（排除 done 事件）
python sse_parse.py --to-text sse.log --filter-event delta
```

5. **直接用管道處理（不保存文件）**
```bash
curl -N "http://localhost:8080/api/chat/stream?q=什麼是Neo4J" | python sse_parse.py --to-text
```

**完整參數說明：**
```bash
python sse_parse.py -h

用法:
  --to-text              輸出合併後的純文字
  --to-json              輸出 JSON 格式的事件陣列
  --filter-event EVENT   只包含指定事件類型（可多次使用）
  --joiner JOINER        設定文字連接符（預設為空字串）
  file                   SSE 日誌文件路徑（省略則從 stdin 讀取）
```

**使用範例：**
```bash
# 測試中文查詢（使用 URL 編碼）
curl -N --get --data-urlencode "q=什麼是Neo4J" "http://localhost:8080/api/chat/stream" > neo4j.log

# 測試英文查詢（無需編碼）
curl -N "http://localhost:8080/api/chat/stream?q=What is Neo4J" > neo4j_en.log

# 查看完整回應
python sse_parse.py --to-text neo4j.log

# 查看 JSON 結構
python sse_parse.py --to-json neo4j.log | python -m json.tool

# 只看內容（排除控制事件）
python sse_parse.py --to-text neo4j.log --filter-event delta
```

## 專案結構

```
LangChain/
├── main.py                      # 主程式 (FastAPI 應用)
├── requirements.txt             # Python 依賴
├── .env                         # 環境變數配置 (需自行創建)
├── .env.example                 # 環境變數範本
├── README.md                    # 專案說明文檔
├── CLAUDE.md                    # Claude Code 指引
├── sse_parse.py                 # SSE 串流解析工具
├── test_sse.sh                  # 自動化測試腳本
├── .gitignore                   # Git 忽略配置
├── .claude/
│   └── commands/
│       └── init.md              # /init 自定義命令
└── .venv/                       # Python 虛擬環境
```

## 配置說明

### 環境變數 (.env)

專案配置對應的配置結構：

```env
# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8080

# OpenAI Connection Settings
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_ORGANIZATION=
OPENAI_PROJECT_ID=

# Chat Model Settings
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.3
OPENAI_MAX_TOKENS=1024
OPENAI_TOP_P=1.0
OPENAI_FREQUENCY_PENALTY=0.0
OPENAI_PRESENCE_PENALTY=0.0

# Embedding Model Settings (for RAG)
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_EMBEDDING_DIMENSIONS=1536

# Redis & Qdrant (optional)
REDIS_HOST=localhost
REDIS_PORT=6379
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Logging
LOG_LEVEL=INFO
```

### 快速修改模型

編輯 `.env` 文件中的 `OPENAI_CHAT_MODEL`：
```env
# 使用 GPT-4
OPENAI_CHAT_MODEL=gpt-4

# 使用 GPT-4 Turbo
OPENAI_CHAT_MODEL=gpt-4-turbo

# 使用 GPT-3.5 Turbo
OPENAI_CHAT_MODEL=gpt-3.5-turbo
```

## 注意事項

- ⚠️ 請確保已設定正確的 `OPENAI_API_KEY`
- 📡 SSE 連接會保持開啟直到串流完成
- 🤖 預設使用 `gpt-4o-mini` 模型，可在 `.env` 中修改
- ❌ 串流過程中如遇到錯誤，會發送 `event: error` 事件
- 🔒 不要將 `.env` 文件提交到 Git（已在 `.gitignore` 中設定）
- 🐛 如果 API Key 無效，curl 請求可能會掛起或返回空結果
- 🌐 **重要：使用 curl 測試中文問題時，必須使用 `--get --data-urlencode` 進行 URL 編碼**
  - ✅ 正確：`curl -N --get --data-urlencode "q=什麼是Neo4J" "http://localhost:8080/api/chat/stream"`
  - ❌ 錯誤：`curl -N "http://localhost:8080/api/chat/stream?q=什麼是Neo4J"` (會導致 "Invalid HTTP request received")

## 授權

MIT License
