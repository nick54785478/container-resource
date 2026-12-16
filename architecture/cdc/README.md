# CDC (Debezium + Kafka + PostgreSQL + MongoDB)

基於 Docker Compose 建置的變更資料擷取（Change Data Capture, CDC）環境，整合 PostgreSQL（啟用 Logical Replication）、Debezium Connect、Kafka 與 MongoDB。

## 目錄結構

```text
cdc/
├── docker-compose.yml
├── postgres-connector.json
├── run.sh
├── postgres-connector.json介紹.docx
├── Publication.docx
└── 建置一組  CDC ( Debezium Connector & Kafka & Postgre ).docx
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 |
| :--- | :--- | :--- | :--- |
| **Kafka** | `confluentinc/cp-kafka:7.5.0` | `cdc-kafka` | `9092` |
| **PostgreSQL** | `postgres:15` | `cdc-postgres` | `5432` |
| **MongoDB** | `mongo:7` | `cdc-mongodb` | `27017` |
| **Mongo Express** | `mongo-express:1.0.2` | `cdc-mongo-express` | `8081` |
| **Debezium Connect** | `debezium/connect:2.6` | `cdc-debezium-connect` | `8083` |
| **Kafka UI** | `provectuslabs/kafka-ui:latest` | `cdc-kafka-ui` | `8028` → `8080` |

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

## 相關檔案

- [`docker-compose.yml`](./docker-compose.yml)：容器服務編排設定
- [`postgres-connector.json`](./postgres-connector.json)：Debezium PostgreSQL Connector 設定檔
- 參考文件：目錄內附有 CDC 建置、Publication 與 Connector 說明 `.docx` 文件
