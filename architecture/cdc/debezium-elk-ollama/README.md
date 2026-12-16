# Knowledge Base CDC + ELK + Local AI Stack (Debezium → Kafka → Logstash → Elasticsearch + Ollama)

基於 Docker Compose 建置的 **知識庫讀寫分離與即時同步（CDC → Search / Vector）** 環境，完整串接：

```mermaid
flowchart LR
    PG["PostgreSQL 15<br/>(Command Side: kb_master)"] -->|"WAL Logical Replication"| DBZ["Debezium Connect 2.6<br/>(:8083)"]
    DBZ -->|"pg_cdc.public.knowledge_document"| Kafka["Kafka KRaft<br/>(:9092)"]
    Kafka -.->|"觀測 Topic"| KafkaUI["Kafka UI (:8028)"]
    Kafka -->|"Consume CDC JSON"| Logstash["Logstash 9.2.8<br/>(拆封攤平 / 處理 CRUD)"]
    Logstash -->|"Index / Delete"| ES["Elasticsearch 9.2.8<br/>(Query Side: knowledge_vector)"]
    ES --> Kibana["Kibana 9.2.8 (:5601)"]
    Ollama["Ollama GPU (:11434)<br/>(Local LLM & Embedding)"] -.->|"向量與語意能力"| ES
```

---

## 目錄結構

```text
architecture/cdc/debezium-elk-ollama/
├── docker-compose.yml
├── run.sh
├── init-sql.txt
├── logstash/
│   └── pipeline/
│       └── logstash.conf
├── images/
└── README.md
```

![目錄結構準備](./images/01-directory-structure.png)

---

## 服務與連接埠總覽

所有服務皆運行於共用橋接網路 `cdc-elk-net`：

