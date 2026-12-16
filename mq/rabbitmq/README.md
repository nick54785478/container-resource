# RabbitMQ (含 Management UI)

基於 Docker Compose 建置的 RabbitMQ 訊息佇列服務（內建 Web 管理介面）。

## 目錄結構

```text
rabbitmq/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **RabbitMQ** | `rabbitmq:3-management` | `rabbitmq` | `5672` | AMQP 服務埠 |
| **Management UI** | `rabbitmq:3-management` | `rabbitmq` | `15672` | Web 管理介面（[http://localhost:15672](http://localhost:15672)） |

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
