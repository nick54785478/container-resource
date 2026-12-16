# `postgres-connector.json` 設定詳解

[`postgres-connector.json`](../postgres-connector.json) 是向 Kafka Connect 註冊 Debezium PostgreSQL Connector 時使用的設定檔：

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

---

## 逐項參數說明

### 1. Connector 類型

```json
"connector.class": "io.debezium.connector.postgresql.PostgresConnector"
```

指定使用 Debezium 的 PostgreSQL CDC Connector。

### 2. DB 連線資訊

```json
"database.hostname": "cdc-postgres",
"database.port": "5432",
"database.user": "postgres",
"database.password": "postgres",
"database.dbname": "product-management"
```

![DB 連線資訊說明](../images/conn-01-db-connection.png)

### 3. Kafka Topic 前綴（`topic.prefix`）

```json
"topic.prefix": "postgres"
```

會替產出的 Kafka Topic 加上前綴，命名格式為：

```text
<topic.prefix>.<schema>.<table>
```

範例：
- `postgres.public.orders`
- `postgres.public.customers`

### 4. PostgreSQL Logical Decoding Plugin（`plugin.name`）

```json
"plugin.name": "pgoutput"
```

使用 `pgoutput`（PostgreSQL 官方內建的 Logical Replication Plugin，無需額外安裝第三方外掛）。

![pgoutput Plugin 說明](../images/conn-02-pgoutput.png)

### 5. Publication（`publication.name`）

```json
"publication.name": "dbz_publication"
```

對應 PostgreSQL 內建立的 Publication（例如 `CREATE PUBLICATION dbz_publication FOR ALL TABLES;`），定義要監聽的資料表清單。詳細說明請參考 [`publication.md`](./publication.md)。

### 6. Replication Slot（`slot.name`）

```json
"slot.name": "debezium_slot"
```

Replication Slot 負責記錄目前已讀取到哪個 WAL 位置，主要好處：
- Debezium 異常重啟（crash）時**不會遺漏資料**
- 重啟後可自動從最後紀錄的 WAL 位置接續讀取
