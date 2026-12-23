# container-resource

常用開發、基礎設施與複合架構的 Docker Compose 資源集合，共收錄 **37 組**開箱即用的容器編排環境，依中間件類型與架構用途分為 6 大類管理。

## 快速導覽

- [目錄結構總覽](#目錄結構總覽)
- [各分類服務清單](#各分類服務清單)
  - [`rdbms/` — 關聯式資料庫](#rdbms--關聯式資料庫)（4）
  - [`nosql/` — NoSQL、快取與事件資料庫](#nosql--nosql快取與事件資料庫)（5）
  - [`mq/` — 訊息佇列與事件串流](#mq--訊息佇列與事件串流)（5）
  - [`storage/` — 物件儲存與檔案傳輸](#storage--物件儲存與檔案傳輸)（3）
  - [`architecture/` — 複合架構與平台整合](#architecture--複合架構與平台整合)（19）
  - [`devtools/` — 開發與測試輔助工具](#devtools--開發與測試輔助工具)（1）
- [通用操作與注意事項](#通用操作與注意事項)

---

## 目錄結構總覽

```text
.
├── rdbms/                      # 關聯式資料庫
│   ├── mysql/
│   │   ├── mysql/              # MySQL 8.0 單節點
│   │   └── mysql-cluster/      # MySQL 8.0 主從架構
│   ├── mssql/
│   │   └── mssql/              # SQL Server 2022
│   └── postgres/               # PostgreSQL 16 單節點
├── nosql/                      # NoSQL、快取與事件資料庫
│   ├── mongodb/                # MongoDB 7 + Mongo Express
│   ├── redis/
│   │   ├── redis/              # Redis 單節點
│   │   └── redis-sentinel/     # Redis 7.2 Sentinel 高可用架構 (1M + 2R + 3S)
│   ├── eventstoredb/           # EventStoreDB 事件儲存資料庫
│   └── axon-server/            # Axon Server 事件儲存與訊息路由
├── mq/                         # 訊息佇列與事件串流
│   ├── kafka/
│   │   ├── kafka/              # Kafka 單節點 (KRaft) + Kafka UI
│   │   └── kafka集群/          # Kafka 3 節點集群 + ZooKeeper + Kafka Manager
│   ├── rabbitmq/               # RabbitMQ 環境集合
│   │   ├── rabbitmq3.x/        # RabbitMQ 3.x + Management UI
│   │   └── rabbitmq4.x/        # RabbitMQ 4.x (原生 AMQP 1.0 + Quorum Queue)
│   └── artemis/                # Apache ActiveMQ Artemis (AMQP 1.0 / Multi-protocol)
├── storage/                    # 物件儲存與檔案傳輸
│   ├── minio/                  # MinIO (S3 相容)
│   ├── rustfs/                 # RustFS (S3 相容)
│   └── file-storage/           # SFTP / FTP / FTPS + FileBrowser + MSSQL 模擬環境
├── architecture/               # 複合架構與平台整合
│   ├── observability/          # 可觀測性與日誌分析
│   │   ├── otel-lgtm-stack/    # OTel Collector + Loki / Grafana / Tempo / Prometheus + RustFS
│   │   └── elk/                # Elasticsearch + Logstash + Kibana
│   ├── cdc/                    # 資料同步 (CDC)
│   │   ├── debezium-mongodb/   # Debezium + Kafka + PostgreSQL + MongoDB
│   │   └── debezium-elk-ollama/ # Debezium + Kafka + Logstash + ELK 9.2 + Ollama (知識庫即時同步)
│   ├── cqrs/                   # CQRS / Event Sourcing 架構
│   │   └── cassandra-postgres/ # Cassandra (Write Side) + PostgreSQL (Read Side) 讀寫分離架構
│   ├── microservices/          # 微服務治理與分散式交易
│   │   └── seata/              # Seata 1.8 TC + Nacos 2.3 + MySQL 8 + Redis 7.2
│   ├── workflow/               # BPMN / 工作流程引擎
│   │   ├── flowable/           # Flowable UI + PostgreSQL 14
│   │   └── camunda/            # Camunda BPM Run + MySQL 8.0
│   ├── devops/                 # CI/CD 與 DevOps 平台
│   │   ├── gitlabci/           # GitLab CE + GitLab Runner + SonarQube + PostgreSQL
│   │   └── gitlab-ci-nexus/    # GitLab CE + Runner + SonarQube + Nexus 3 私有製品庫
│   ├── ai/                     # AI / LLM 與 RAG 應用環境
│   │   ├── ollama/             # Ollama (GPU) + Open WebUI
│   │   ├── rag/                # RAG Stack (Ollama + Open WebUI + pgvector + Redis)
│   │   └── api-assistant/      # API 智能助手 (PostgreSQL pgvector + Ollama + MCP Server)
│   ├── bigdata/                # 大數據平台與分散式運算
│   │   ├── hadoop/             # Hadoop (HDFS / YARN) + Hive + Spark + HBase + ZooKeeper
│   │   ├── modern-data-stack/  # 現代化雲原生資料架構 (MinIO + Spark 3.5 + Airflow + Kafka + Axon + PG + Redis)
│   │   └── nifi/               # Apache NiFi 視覺化資料流與 ETL 引擎
│   └── security/               # 資安與資料防護
│       ├── dlp/                # DLP Local AI (Ollama + ONNX NER + DLP Module)
│       └── openbao/            # OpenBao 密鑰管理集合
│           ├── openbao/        # OpenBao 單節點 (Raft)
│           └── openbao-cluster/ # OpenBao 3 節點 HA 叢集 + Nginx LB
└── devtools/                   # 開發與測試輔助工具
    └── mailhog/                # MailHog 本地 SMTP 測試伺服器
```

---

## 各分類服務清單

### `rdbms/` — 關聯式資料庫

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `rdbms/mysql/mysql/` | MySQL 8.0 單節點 | [README.md](./rdbms/mysql/mysql/README.md) |
| `rdbms/mysql/mysql-cluster/` | MySQL 8.0 Master-Slave 主從架構 | [README.md](./rdbms/mysql/mysql-cluster/README.md) |
| `rdbms/mssql/mssql/` | Microsoft SQL Server 2022 | [README.md](./rdbms/mssql/mssql/README.md) |
| `rdbms/postgres/` | PostgreSQL 16 單節點 | [README.md](./rdbms/postgres/README.md) |

### `nosql/` — NoSQL、快取與事件資料庫

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `nosql/mongodb/` | MongoDB 7 + Mongo Express | [README.md](./nosql/mongodb/README.md) |
| `nosql/redis/redis/` | Redis 本地快取服務（單節點） | [README.md](./nosql/redis/redis/README.md) |
| `nosql/redis/redis-sentinel/` | Redis 7.2 Sentinel 高可用架構（1 Master + 2 Replicas + 3 Sentinels） | [README.md](./nosql/redis/redis-sentinel/README.md) |
| `nosql/eventstoredb/` | EventStoreDB 事件儲存資料庫 | [README.md](./nosql/eventstoredb/README.md) |
| `nosql/axon-server/` | Axon Server 事件儲存與訊息路由（Web Console + gRPC） | [README.md](./nosql/axon-server/README.md) |

### `mq/` — 訊息佇列與事件串流

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `mq/kafka/kafka/` | Kafka 單節點 (KRaft 模式) + Kafka UI | [README.md](./mq/kafka/kafka/README.md) |
| `mq/kafka/kafka集群/` | Kafka 3 節點集群 + ZooKeeper + Kafka Manager | [README.md](./mq/kafka/kafka集群/README.md) |
| `mq/rabbitmq/rabbitmq3.x/` | RabbitMQ 3.x（含 Management UI） | [README.md](./mq/rabbitmq/rabbitmq3.x/README.md) |
| `mq/rabbitmq/rabbitmq4.x/` | RabbitMQ 4.x（原生 AMQP 1.0 + Quorum Queue + Inline Configs） | [README.md](./mq/rabbitmq/rabbitmq4.x/README.md) |
| `mq/artemis/` | Apache ActiveMQ Artemis（AMQP 1.0 / Multi-protocol + Web Console） | [README.md](./mq/artemis/README.md) |

### `storage/` — 物件儲存與檔案傳輸

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `storage/minio/` | MinIO S3 相容物件儲存 | [README.md](./storage/minio/README.md) |
| `storage/rustfs/` | RustFS S3 相容物件儲存 | [README.md](./storage/rustfs/README.md) |
| `storage/file-storage/` | SFTP / FTP / FTPS 模擬伺服器 + FileBrowser UI + MSSQL 2022 | [README.md](./storage/file-storage/README.md) |

### `architecture/` — 複合架構與平台整合

#### `architecture/observability/` — 可觀測性與日誌分析

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/observability/otel-lgtm-stack/` | OpenTelemetry Collector + LGTM Stack + RustFS（含完整圖文驗收指南） | [README.md](./architecture/observability/otel-lgtm-stack/README.md) |
| `architecture/observability/elk/` | Elasticsearch + Logstash + Kibana (v8.12.2，含測試與 Data View 指南) | [README.md](./architecture/observability/elk/README.md) |

#### `architecture/cdc/` — 資料同步（CDC）

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/cdc/debezium-mongodb/` | Debezium Connect + Kafka + PostgreSQL + MongoDB CDC 環境（含圖文與技術文件） | [README.md](./architecture/cdc/debezium-mongodb/README.md) |
| `architecture/cdc/debezium-elk-ollama/` | Debezium + Kafka + Logstash + ELK 9.2.8 + Ollama 知識庫即時同步與向量檢索環境 | [README.md](./architecture/cdc/debezium-elk-ollama/README.md) |

#### `architecture/cqrs/` — CQRS / Event Sourcing 架構

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/cqrs/cassandra-postgres/` | CQRS 讀寫分離基礎設施（Cassandra Write Side + PostgreSQL Read Side，適用 Pekko 等框架） | [README.md](./architecture/cqrs/cassandra-postgres/README.md) |

#### `architecture/microservices/` — 微服務治理與分散式交易

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/microservices/seata/` | Seata 1.8 分散式交易環境（Seata TC + Nacos 2.3 + MySQL 8 + Redis 7.2，含架構說明） | [README.md](./architecture/microservices/seata/README.md) |

#### `architecture/workflow/` — BPMN / 工作流程引擎

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/workflow/flowable/` | Flowable UI + PostgreSQL 14 流程引擎 | [README.md](./architecture/workflow/flowable/README.md) |
| `architecture/workflow/camunda/` | Camunda BPM Run + MySQL 8.0 流程引擎 | [README.md](./architecture/workflow/camunda/README.md) |

#### `architecture/devops/` — CI/CD 與 DevOps 平台

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/devops/gitlabci/` | GitLab CE + GitLab Runner + SonarQube + PostgreSQL CI/CD 環境（含圖文設定教學） | [README.md](./architecture/devops/gitlabci/README.md) |
| `architecture/devops/gitlab-ci-nexus/` | GitLab CE + Runner + SonarQube + Nexus 3 私有製品庫（含 5 階段圖文建置文件） | [README.md](./architecture/devops/gitlab-ci-nexus/README.md) |

#### `architecture/ai/` — AI / LLM 與 RAG 應用環境

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/ai/ollama/` | Ollama（NVIDIA GPU）+ Open WebUI 本地推論環境 | [README.md](./architecture/ai/ollama/README.md) |
| `architecture/ai/rag/` | RAG Stack（Ollama + Open WebUI + PostgreSQL pgvector + Redis） | [README.md](./architecture/ai/rag/README.md) |
| `architecture/ai/api-assistant/` | API 智能助手基礎設施（PostgreSQL pgvector + Ollama + MCP Server 預留） | [README.md](./architecture/ai/api-assistant/README.md) |

#### `architecture/bigdata/` — 大數據平台與分散式運算

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/bigdata/hadoop/` | Hadoop 大數據生態系（HDFS + YARN + Hive + Spark + HBase + ZooKeeper） | [README.md](./architecture/bigdata/hadoop/README.md) |
| `architecture/bigdata/modern-data-stack/` | 取代 Hadoop 的現代化雲原生資料架構（MinIO + Spark 3.5 + Airflow + Kafka + Axon + PG + Redis） | [README.md](./architecture/bigdata/modern-data-stack/README.md) |
| `architecture/bigdata/nifi/` | Apache NiFi 1.28.0 視覺化資料流整合與 ETL 引擎 | [README.md](./architecture/bigdata/nifi/README.md) |

#### `architecture/security/` — 資安與資料防護

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `architecture/security/dlp/` | DLP Local AI 敏感資料防護環境（Ollama + ONNX NER + DLP Module） | [README.md](./architecture/security/dlp/README.md) |
| `architecture/security/openbao/openbao/` | OpenBao 2.6.6 單節點 Raft 密鑰管理服務（含圖文設定與 `config.hcl` 說明） | [README.md](./architecture/security/openbao/openbao/README.md) |
| `architecture/security/openbao/openbao-cluster/` | OpenBao 2.6.6 3 節點 Raft HA 叢集 + Nginx LB（含 Failover 演練指南） | [README.md](./architecture/security/openbao/openbao-cluster/README.md) |

### `devtools/` — 開發與測試輔助工具

| 專案 / 目錄 | 說明 | README |
| :--- | :--- | :--- |
| `devtools/mailhog/` | MailHog 本地 SMTP 測試伺服器與 Web UI | [README.md](./devtools/mailhog/README.md) |

---

## 通用操作與注意事項

### 前置需求
- **Docker Desktop / Docker Engine** 與 **Docker Compose v2**
- 使用 GPU 加速的環境（`architecture/ai/ollama`、`architecture/ai/rag`、`architecture/ai/api-assistant`、`architecture/cdc/debezium-elk-ollama`、`architecture/security/dlp`）需具備 NVIDIA 顯示卡與 **NVIDIA Container Toolkit**

### 基本指令

進入對應服務目錄後執行：

```bash
# 啟動服務
docker compose up -d

# 查看狀態
docker compose ps

# 停止服務
docker compose down
```

### 連接埠衝突提醒
多組環境共用常見預設連接埠（例如 PostgreSQL `5432`、Redis `6379`、Kafka `9092`、Web UI `3000` / `8080` / `8888` / `9000`），同時啟動多組服務時請先確認連接埠未重疊，或自行調整對應 `docker-compose.yml` 的 Host Port 對應。
