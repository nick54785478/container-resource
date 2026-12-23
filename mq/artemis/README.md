# Apache ActiveMQ Artemis (AMQP 1.0 / Multi-Protocol Broker)

基於 Docker Compose 建置的 **Apache ActiveMQ Artemis**（Alpine 輕量映像檔）訊息中介服務，原生支援 AMQP 1.0、Core、MQTT、STOMP 等多協定與 Web Console 管理介面。

## 目錄結構

```text
mq/artemis/
├── docker-compose.yml
├── run.sh
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠（可由環境變數覆寫） | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **AMQP 1.0** | `apache/activemq-artemis:latest-alpine` | `amqp-artemis` | `${ARTEMIS_AMQP_PORT:-5672}` → `5672` | AMQP 1.0 協定埠 |
| **Core / Multi-protocol** | `apache/activemq-artemis:latest-alpine` | `amqp-artemis` | `${ARTEMIS_CORE_PORT:-61616}` → `61616` | Artemis Core / OpenWire / STOMP / MQTT 多協定埠 |
| **Web Console** | `apache/activemq-artemis:latest-alpine` | `amqp-artemis` | `${ARTEMIS_CONSOLE_PORT:-8161}` → `8161` | 管理介面（[http://localhost:8161/console](http://localhost:8161/console)） |

- **預設帳密**：`artemis` / `artemis`（可透過 `ARTEMIS_USER` / `ARTEMIS_PASSWORD` 覆寫）
- **健康檢查**：透過 `nc -z localhost 5672` 檢查 AMQP 埠就緒狀態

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
