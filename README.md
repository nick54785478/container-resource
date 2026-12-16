# container-resource

常用開發與基礎設施服務的 Docker Compose 資源集合，依中間件類型與架構用途分層管理。

## 目錄結構總覽

```text
.
├── rdbms/                      # 關聯式資料庫
│   ├── mysql/
│   │   ├── mysql/              # MySQL 8.0 單節點
│   │   └── mysql-cluster/      # MySQL 8.0 主從架構
│   └── mssql/
│       └── mssql/              # SQL Server 2022
├── nosql/                      # NoSQL 與快取
│   ├── mongodb/                # MongoDB 7 + Mongo Express
│   └── redis/                  # Redis
├── mq/                         # 訊息佇列與事件串流
│   ├── kafka/
│   │   ├── kafka/              # Kafka 單節點 (KRaft) + Kafka UI
│   │   └── kafka集群/          # Kafka 3 節點集群 + ZooKeeper + Kafka Manager
│   └── rabbitmq/               # RabbitMQ 3 + Management UI
├── storage/                    # 物件儲存
│   ├── minio/                  # MinIO (S3 相容)
│   └── rustfs/                 # RustFS (S3 相容)
└── architecture/               # 複合架構與平台整合
    ├── observability/          # 可觀測性與日誌分析
    │   ├── otel-lgtm-stack/    # OTel Collector + Loki / Grafana / Tempo / Prometheus + RustFS
    │   └── elk/                # Elasticsearch + Logstash + Kibana
    └── cdc/                    # 資料同步 (Debezium + Kafka + PostgreSQL + MongoDB)
```

---

## 各分類服務清單

### `rdbms/` — 關聯式資料庫

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `rdbms/mysql/mysql/` | MySQL 8.0 單節點 | [README.md](./rdbms/mysql/mysql/README.md) |
| `rdbms/mysql/mysql-cluster/` | MySQL 8.0 Master-Slave 主從架構 | [README.md](./rdbms/mysql/mysql-cluster/README.md) |
| `rdbms/mssql/mssql/` | Microsoft SQL Server 2022 | [README.md](./rdbms/mssql/mssql/README.md) |

### `nosql/` — NoSQL 與快取

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `nosql/mongodb/` | MongoDB 7 + Mongo Express | [README.md](./nosql/mongodb/README.md) |
| `nosql/redis/` | Redis 本地快取服務 | [README.md](./nosql/redis/README.md) |

### `mq/` — 訊息佇列與事件串流

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `mq/kafka/kafka/` | Kafka 單節點 (KRaft 模式) + Kafka UI | [README.md](./mq/kafka/kafka/README.md) |
| `mq/kafka/kafka集群/` | Kafka 3 節點集群 + ZooKeeper + Kafka Manager | [README.md](./mq/kafka/kafka集群/README.md) |
| `mq/rabbitmq/` | RabbitMQ 3 (含 Management UI) | [README.md](./mq/rabbitmq/README.md) |

### `storage/` — 物件儲存

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `storage/minio/` | MinIO S3 相容物件儲存 | [README.md](./storage/minio/README.md) |
| `storage/rustfs/` | RustFS S3 相容物件儲存 | [README.md](./storage/rustfs/README.md) |

### `architecture/` — 複合架構與平台整合

#### `architecture/observability/` — 可觀測性與日誌分析

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/observability/otel-lgtm-stack/` | OpenTelemetry Collector + LGTM Stack + RustFS（含完整驗收文件） | [README.md](./architecture/observability/otel-lgtm-stack/README.md) |
| `architecture/observability/elk/` | Elasticsearch + Logstash + Kibana (v8.12.2) | [README.md](./architecture/observability/elk/README.md) |

#### `architecture/cdc/` — 資料同步（CDC）

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/cdc/` | Debezium Connect + Kafka + PostgreSQL + MongoDB CDC 環境 | [README.md](./architecture/cdc/README.md) |

---

## 通用操作方式

進入對應服務目錄後執行：

```bash
# 啟動服務
docker compose up -d

# 查看狀態
docker compose ps

# 停止服務
docker compose down
```
