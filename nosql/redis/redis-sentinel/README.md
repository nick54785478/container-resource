# Redis Sentinel 高可用架構（1 Master + 2 Replicas + 3 Sentinels）

基於 Docker Compose 建置的 **Redis 7.2 Sentinel** 高可用（HA）與自動故障轉移（Failover）環境。

## 架構總覽（1 主 2 從 3 哨兵）

本架構將**資料儲存層（Data Nodes）**與**監控決策層（Sentinel Nodes）**分離，透過主從非同步複製與多數決選舉機制，解決單節點 Redis 的單點故障（SPOF）問題：

```mermaid
flowchart TB
    AP["應用程式 (AP / Redis Client)"] -->|"1. 查詢 mymaster 與訂閱切換 (:26379)"| Sentinels
    AP ==>|"2. 直連當前 Master 讀寫 (:6379)"| Master

    subgraph Sentinels["監控決策層（3 Sentinels，Quorum = 2）"]
        S1["redis-sentinel-1<br/>:26379"]
        S2["redis-sentinel-2<br/>:26380"]
        S3["redis-sentinel-3<br/>:26381"]
        S1 <-->|"Gossip 互相偵測與投票"| S2
        S2 <--> S3
        S1 <--> S3
    end

    subgraph Data["資料儲存層（1 Master + 2 Replicas）"]
        Master["redis-master (:6379)<br/>讀寫主節點 · RDB + AOF 混合"]
        R1["redis-replica-1 (:6380)<br/>唯讀從節點 · RDB"]
        R2["redis-replica-2 (:6381)<br/>唯讀從節點 · RDB"]
        Master -->|"非同步資料複製"| R1
        Master -->|"非同步資料複製"| R2
    end

    Sentinels -.->|"心跳監控 / 自動故障轉移"| Data
```

- **1 主 2 從（資料層）**：`redis-master` 負責處理所有寫入並將資料非同步複製至 `redis-replica-1`、`redis-replica-2`；即使 1 台資料節點故障，仍保留至少 1 份完整備份可立即接管服務。
- **3 哨兵（監控層，Quorum = 2）**：採用奇數節點設計，避免偶數節點發生腦裂（Split-Brain）平票。當至少 **2 台**哨兵同時判定 Master 斷線（主觀下線 `+sdown` → 客觀下線 `+odown`），即啟動選舉選出 Leader 哨兵，自動將其中一台 Replica 升格為新 Master（`+switch-master`），並將其餘節點改為跟隨新 Master。
- **服務發現（不需反向代理）**：AP 透過 Client 驅動連線至 Sentinel（`26379`）取得當前 Master 位址後直接讀寫，Failover 發生時自動切換，詳見 [`docs/app-connection-guide.md`](./docs/app-connection-guide.md)。

## 目錄結構

```text
nosql/redis/redis-sentinel/
├── docker-compose.yml
├── sentinel.conf
├── run.sh
├── docs/
│   ├── app-connection-guide.md # AP 介接 Redis Sentinel 連線指南（Docker & K8s）
│   ├── recovery-mechanism.md   # 本環境實際資料復原機制解析
│   ├── rdb-vs-aof.md           # RDB vs AOF 與混合持久化原理說明
│   ├── rdb-test.md             # RDB 持久化測試指南
│   ├── sentinel-test.md        # Sentinel 故障轉移測試指南
│   └── images/
└── README.md
```

## 服務與連接埠

| 角色 | 容器名稱 | Image | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **Redis Master** | `redis-master` | `redis:7.2` | `6379` | 啟用 **RDB + AOF 混合持久化**（掛載 `./data/master`），密碼 `redis123` |
| **Redis Replica 1** | `redis-replica-1` | `redis:7.2` | `6380` → `6379` | 複製自 `redis-master`，啟用 **RDB 持久化**（掛載 `./data/replica-1`），密碼 `redis123` |
| **Redis Replica 2** | `redis-replica-2` | `redis:7.2` | `6381` → `6379` | 複製自 `redis-master`，啟用 **RDB 持久化**（掛載 `./data/replica-2`），密碼 `redis123` |
| **Sentinel 1** | `redis-sentinel-1` | `redis:7.2` | `26379` | 監控 `mymaster`（Quorum = `2`） |
| **Sentinel 2** | `redis-sentinel-2` | `redis:7.2` | `26380` → `26379` | 監控 `mymaster`（Quorum = `2`） |
| **Sentinel 3** | `redis-sentinel-3` | `redis:7.2` | `26381` → `26379` | 監控 `mymaster`（Quorum = `2`） |

