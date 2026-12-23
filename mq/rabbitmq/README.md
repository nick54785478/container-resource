# RabbitMQ 環境集合（3.x & 4.x）

本目錄收錄 **RabbitMQ 3.x** 與 **RabbitMQ 4.x** 兩種版本的 Docker Compose 環境，可依專案所使用的 AMQP 協定與佇列需求選用：

| 版本 | 目錄 | Image | 容器名稱 | 預設帳密 | 特色與適用場景 | README |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **RabbitMQ 3.x** | [`rabbitmq3.x/`](./rabbitmq3.x/) | `rabbitmq:3-management` | `rabbitmq3x` | `admin` / `admin` | 傳統 AMQP 0-9-1 開發環境，含資料與設定 Named Volume | [README.md](./rabbitmq3.x/README.md) |
| **RabbitMQ 4.x** | [`rabbitmq4.x/`](./rabbitmq4.x/) | `rabbitmq:4-management` | `amqp-rabbitmq4.x` | `guest` / `guest` | 原生支援 **AMQP 1.0**、Inline `configs` 自動匯入 `definitions.json` 並預建 Quorum Queue | [README.md](./rabbitmq4.x/README.md) |

## 目錄結構

```text
mq/rabbitmq/
├── rabbitmq3.x/      # RabbitMQ 3.x + Management UI
├── rabbitmq4.x/      # RabbitMQ 4.x (原生 AMQP 1.0 + Quorum Queue)
└── README.md
```
