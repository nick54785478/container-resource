# Seata 分散式交易微服務基礎設施 (Seata TC + Nacos + MySQL 8 + Redis)

基於 Docker Compose 建置的微服務分散式交易（Distributed Transaction）環境，整合 **Apache Seata 1.8.0（TC Server，DB 持久化模式）**、**Nacos 2.3.2（註冊與配置中心）**、**MySQL 8.0.33** 與 **Redis 7.2**。

---

## Seata 分散式交易架構說明

Seata（Simple Extensible Autonomous Transaction Architecture）透過三大核心角色協調跨微服務、跨資料庫的分散式交易一致性：

| 核心角色 | 全名 | 職責 |
| :--- | :--- | :--- |
| **TC** | Transaction Coordinator（交易協調者） | 本環境中的 **`seata-tc-server`**。維護全域交易與分支交易的狀態，驅動全域提交（Commit）或全域回滾（Rollback），並管理全域鎖（Global Lock）。 |
| **TM** | Transaction Manager（交易管理者） | 嵌入於發起交易的微服務（如 Order Service，透過 `@GlobalTransactional` 標註）。負責向 TC 申請開啟全域交易（取得 `XID`），並決定最終提交或回滾。 |
| **RM** | Resource Manager（資源管理者） | 嵌入於各個參與分支交易的微服務（如 Inventory / Account Service）。負責向 TC 註冊分支交易、回報分支狀態，並依 TC 指令執行本地提交或透過 `undo_log` 進行反向補償回滾。 |

### AT 模式標準執行流程（兩階段提交）

```mermaid
sequenceDiagram
    participant TM as TM (發起方微服務)
    participant TC as TC (seata-tc-server :8091)
    participant RM as RM (下游微服務)
    participant DB as MySQL (業務表 + undo_log)

    TM->>TC: 1. Begin Global Transaction
    TC-->>TM: 回傳全域交易識別碼 XID
    TM->>RM: 2. 傳遞 XID 呼叫下游服務
    RM->>TC: 3. Register Branch & 申請全域鎖
    RM->>DB: 4. 寫入業務資料 + 記錄前後鏡像至 undo_log (一階段本地提交)
    RM->>TC: 5. Report Branch Status
    TM->>TC: 6. Global Commit / Rollback (XID)
    alt 全部成功 (Commit)
        TC->>RM: 7a. 通知非同步刪除 undo_log
    else 任一失敗 (Rollback)
        TC->>RM: 7b. 通知讀取 undo_log 產生反向 SQL 補償回滾
    end
```

### Seata 四種交易模式對照

| 模式 | 特點與適用場景 |
| :--- | :--- |
| **AT（預設推薦）** | 對業務程式碼無侵入（自動代理 `DataSource` 與記錄 `undo_log`），一階段直接提交本地交易釋放資料庫鎖，效能佳，適合多數 RDBMS 微服務場景。 |
| **TCC** | 需手動實作 `Try` / `Confirm` / `Cancel` 三階段介面，不依賴資料庫交易，適合高併發或跨非關聯資源（如 Redis、外部 API）。 |
| **SAGA** | 長交易解決方案（狀態機驅動），各參與方直接提交，失敗時依序執行補償服務，適合跨系統長流程或第三方服務整合。 |
| **XA** | 基於資料庫原生 XA 協議的強一致性兩階段提交，一階段持鎖至全域結束，適合對強一致性要求極高但併發較低的場景。 |

---

## 目錄結構

```text
architecture/microservices/seata/
├── docker-compose.yml
├── run.sh
├── scripts/
│   └── sql/                  # 掛載至 MySQL /docker-entrypoint-initdb.d（初始化 seata_server 與 undo_log 等表）
└── README.md
```

---

## 服務與連接埠總覽

| 服務 | Image | 容器名稱 | 連接埠 | 預設帳密 / 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **Seata Server (TC)** | `seataio/seata-server:1.8.0` | `seata-tc-server` | `8091` (Netty RPC), `7091` (Console) | [http://localhost:7091](http://localhost:7091)（`STORE_MODE=db`，資料寫入 MySQL `seata_server` 庫） |
| **Nacos** | `nacos/nacos-server:v2.3.2` | `seata-nacos` | `8848` (HTTP), `9848`/`9849` (gRPC) | [http://localhost:8848/nacos](http://localhost:8848/nacos)（Standalone 模式，關閉認證 `NACOS_AUTH_ENABLE=false`） |
| **MySQL 8.0** | `mysql:8.0.33` | `seata-mysql` | `3307` → `3306` | 帳號 `root` / 密碼 `root_password`（掛載 `./scripts/sql` 自動初始化） |
| **Redis 7.2** | `redis:7.2-alpine` | `seata-redis` | `6379` | 啟用 AOF 持久化（快取與分散式鎖） |

> **DB 持久化模式提醒**：Seata Server 設定為 `STORE_MODE=db` 並連線至 `jdbc:mysql://mysql:3306/seata_server`。請確保 `./scripts/sql/` 內包含 Seata TC 所需的 `seata_server` 資料庫建表腳本（`global_table`、`branch_table`、`lock_table`、`distributed_lock`），以及各業務資料庫的 `undo_log` 表。

---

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
