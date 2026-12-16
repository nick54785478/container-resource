# EventStoreDB

基於 Docker Compose 建置的本地 **EventStoreDB** 事件儲存資料庫（適用於 Event Sourcing / CQRS 架構，開發模式已停用 TLS 憑證驗證）。

## 目錄結構

```text
nosql/eventstoredb/
├── docker-compose.yml
├── run.sh
├── 預設帳密.txt
└── README.md
```

## 服務與連接埠

| 服務 | Image | 連接埠 | 用途 |
| :--- | :--- | :--- | :--- |
| **EventStoreDB (TCP)** | `eventstore/eventstore:latest` | `1113` | 內部 TCP 通訊埠 |
| **EventStoreDB (HTTP / UI)** | `eventstore/eventstore:latest` | `2113` | Admin Web UI（[http://localhost:2113](http://localhost:2113)）與 AtomPub HTTP API |

> 預設帳號：`admin` / 預設密碼：`changeit`（參考 [`預設帳密.txt`](./預設帳密.txt)）

## 快速啟動

```bash
docker compose up -d
# 或執行
./run.sh
```

停止服務：

```bash
docker compose down
```
