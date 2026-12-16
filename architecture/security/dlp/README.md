# DLP Local AI Stack (Ollama + ONNX NER + DLP Module)

基於 Docker Compose 建置的 **DLP（Data Loss Prevention）本地端 AI 敏感資料防護環境**，整合 Ollama 本地語意複檢推論服務、繁體中文 NER ONNX 模型匯出工具與 Spring Boot DLP 主服務，並透過 Docker Compose `profiles` 支援分階段啟動。

## 目錄結構

```text
architecture/security/dlp/
├── docker-compose.yml
├── .env
├── run.sh
└── README.md
```

## 服務與連接埠

| 服務 | Image / Build | 容器名稱 | Profile | 連接埠 | 用途 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **ollama** | `ollama/ollama:latest` | `dlp-ollama` | 預設 | `11434` (`OLLAMA_PORT`) | L2 本地語意複檢 LLM 推論服務 |
| **ollama-init** | `ollama/ollama:latest` | `dlp-ollama-init` | `pull-model` | — | 一次性拉取本地 LLM 模型（預設 `qwen2.5:3b`）至 `ollama-data` |
| **ner-model-exporter** | `python:3.11-slim` | `dlp-ner-model-exporter` | `export-ner` | — | 免裝本機 Python，將 HuggingFace 繁中 NER 模型（預設 `ckiplab/bert-base-chinese-ner`）匯出為 ONNX |
| **dlp-module** | 本機 `Dockerfile` Build | `dlp-module` | `app` | `8080` (`DLP_PORT`) | DLP Spring Boot 主服務（整合 L1 EDM、L2 ONNX NER 與 L2 Ollama 語意複檢） |

## 常用啟動指令

於本目錄執行：

### 1. 僅啟動 Ollama 中間件（供本機 IDE 開發連線）

```bash
docker compose up -d ollama
```

### 2. 預先拉取本地語意複檢模型（預設 `qwen2.5:3b`）

```bash
docker compose --profile pull-model run --rm ollama-init
```

### 3. 匯出繁體中文 NER ONNX 模型

```bash
docker compose --profile export-ner run --rm ner-model-exporter
```

> 產出檔案位於 `${DLP_MODELS_DIR:-../models}/ner/`（包含 `model.onnx`、`tokenizer.json`、`config.json`）。

### 4. 全容器化啟動（`dlp-module` + `ollama`）

```bash
docker compose --profile app up -d --build
```

### 停止服務

```bash
docker compose --profile app down
```

## 環境變數與進階設定

可透過同目錄的 [`.env`](./.env) 調整以下主要參數：

- **Ollama 設定**：`OLLAMA_PORT`（預設 `11434`）、`OLLAMA_MODEL`（預設 `qwen2.5:3b`）、`OLLAMA_KEEP_ALIVE`（預設 `10m`）
- **NER ONNX 設定**：`DLP_MODELS_DIR`、`NER_HF_MODEL`、`DLP_NER_ENABLED`、`DLP_NER_MIN_CONFIDENCE`、`DLP_NER_THREADS`
- **語意複檢與 EDM 設定**：`DLP_SEMANTIC_ENABLED`、`DLP_SEMANTIC_TIMEOUT_MS`、`DLP_EDM_ENABLED`、`DLP_EDM_SALT`
- **GPU 加速**：若本機具備 NVIDIA GPU 與 NVIDIA Container Toolkit，可取消 [`docker-compose.yml`](./docker-compose.yml) 中 `ollama` 服務的 `deploy.resources.reservations.devices` 註解以啟用 GPU 加速。
