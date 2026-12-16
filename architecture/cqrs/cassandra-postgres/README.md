# CQRS / Event Sourcing Stack (Cassandra + PostgreSQL)

基於 Docker Compose 建置的 **CQRS（Command Query Responsibility Segregation）** 讀寫分離與 Event Sourcing 基礎設施環境（適用 Apache Pekko Persistence & Projection 等事件溯源框架）：

- **Write Side（寫入端）**：使用 **Cassandra 4.1** 作為 Event Journal 與 Snapshot Store
- **Read Side（讀取端）**：使用 **PostgreSQL 15** 作為 Projection 與 Dashboard View 查詢資料庫

## 目錄結構

```text
architecture/cqrs/cassandra-postgres/
├── docker-compose.yml
├── run.sh
├── 執行前動作.txt
└── README.md
```

## 服務與連接埠

| 角色 | 服務 | Image | 容器名稱 | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Write Side** | **Cassandra** | `cassandra:4.1` | `pekko-collab-cassandra` | `9042` | Cluster: `PekkoCollabCluster`（Heap 限制 `256M ~ 1024M`） |
| **Read Side** | **PostgreSQL** | `postgres:15-alpine` | `pekko-collab-postgres` | `5432` | DB: `pekko_read_db`，帳號 `postgres` / 密碼 `postgres` |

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

## 執行前初始化（Cassandra Projection Schema）

容器啟動並待 Cassandra 進入 `healthy` 狀態後，需進入 Cassandra（例如使用 `cqlsh` 或 DBeaver 連線 `localhost:9042`）建立 `pekko_projection` Keyspace 與資料表（完整指令亦存放於 [`執行前動作.txt`](./執行前動作.txt)）：

```bash
docker exec -it pekko-collab-cassandra cqlsh
```

於 `cqlsh` 中執行以下 CQL：

```sql
CREATE KEYSPACE IF NOT EXISTS pekko_projection
WITH REPLICATION = { 'class' : 'SimpleStrategy', 'replication_factor' : 1 };

-- 1. 建立書籤表 (Offset Store)
CREATE TABLE IF NOT EXISTS pekko_projection.offset_store (
  projection_name text,
  partition int,
  projection_key text,
  offset text,
  manifest text,
  last_updated timestamp,
  PRIMARY KEY ((projection_name, partition), projection_key)
);

-- 2. 建立管理表 (Projection Management)
CREATE TABLE IF NOT EXISTS pekko_projection.projection_management (
  projection_name text,
  partition int,
  projection_key text,
  paused boolean,
  last_updated timestamp,
  PRIMARY KEY ((projection_name, partition), projection_key)
);
```
