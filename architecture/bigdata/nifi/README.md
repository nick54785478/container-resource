# Apache NiFi (資料流整合與 ETL 引擎)

基於 Docker Compose 建置的 **Apache NiFi 1.28.0** 本地視覺化資料流自動化、路由與 ETL 處理環境（JVM Heap 預設 `512m ~ 1g`）。

## 目錄結構

```text
architecture/bigdata/nifi/
├── docker-compose.yml
├── run.cmd
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 用途 / 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **NiFi HTTP UI** | `apache/nifi:1.28.0` | `nifi` | `8888` → `8080` | Web UI（[http://localhost:8888/nifi](http://localhost:8888/nifi)） |
| **NiFi HTTPS** | `apache/nifi:1.28.0` | `nifi` | `8443` | HTTPS 埠（預設停用） |

- **資料持久化掛載**：`./nifi_flowfile`、`./nifi_database`、`./nifi_content`、`./nifi_provenance`
- **外部網路相依**：連接外部 Docker 網路 `kafka35x_default`（供串接 Kafka）

## 前置準備與快速啟動

### 1. 準備外部網路（若不串接 Kafka，僅需建立空網路）

```bash
docker network create kafka35x_default
```

### 2. 啟動與停止服務

```bash
# 啟動服務
docker compose up -d
# 或於 Windows 執行
run.cmd

# 停止服務
docker compose down
```

---

## 選用整合（Reference）：串接本地 Kafka

`docker-compose.yml` 中宣告的外部網路 `kafka35x_default` 對應到本專案的單節點 Kafka（Confluent `7.5.1` / Apache Kafka 3.5.x）：

- **Reference**：[`mq/kafka/kafka`](../../../mq/kafka/kafka/README.md)（`KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:9092`）

若要讓 NiFi 與該 Kafka 互通（可選），因目錄重整後 Kafka 預設 Compose 網路名稱為 `kafka_default`，可擇一方式對齊網路：

1. **啟動 Kafka 時指定專案名稱為 `kafka35x`**（無需修改 `docker-compose.yml`）：
   ```bash
   # 於 mq/kafka/kafka/ 目錄執行
   docker compose -p kafka35x up -d
   ```
2. **或直接修改本目錄 `docker-compose.yml`**：將最下方 `networks.kafka_network.name` 從 `kafka35x_default` 改為 `kafka_default`。

連線設定完成後，在 NiFi 的 `ConsumeKafka` / `PublishKafka` Processor 中將 Bootstrap Servers 填入 `kafka:9092` 即可互通。
