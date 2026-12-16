# Modern Data Stack (Cloud-Native Lakehouse & Event-Driven Stack)

本專案為取代傳統 **Hadoop 生態系（HDFS / YARN / Hive / HBase / ZooKeeper）** 所設計的現代化 **Cloud-Native 存算分離與事件驅動基礎設施**，整合 **PostgreSQL、Redis、Kafka (KRaft)、MinIO、Axon Server、Apache Spark 3.5 與 Apache Airflow 2.9**，支撐微服務交易、CQRS 事件溯源與批次推薦運算（Spark ALS）。

---

## 架構演進對照：為何取代傳統 Hadoop？

相較於 [`architecture/bigdata/hadoop`](../hadoop/README.md)，本架構全面拔除厚重的 HDFS / YARN / HBase / ZooKeeper 依賴，改以雲原生標準元件實現**存算分離**與**即時事件驅動**：

| 能力維度 | 舊有 Hadoop 生態系 | 本專案 Cloud-Native 架構 | 演進優勢 |
| :--- | :--- | :--- | :--- |
| **底層分散式儲存** | HDFS (`NameNode` + `DataNode`) | **MinIO（S3 相容物件儲存）** | 存算分離、標準 S3 API、無 NameNode 單點與小檔案瓶頸，易於整合 Apache Iceberg / Parquet |
| **線上低延遲讀取／快取** | HBase + ZooKeeper | **Redis 7** + **PostgreSQL 15** | 記憶體與維運成本大幅降低，Redis 承接毫秒級推薦結果快取與網關限流，PostgreSQL 承接關聯交易與 Airflow Metadata |
| **事件串流與資料寫入** | 批次直接寫入 HDFS | **Kafka 7.5（KRaft 模式）+ Kafka UI** | 無需 ZooKeeper，以即時事件流解耦微服務與資料管線，並提供內外雙網監聽 |
| **DDD / CQRS 事件溯源** | 無 | **Axon Server** | 原生提供 Event Store 與 Command / Event / Query Routing |
| **大數據運算引擎** | Spark 3.0 on YARN + Hive | **Apache Spark 3.5.1（Standalone）** | 移除 YARN 與 Hive 層，輕量化啟動，專注分散式批次計算（如 ALS 推薦模型） |
| **排程與工作流編排** | YARN / 手動觸發 | **Apache Airflow 2.9.2（DockerOperator）** | 透過掛載 `docker.sock` 動態啟動臨時 Maven 容器執行 Spark Job，執行完畢自動銷毀 |
| **叢集協調依賴** | ZooKeeper 3.8 | **零 ZooKeeper 依賴** | 簡化整體拓樸與故障點 |

---

## 系統資料流與架構圖

```mermaid
flowchart LR
    App["Spring Boot 微服務 / Host"] -->|"localhost:9092"| Kafka["Kafka (KRaft)"]
    App -->|"localhost:8124 (gRPC)"| Axon["Axon Server"]
    App -->|"localhost:5432"| PG["PostgreSQL 15"]
    App -->|"localhost:6379"| Redis["Redis 7"]

    Kafka -.->|"INTERNAL:29092"| KafkaUI["Kafka UI (:8090)"]

    Airflow["Airflow Scheduler / Webserver (:8888)"] -->|"docker.sock (DockerOperator)"| MavenJob["臨時 Maven 容器 (Spark ALS Job)"]
    MavenJob -->|"讀取 / 寫入物件"| MinIO["MinIO S3 (:9000)"]
    MavenJob -->|"寫入推薦快取"| Redis
    MavenJob -.->|"提交分散式運算"| Spark["Spark 3.5 Master/Worker (:8080)"]
    Airflow -->|"Metadata DB"| PG
```

---

## 目錄結構

```text
architecture/bigdata/modern-data-stack/
├── docker-compose.yml
├── run.sh
├── .gitignore
├── airflow_integration_docs.md
├── airflow/
│   └── dags/
│       └── recommendation_dag.py   # Spark ALS 每日批次推薦排程 DAG
└── README.md
```

> 執行期產生的 `airflow/logs/` 與 `__pycache__/` 已透過 `.gitignore` 忽略。

---

## 服務與連接埠總覽

所有服務皆加入共用橋接網路 `ecommerce-network`，且設定 `restart: "no"` 避免 Docker Desktop 開機自動佔用本機資源。

