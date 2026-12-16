# RAG Stack (Ollama + Open WebUI + pgvector + Redis)

基於 Docker Compose 建置的本地 **RAG（Retrieval-Augmented Generation）** 開發環境，整合大型語言模型推論引擎（NVIDIA GPU 加速）、Web 對話測試介面、向量資料庫與短期記憶快取。

## 目錄結構

```text
architecture/ai/rag/
├── docker-compose.yml
└── README.md
```

## 服務與連接埠

| 角色 | 服務 | Image | 容器名稱 | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **LLM 推論引擎** | **Ollama** | `ollama/ollama:latest` | `rag-ollama` | `11434` | 掛載 `./ollama_data:/root/.ollama`（啟用 1 張 NVIDIA GPU） |
| **Web 管理介面** | **Open WebUI** | `ghcr.io/open-webui/open-webui:main` | `rag-open-webui` | `3000` → `8080` | [http://localhost:3000](http://localhost:3000)（等待 `rag-ollama` healthy 後啟動） |
| **向量資料庫** | **PostgreSQL + pgvector** | `pgvector/pgvector:pg16` | `rag-pgvector` | `5432` | DB: `rag_db`，帳號 `postgres` / 密碼 `postgres` |
| **短期記憶與快取** | **Redis** | `redis:7.2-alpine` | `rag-redis` | `6379` | 啟用 AOF 持久化（`--appendonly yes`） |

---

## 啟動與部署步驟

### 1. 啟動服務

在目錄下開啟終端機，執行：

```bash
docker compose up -d
```

停止服務：

```bash
docker compose down
```

### 2. 驗證 GPU 支援

確認容器是否成功偵測到 NVIDIA 顯示卡：

```bash
docker exec -it rag-ollama nvidia-smi
```

### 3. 下載開發用模型

針對 8GB VRAM 的顯示卡，建議下載以下模型：

```bash
# 下載 DeepSeek-R1（推理模型）
docker exec -it rag-ollama ollama pull deepseek-r1:7b

# 下載 Llama 3.2（輕量化測試首選）
docker exec -it rag-ollama ollama run llama3.2:3b

# 下載 Gemma 4（多模態／輕量高效模型）
docker exec -it rag-ollama ollama run gemma4:e4b

# 下載 nomic-embed-text（Embedding 模型，負責將 PDF / Markdown 轉換為向量座標）
docker exec -it rag-ollama ollama pull nomic-embed-text
```

### 4. 透過 Modelfile 建立自訂模型

將自訂的 `Modelfile` 放置於本機 `./ollama_data/Modelfile`（對應容器內 `/root/.ollama/Modelfile`），再執行：

```bash
docker exec -it rag-ollama ollama create ddd-expert -f /root/.ollama/Modelfile
```
