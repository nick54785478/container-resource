# RabbitMQ 3.x (含 Management UI)

基於 Docker Compose 建置的 **RabbitMQ 3.x** 訊息佇列服務（內建 Web 管理介面與 Named Volume 資料持久化）。

## 目錄結構

```text
mq/rabbitmq/rabbitmq3.x/
├── docker-compose.yml
├── run.sh
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 用途 / 帳密 |
| :--- | :--- | :--- | :--- | :--- |
| **RabbitMQ AMQP** | `rabbitmq:3-management` | `rabbitmq3x` | `5672` | AMQP 0-9-1 服務埠 |
| **Management UI** | `rabbitmq:3-management` | `rabbitmq3x` | `15672` | Web 管理介面（[http://localhost:15672](http://localhost:15672)，帳號 `admin` / 密碼 `admin`） |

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
