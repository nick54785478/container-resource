# PostgreSQL Publication 技術說明

**Publication** 是 PostgreSQL Logical Replication 的「資料來源定義」，用來定義**哪些 Table 的變更要被發布（publish）**。它本身不會傳輸資料，而是：

- 定義資料來源
- 提供給 Subscriber / Replication Client（例如 Debezium）使用

![Publication 概念圖](../images/pub-01-concept.png)

> **核心概念**：`Publication = 可被複製的 Table 清單`

---

## Publication 在 CDC 架構中的位置

![Publication 在 CDC 架構中的位置](../images/pub-02-cdc-position.png)

負責告訴 Replication System 哪些 Table 的 WAL（Write-Ahead Log）需要被解碼。

---

## Publication 的兩種模式

### 1. `ALL TABLES`（全部資料表）

```sql
CREATE PUBLICATION dbz_publication FOR ALL TABLES;
```

![ALL TABLES 特性](../images/pub-03-all-tables.png)

> **注意**：未來新建立的 Table 也會自動納入 CDC 監控範圍。

### 2. 指定 Table

```sql
CREATE PUBLICATION dbz_publication
FOR TABLE products, orders;
```

![指定 Table 特性](../images/pub-04-specific-tables.png)

---

## Publication 常用 SQL 指令

### 建立 Publication

```sql
-- 單一 Table
CREATE PUBLICATION dbz_publication
FOR TABLE products;

-- 多個 Table
CREATE PUBLICATION dbz_publication
FOR TABLE products, orders;

-- 所有 Table
CREATE PUBLICATION dbz_publication
FOR ALL TABLES;

-- 指定監聽的操作類型
CREATE PUBLICATION dbz_publication
FOR TABLE products
WITH (publish = 'insert, update, delete');
```

### 修改 Publication

```sql
-- 新增 Table
ALTER PUBLICATION dbz_publication
ADD TABLE outbox_entries;

-- 移除 Table
ALTER PUBLICATION dbz_publication
DROP TABLE products;

-- 修改 publish 行為
ALTER PUBLICATION dbz_publication
SET (publish = 'insert, update');
```

### 刪除與查詢 Publication

```sql
-- 刪除 Publication
DROP PUBLICATION dbz_publication;

-- 查看所有 Publication
SELECT * FROM pg_publication;
```

---

## Publication 與 Replication Slot 的關係

Publication 本身**不會記錄讀取位置**，WAL 讀取進度是由 **Replication Slot** 管理的。三者分工如下：

- **Publication** → 定義要發布哪些資料
- **Replication Slot** → 記錄 WAL 讀取位置（確保斷線重啟不漏資料）
- **Subscriber** → 實際讀取資料（如 Debezium）

![Publication 與 Replication Slot 關係](../images/pub-05-slot-relation.png)

---

## Publication 與 Debezium 的關係

在 Debezium Connector 設定中指定 `publication.name`：

![Debezium Connector Publication 設定](../images/pub-06-debezium-config.png)

- Debezium **只會監控該 Publication 裡包含的 Table**。
- 如果某個 Table 沒有加入 Publication，異動時 **不會觸發 CDC 事件**。
