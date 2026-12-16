# Axon Server

基於 Docker Compose 建置的 **Axon Server**（v2024.1.2）本地開發環境，專為 CQRS、DDD 與 Event Sourcing 架構提供事件儲存（Event Store）與訊息路由（Command / Event / Query Routing）。

## 目錄結構

```text
nosql/axon-server/
├── docker-compose.yml
├── run.sh
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **Axon Server Web Console** | `axoniq/axonserver:2024.1.2` | `axonserver` | `8024` | Web 管理介面（[http://localhost:8024](http://localhost:8024)） |
| **Axon Server gRPC** | `axoniq/axonserver:2024.1.2` | `axonserver` | `8124` | 應用程式 gRPC 連線埠 |

> 已啟用 `AXONSERVER_DEV_MODE=true`，並將 `data`、`events`、`log` 分離掛載至獨立 Docker Volumes。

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