| # | 服務名稱 | Image | 連接埠 | 預設帳密 / 關鍵設定 |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `ecommerce-postgres` | `postgres:15-alpine` | `5432` | DB: `ecommerce_db`，帳號 `postgres` / 密碼 `postgres`（同時作為業務庫與 Airflow Metadata DB） |
| 2 | `ecommerce-redis` | `redis:7-alpine` | `6379` | 密碼：`ecommerce_redis_pass`（網關限流、分散式快取與推薦結果儲存） |
| 3 | `ecommerce-kafka` | `confluentinc/cp-kafka:7.5.0` | `9092` (對外), `29092` (容器內網) | KRaft 模式（`broker,controller`），`INTERNAL://ecommerce-kafka:29092`、`EXTERNAL://localhost:9092` |
| 4 | `ecommerce-kafka-ui` | `provectuslabs/kafka-ui:latest` | `8090` → `8080` | [http://localhost:8090](http://localhost:8090)（透過內網連接 `ecommerce-kafka:29092`） |
| 5 | `ecommerce-minio` | `minio/minio:latest` | `9000` (S3 API), `9001` (Console) | [http://localhost:9001](http://localhost:9001)，帳號 `minioadmin` / 密碼 `minioadmin` |
| 6 | `ecommerce-axon-server` | `axoniq/axonserver:latest-dev` | `8024` (UI), `8124` (gRPC) | [http://localhost:8024](http://localhost:8024)（Standalone Dev Mode，事件與設定卷分離掛載） |
| 7 | `ecommerce-spark-master` | `apache/spark:3.5.1` | `8080` (UI), `7077` (Master) | [http://localhost:8080](http://localhost:8080) |
| 8 | `ecommerce-spark-worker` | `apache/spark:3.5.1` | `8081` (UI) | [http://localhost:8081](http://localhost:8081)（連線 `spark://ecommerce-spark-master:7077`） |
| 9 | `ecommerce-airflow-webserver` | `apache/airflow:2.9.2` | `8888` → `8080` | [http://localhost:8888](http://localhost:8888)（`LocalExecutor`，掛載 `docker.sock`） |
| 10 | `ecommerce-airflow-scheduler` | `apache/airflow:2.9.2` | — | 負責掃描 `./airflow/dags` 並排程觸發 `DockerOperator` 任務 |

---

## 核心架構設計解析

### 1. Kafka KRaft 內外雙網監聽設計
- **`INTERNAL://ecommerce-kafka:29092`**：供同一個 Docker 網路內的容器（如 `ecommerce-kafka-ui`、其他容器化服務）通訊。
- **`EXTERNAL://localhost:9092`**：供宿主機（Windows IDE / 本機 Spring Boot）直接透過 `localhost:9092` 連線，避免 Docker 內外網位址解析衝突。

### 2. Airflow + `DockerOperator` 動態執行 Java Spark Job
為避免將 Java / Maven 塞入 Python-based 的 Airflow 容器中，本專案採用雲原生容器調度模式（詳見 [`airflow_integration_docs.md`](./airflow_integration_docs.md)）：
- 透過 YAML Anchor（`x-airflow-common`）將宿主機 `/var/run/docker.sock` 掛載給 Airflow。
- [`airflow/dags/recommendation_dag.py`](./airflow/dags/recommendation_dag.py) 定義每日排程 `spark_recommender_batch`：觸發時動態啟動 `maven:3.9.6-eclipse-temurin-17` 臨時容器，加入 `ecommerce_ecommerce-network` 存取 `ecommerce-minio:9000` 與 `ecommerce-redis`，執行完 `RecommenderBatchJob` 後以 `auto_remove='force'` 自動清除容器。

> **注意**：`recommendation_dag.py` 內的 `Mount` 路徑預設綁定宿主機原始碼路徑（`D:/桌面/MonoRepository/e-commerce-platform`），更換開發環境時請同步調整該路徑。

---

## 快速啟動與常用操作

### 啟動與停止

```bash
# 啟動所有服務
docker compose up -d
# 或執行
./run.sh

# 停止服務
docker compose down
```

### Airflow 首次初始化（全新資料庫時執行）

若 `ecommerce_db` 尚未建立 Airflow 資料表與管理者帳號，啟動後可執行一次初始化：

```bash
docker exec -it ecommerce-airflow-webserver airflow db migrate
docker exec -it ecommerce-airflow-webserver airflow users create \
  --username admin --password admin \
  --firstname Admin --lastname User \
  --role Admin --email admin@example.com
```

### 常見問題排解

- **新增 DAG 後在 Airflow UI 看不到**：Airflow Scheduler 預設每 5 分鐘掃描一次 `dags/` 目錄，可重啟 Scheduler 強制立即掃描：
  ```bash
  docker restart ecommerce-airflow-scheduler
  ```
- **IDE 開啟 `recommendation_dag.py` 顯示缺少 `airflow` / `docker` 套件**：因 DAG 實際運行於 Airflow 容器內，本機 Python 環境未安裝這些套件屬正常現象，可忽略。
