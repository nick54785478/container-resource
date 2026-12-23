# RabbitMQ 4.x (原生 AMQP 1.0 + Quorum Queue + Management UI)

基於 Docker Compose（v2.23.1+ inline `configs`）建置的 **RabbitMQ 4.x** 環境，核心原生支援 **AMQP 1.0**，啟動時自動載入 `definitions.json` 建立預設帳號、權限與持久化 Quorum Queue。

## 目錄結構

```text
mq/rabbitmq/rabbitmq4.x/
├── docker-compose.yml
├── run.sh
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠（可由環境變數覆寫） | 用途 / 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **RabbitMQ AMQP** | `rabbitmq:4-management` | `amqp-rabbitmq4.x` | `${RABBITMQ_AMQP_PORT:-5672}` → `5672` | 原生 AMQP 1.0 / 0-9-1 協定埠 |
| **Management UI** | `rabbitmq:4-management` | `amqp-rabbitmq4.x` | `${RABBITMQ_MGMT_PORT:-15672}` → `15672` | Web 管理介面（[http://localhost:15672](http://localhost:15672)） |

- **預設帳密**：`guest` / `guest`（已設定 `loopback_users.guest = false`，允許從宿主機瀏覽器與本機 App 登入）
- **預建拓撲（Inline `definitions.json`）**：
  - `vhost`：`/`（賦予 `guest` 完整 `configure` / `write` / `read` 權限）
  - 預建佇列：`demo.message.queue`（持久化 **Quorum Queue**，`x-queue-type: quorum`，對應 AMQP 1.0 位址 `/queues/demo.message.queue`）
- **健康檢查**：內建 `rabbitmq-diagnostics -q ping`，可供其他服務搭配 `depends_on: condition: service_healthy` 使用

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