> 每個 Sentinel 容器啟動時會將唯讀範本 [`sentinel.conf`](./sentinel.conf) 複製到容器內 `/etc/sentinel.conf` 並賦予寫入權限，避免 Failover 時修改設定檔發生唯讀錯誤，同時不汙染本機範本檔。

## Sentinel 關鍵設定（[`sentinel.conf`](./sentinel.conf)）

- **主節點名稱**：`mymaster`（監控目標 `redis-master:6379`，法定人數 Quorum `2`）
- **認證密碼**：`redis123`
- **DNS 解析**：啟用 `sentinel resolve-hostnames yes` 與 `sentinel announce-hostnames yes`
- **Failover 參數**：`down-after-milliseconds 3000`（3 秒無回應判定主觀下線）、`failover-timeout 10000`（10 秒）、`parallel-syncs 1`

## 持久化與災害復原機制（RDB / AOF）

本環境針對資料落地與異常重啟復原採用「**Master 混合持久化（RDB + AOF）＋ Replica 純 RDB**」配置：

- **Master（`redis-master`）— RDB + AOF 混合持久化**：
  - **RDB 快照**：`--save 900 1 --save 300 10 --save 60 10000`（產出 `/data/dump.rdb`）
  - **AOF 混合模式**：`--appendonly yes --aof-use-rdb-preamble yes`（Redis 7.2 Multi-Part AOF 存放於 `/data/appendonlydir/`，兼顧秒級資料完整度與快速重啟恢復）
  - **重啟載入順序**：同時啟用 RDB 與 AOF 時，Redis 會**優先載入 AOF**（`DB loaded from append only file`）。
- **Replicas（`redis-replica-1` / `redis-replica-2`）— RDB 快照**：
  - 啟用相同 `--save` 條件將快照寫入 `./data/replica-1` 與 `./data/replica-2`，重啟時優先載入本地 `dump.rdb` 後再向當前 Master 同步增量資料。
  - 若生產環境希望任意 Replica 在 Failover 升格為新 Master 後同樣具備秒級 AOF 保護，可於兩個 Replica 補上 `--appendonly yes --aof-use-rdb-preamble yes`。

> 詳細原理、刷盤策略與復原流程請參閱 [`docs/recovery-mechanism.md`](./docs/recovery-mechanism.md) 與 [`docs/rdb-vs-aof.md`](./docs/rdb-vs-aof.md)。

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

## 常用驗證指令

```bash
# 查看主從複製狀態
docker exec -it redis-master redis-cli -a redis123 INFO replication

# 查詢 Sentinel 當前監控的 Master 資訊
docker exec -it redis-sentinel-1 redis-cli -p 26379 SENTINEL get-master-addr-by-name mymaster

# 模擬 Master 故障測試自動 Failover
docker stop redis-master
```

## 持久化架構與測試文件

- [應用程式（AP）介接 Redis Sentinel 連線指南](./docs/app-connection-guide.md)（總機模式原理、為何不需 Nginx、Docker 與 K8s 配置範例）
- [本專案 Redis Sentinel 資料復原機制說明](./docs/recovery-mechanism.md)（分析本環境 Master 混合模式與 Replica 純 RDB 配置）
- [Redis 持久化機制解析：RDB vs AOF 與混合模式](./docs/rdb-vs-aof.md)（原理、刷盤策略與優缺點對照）
- [Redis RDB 持久化測試指南](./docs/rdb-test.md)
- [Redis 哨兵（Sentinel）故障轉移測試指南](./docs/sentinel-test.md)
