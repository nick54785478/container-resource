# API Assistant Stack (PostgreSQL pgvector + Ollama + MCP Server)

基於 Docker Compose 建置的 **API 智能助手（RAG + MCP）** 基礎設施環境，以 **PostgreSQL 16 + pgvector** 將關聯式資料庫與向量資料庫合而為一，搭配選配的 **Ollama（NVIDIA GPU）** 本地推論引擎，並預留 **MCP Server** 容器化整合層。

## 目錄結構

```text
architecture/ai/api-assistant/
├── docker-compose.yml
├── run.sh
├── .gitignore
└── README.md
```

> 本地模型權重與金鑰資料夾 `ollama_data/` 已透過 `.gitignore` 排除，避免大型模型檔案進入版控。

## 服務與連接埠

| 角色 | 服務 | Image | 容器名稱 | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **業務與向量資料庫** | `postgres-db` | `pgvector/pgvector:pg16` | `api-assist-postgres` | `5432` | DB: `api_assist_db`，帳號 `postgres` / 密碼 `postgres` |
| **本地 LLM 引擎（選配）** | `ollama` | `ollama/ollama:latest` | `api-assist-ollama` | `11434` | 掛載 `./ollama_data:/root/.ollama`（啟用 1 張 NVIDIA GPU；若使用 Claude Desktop 等雲端 MCP Client 可不啟動） |
| **MCP 整合層（預留）** | `mcp-server` *(預設註解)* | 本機 `Dockerfile` Build | `api-assist-mcp-server` | `3001` | 初期可於 IDE 本機開發，完成後取消 [`docker-compose.yml`](./docker-compose.yml) 註解即可容器化運行 |

---

## 啟動與部署步驟

### 1. 啟動服務

```bash
# 啟動所有服務（PostgreSQL pgvector + Ollama）
docker compose up -d
# 或執行
./run.sh

# 若僅需資料庫（使用雲端 MCP Client，不啟用本地 Ollama）
docker compose up -d postgres-db
```

停止服務：

```bash
docker compose down
```

### 2. 驗證 GPU 支援（啟用 Ollama 時）

```bash
docker exec -it api-assist-ollama nvidia-smi
```

### 3. 下載常用開發模型（針對 8GB VRAM）

```bash
# Embedding 模型（向量化 API 文件 / Markdown）
docker exec -it api-assist-ollama ollama pull nomic-embed-text

# Qwen 2.5（繁中與工具呼叫／程式碼表現佳）
docker exec -it api-assist-ollama ollama pull qwen2.5

# DeepSeek-R1（推理模型）
docker exec -it api-assist-ollama ollama run deepseek-r1:7b

# Llama 3.2（輕量化測試首選）
docker exec -it api-assist-ollama ollama run llama3.2:3b
```
