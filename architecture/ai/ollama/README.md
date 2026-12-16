# Ollama + Open WebUI (NVIDIA GPU)

基於 Docker Compose 建置的本地 **Ollama** 大型語言模型推論服務（啟用 NVIDIA GPU 加速）與 **Open WebUI** 對話管理介面。

## 目錄結構

```text
architecture/ai/ollama/
├── docker-compose.yml
├── run.sh
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 資料掛載 / 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **Ollama** | `ollama/ollama:latest` | `ollama` | `11434` | `./ollama_data:/root/.ollama`（已啟用 1 張 NVIDIA GPU 加速） |
| **Open WebUI** | `ghcr.io/open-webui/open-webui:main` | `open-webui` | `3000` → `8080` | `./open_webui_data:/app/backend/data`（[http://localhost:3000](http://localhost:3000)） |

## 啟動與部署步驟

### 1. 啟動服務

在目錄下開啟終端機，執行：

```bash
docker compose up -d
# 或執行
./run.sh
```

停止服務：

```bash
docker compose down
```

### 2. 驗證 GPU 支援

確認容器是否成功偵測到 NVIDIA 顯示卡：

```bash
docker exec -it ollama nvidia-smi
```

### 3. 下載開發用模型

針對 8GB VRAM 的顯示卡，建議下載以下模型：

```bash
# 下載 DeepSeek-R1 (最強推理模型)
docker exec -it ollama ollama run deepseek-r1:7b

# 下載 Qwen 2.5 (繁中與程式碼能力優秀)
docker exec -it ollama ollama run qwen2.5:7b

# 下載 Llama 3.2 (輕量化測試首選)
docker exec -it ollama ollama run llama3.2:3b
```

下載完成後，即可開啟 Open WebUI（[http://localhost:3000](http://localhost:3000)）選用模型進行對話測試。
