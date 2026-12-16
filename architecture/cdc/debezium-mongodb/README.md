# CDC (Debezium Connector + Kafka + PostgreSQL + MongoDB)

基於 Docker Compose 建置的變更資料擷取（Change Data Capture, CDC）環境，整合 **PostgreSQL 15**（啟用 Logical Replication `wal_level=logical`）、**Debezium Connect 2.6**、**Kafka (KRaft)**、**Kafka UI** 與 **MongoDB**。

## CDC 整體架構

![CDC 整體架構](./images/04-cdc-architecture.png)

## 目錄結構

```text
architecture/cdc/debezium-mongodb/
├── docker-compose.yml
├── postgres-connector.json
├── run.sh
├── docs/
│   ├── publication.md            # PostgreSQL Publication 技術說明
│   └── postgres-connector.md     # postgres-connector.json 參數詳解
├── images/
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 用途 / Web UI |
| :--- | :--- | :--- | :--- | :--- |
| **Kafka** | `confluentinc/cp-kafka:7.5.0` | `cdc-kafka` | `9092` | 事件串流 Broker（KRaft 模式） |
| **PostgreSQL** | `postgres:15` | `cdc-postgres` | `5432` | 來源資料庫（已開啟 `wal_level=logical`） |
| **Debezium Connect** | `debezium/connect:2.6` | `cdc-debezium-connect` | `8083` | Kafka Connect REST API（監聽 WAL 轉成 Kafka Event） |
| **Kafka UI** | `provectuslabs/kafka-ui:latest` | `cdc-kafka-ui` | `8028` → `8080` | Web 管理介面（[http://localhost:8028](http://localhost:8028)） |
| **MongoDB** | `mongo:7` | `cdc-mongodb` | `27017` | 目標端 NoSQL 資料庫 |
| **Mongo Express** | `mongo-express:1.0.2` | `cdc-mongo-express` | `8081` | MongoDB Web UI（[http://localhost:8081](http://localhost:8081)） |

---

## 建置與測試流程（Debezium + Kafka + PostgreSQL）

### 1. 啟動 Docker 容器

在目錄下執行：

```bash
docker compose up -d
# 或執行
./run.sh
```

看到所有容器正常運行即代表建置成功：

![容器建置成功畫面](./images/01-docker-containers-up.png)

停止服務：

```bash
docker compose down
```

### 2. 在 PostgreSQL 建立測試資料表與 Publication

連線至 PostgreSQL 後，建立測試資料表 `orders`：

```sql
CREATE TABLE orders (
  id SERIAL PRIMARY KEY,
  name VARCHAR(50)
);
```

建立 **Publication**（二擇一）：

- **監聽所有資料表**（包含現在以及未來建立的所有 Table）：
  ```sql
  CREATE PUBLICATION dbz_publication FOR ALL TABLES;
  ```
- **僅監聽特定資料表**：
  ```sql
  CREATE PUBLICATION dbz_publication FOR TABLE orders;
  ```

> **建置提醒**：Debezium 只會擷取已加入 `dbz_publication` 的資料表變更；若採「指定資料表」模式，後續新增表時需執行 `ALTER PUBLICATION dbz_publication ADD TABLE <table_name>;`，亦可透過 `SELECT * FROM pg_publication;` 檢查現有 Publication（完整說明見 [`docs/publication.md`](./docs/publication.md)）。

### 3. 註冊 Debezium PostgreSQL Connector

[`postgres-connector.json`](./postgres-connector.json) 是 Debezium 在 Apache Kafka Connect 上註冊的 Connector 設定，用途是將資料庫 Transaction Log（WAL）即時轉換為 Kafka Event：

```json
{
  "name": "postgres-connector",
  "config": {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "database.hostname": "cdc-postgres",
    "database.port": "5432",
    "database.user": "postgres",
    "database.password": "postgres",
    "database.dbname": "product-management",
    "topic.prefix": "postgres",
    "plugin.name": "pgoutput",
    "publication.name": "dbz_publication",
    "slot.name": "debezium_slot"
  }
}
```

> **提示**：請確認 `database.hostname`（容器名稱 `cdc-postgres`）與 `database.dbname`（例如 `product-management` 或 `demo`）與您的實際 PostgreSQL 資料庫名稱一致。

#### 關鍵參數說明（詳見 [`docs/postgres-connector.md`](./docs/postgres-connector.md)）

| 參數 | 設定值 | 說明 |
| :--- | :--- | :--- |
| `connector.class` | `PostgresConnector` | 指定使用 Debezium PostgreSQL CDC Connector |
| `database.*` | `cdc-postgres:5432` 等 | 來源 PostgreSQL 容器連線資訊與目標資料庫名稱 |
| `topic.prefix` | `postgres` | Kafka Topic 命名規則為 `<topic.prefix>.<schema>.<table>`（如 `postgres.public.orders`） |
| `plugin.name` | `pgoutput` | PostgreSQL 官方內建 Logical Replication Decoding Plugin |
| `publication.name` | `dbz_publication` | 對應 PostgreSQL 建立的 Publication，決定監聽哪些 Table |
| `slot.name` | `debezium_slot` | Replication Slot 名稱，記錄 WAL 讀取位置確保重啟不漏資料 |

執行以下指令向 Kafka Connect（`http://localhost:8083/connectors`）註冊 Connector：

```bash
curl -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  -d @postgres-connector.json
```

### 4. 測試 CDC 變更擷取

在 PostgreSQL 插入一筆測試資料：

```sql
INSERT INTO orders(name) VALUES ('order1');
```

### 5. 於 Kafka UI 驗證事件

1. 開啟 Kafka UI（[http://localhost:8028](http://localhost:8028)），找到自動建立的 Topic：`postgres.public.orders`（格式為 `<topic.prefix>.<schema>.<table>`）。

![Kafka UI 查看 Topic](./images/02-kafka-ui-topic.png)

2. 點開該 Topic 查看 Messages，若看到剛才寫入的資料變更事件，即代表 PostgreSQL → Debezium → Kafka CDC 串接成功：

![Kafka UI 收到 CDC 變更事件](./images/03-kafka-ui-cdc-message.png)

---

## 延伸技術文件

- [PostgreSQL Publication 技術說明](./docs/publication.md)
- [`postgres-connector.json` 設定詳解](./docs/postgres-connector.md)