| 角色 | 服務 | Image | 容器名稱 | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Command DB** | `postgres` | `postgres:15` | `kb_postgres` | `5432` | DB: `kb_master`，帳密 `postgres`/`postgres`（已開啟 `wal_level=logical`） |
| **事件串流** | `kafka` | `confluentinc/cp-kafka:7.5.0` | `kb_kafka` | `9092` | KRaft 模式（免 ZooKeeper） |
| **Kafka 監控** | `kafka-ui` | `provectuslabs/kafka-ui:latest` | `kb_kafka_ui` | `8028` → `8080` | [http://localhost:8028](http://localhost:8028) |
| **CDC 擷取** | `debezium-connect` | `debezium/connect:2.6` | `kb_debezium_connect` | `8083` | Kafka Connect REST API（無 Schema JSON 輸出） |
| **Query 檢索引擎** | `elasticsearch` | `docker.elastic.co/elasticsearch/elasticsearch:9.2.8` | `kb_elasticsearch` | `19200` → `9200` | 單節點模式（關閉 Security、Heap `512m`） |
| **檢索與視覺化** | `kibana` | `docker.elastic.co/kibana/kibana:9.2.8` | `kb_kibana` | `5601` | [http://localhost:5601](http://localhost:5601) |
| **資料加工管線** | `logstash` | `docker.elastic.co/logstash/logstash:9.2.8` | `kb_logstash` | `5000` | 消費 Kafka CDC 事件，拆封攤平後同步至 ES `knowledge_vector` 索引 |
| **本地 AI 引擎** | `ollama` | `ollama/ollama:latest` | `kb_ollama` | `11434` | Local LLM & Embedding（已啟用 1 張 NVIDIA GPU 加速） |

---

## Logstash Pipeline 拆封與同步邏輯（[`logstash/pipeline/logstash.conf`](./logstash/pipeline/logstash.conf)）

| 區塊 | 處理邏輯 |
| :--- | :--- |
| **`input`** | 訂閱 Kafka Topic `pg_cdc.public.knowledge_document`（`group_id => "logstash_knowledge_sync_v2"`、`auto_offset_reset => "earliest"`） |
| **`filter`** | 1. 過濾掉不含 `op` 操作碼的非 CDC 封包。<br>2. 若 `op == "d"`（刪除），設定 ES `action = delete` 並取 `before.id` 作為 `doc_id`。<br>3. 若為 `c` / `u` / `r`（新增／更新／快照），設定 `action = index`、取 `after.id` 為 `doc_id`，並透過 Ruby filter 將 `after` 內的真實欄位攤平至最外層。<br>4. 移除 `before`、`after`、`source`、`op` 等 CDC 系統欄位，保持 ES 文件乾淨。 |
| **`output`** | 依動態 `action` 與 `document_id` 寫入 Elasticsearch 索引 **`knowledge_vector`**，並以 `rubydebug` 同步輸出至容器終端機供除錯。 |

---

## 建置與端到端驗證流程

### 1. 啟動所有容器

```bash
docker compose up -d
# 或執行
./run.sh
```

停止服務：

```bash
docker compose down
```

### 2. 在 PostgreSQL 建立 `knowledge_document` 資料表

連線至 `kb_postgres`（`localhost:5432`，DB `kb_master`），執行 [`init-sql.txt`](./init-sql.txt)：

```sql
-- 1. 建立實體資料表
CREATE TABLE knowledge_document (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT,
    author VARCHAR(100),
    category VARCHAR(50),
    status VARCHAR(50),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 2. 設定 WAL Replica Identity，確保 CDC 可捕捉完整異動
ALTER TABLE knowledge_document REPLICA IDENTITY DEFAULT;
```

### 3. 註冊 Debezium Connector

使用 Postman 或 `curl` 向 `http://localhost:8083/connectors/` 發送 `POST` 請求：

```bash
curl -X POST http://localhost:8083/connectors/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "knowledge-connector",
    "config": {
      "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
      "database.hostname": "kb_postgres",
      "database.port": "5432",
      "database.user": "postgres",
      "database.password": "postgres",
      "database.dbname": "kb_master",
      "topic.prefix": "pg_cdc",
      "table.include.list": "public.knowledge_document",
      "plugin.name": "pgoutput",
      "snapshot.mode": "initial"
    }
  }'
```

### 4. 寫入測試資料驗證（Command Side）

在 PostgreSQL 插入一筆測試文件：

```sql
INSERT INTO knowledge_document (
  id, title, content, author, category, status, created_at, updated_at
) VALUES (
  'doc-uuid-001',
  'CDC 實戰驗證：第一滴血',
  '如果你能在 Elasticsearch 看到這句話，代表 Debezium 到 Logstash 的任督二脈已經徹底打通了！',
  'Nick',
  'TECH_SPEC',
  'PUBLISHED',
  NOW(),
  NOW()
);
```

### 5. 逐段檢驗資料流

1. **檢查 Kafka（運輸車隊）**：開啟 Kafka UI（[http://localhost:8028](http://localhost:8028)），確認已自動建立 Topic `pg_cdc.public.knowledge_document`，切換至 **Messages** 頁籤可看到剛寫入的 CDC JSON 事件。
2. **檢查 Logstash（資料加工廠）**：檢視即時日誌，確認成功將 `after` 欄位攤平並送出：
   ```bash
   docker logs -f kb_logstash
   ```
   ![Logstash 即時處理日誌](./images/04-logstash-sync-log.png)
3. **檢查 Elasticsearch / Kibana（Query 端）**：開啟 Kibana（[http://localhost:5601](http://localhost:5601)）→ 左側選單 **Dev Tools**，執行搜尋：
   ```http
   GET knowledge_vector/_search
   ```
   > **註**：目前 [`logstash.conf`](./logstash/pipeline/logstash.conf) 輸出的索引名稱為 `knowledge_vector`（早期版本截圖中為 `knowledge_base`）。若需建立 Kibana Data View 步驟，可參考一般 ELK 指南。

   ![Kibana Dev Tools 查詢結果](./images/05-kibana-es-search-result.png)
