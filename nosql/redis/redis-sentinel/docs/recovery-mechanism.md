# 本專案 Redis Sentinel 資料復原機制說明

本文件解析 [`docker-compose.yml`](../docker-compose.yml) 中各節點實際啟用的持久化與資料復原策略，以及在重啟與 Sentinel 故障轉移（Failover）時的實際行為。

---

## 結論總覽：本環境採用哪一種機制？

本環境為**「Master 混合持久化（RDB + AOF）＋ Replica 純 RDB」**的非對稱配置：

| 節點 | 實際啟用機制 | 對應設定參數 | 磁碟掛載目錄 |
| :--- | :--- | :--- | :--- |
| **`redis-master`** | **混合持久化（RDB + AOF）** | `--save 900 1 --save 300 10 --save 60 10000`<br>`--dbfilename dump.rdb --dir /data`<br>`--appendonly yes`<br>`--aof-use-rdb-preamble yes` | `./data/master:/data` |
| **`redis-replica-1`** | **僅 RDB** | `--save 900 1 --save 300 10 --save 60 10000`<br>`--dbfilename dump.rdb --dir /data` | `./data/replica-1:/data` |
| **`redis-replica-2`** | **僅 RDB** | `--save 900 1 --save 300 10 --save 60 10000`<br>`--dbfilename dump.rdb --dir /data` | `./data/replica-2:/data` |

---

## 各項參數實際意義

### 1. RDB 自動快照觸發條件（三節點皆啟用）
- `--save 900 1`：900 秒（15 分鐘）內至少有 1 個 Key 變更，觸發背景快照（`BGSAVE`）
- `--save 300 10`：300 秒（5 分鐘）內至少有 10 個 Key 變更，觸發 `BGSAVE`
- `--save 60 10000`：60 秒（1 分鐘）內至少有 10,000 個 Key 變更，觸發 `BGSAVE`
- 產出檔案：`/data/dump.rdb`

### 2. AOF 與混合持久化（目前僅 `redis-master` 啟用）
- `--appendonly yes`：開啟 AOF（預設刷盤策略為 `appendfsync everysec`，每秒同步一次至磁碟，最多遺失約 1 秒資料）。
- `--aof-use-rdb-preamble yes`：開啟 **RDB + AOF 混合持久化**。當觸發 AOF Rewrite 時，檔案前半段以 RDB 緊湊二進位格式保存全量快照，後半段以 AOF 格式記錄增量指令。
- **Redis 7.2 Multi-Part AOF**：會在 `/data/appendonlydir/` 下拆分管理 `*.base.rdb`（基準快照）、`*.incr.aof`（增量日誌）與 `*.manifest`（清單索引）。

---

## 容器重啟時的資料復原流程

```mermaid
flowchart TD
    Start["Redis 節點重啟"] --> CheckAOF{"是否啟用 AOF<br/>(appendonly yes)?"}
    CheckAOF -->|"是 (redis-master)"| LoadAOF["優先載入 AOF<br/>(/data/appendonlydir/)"]
    LoadAOF --> LogAOF["日誌顯示: DB loaded from append only file"]
    CheckAOF -->|"否 (redis-replica-1 / 2)"| CheckRDB{"/data/dump.rdb<br/>是否存在?"}
    CheckRDB -->|"是"| LoadRDB["載入 RDB 快照<br/>(/data/dump.rdb)"]
    LoadRDB --> LogRDB["日誌顯示: DB loaded from disk"]
    CheckRDB -->|"否"| Empty["以空資料庫啟動<br/>(若為 Replica 則向 Master 全量同步)"]
```

- **`redis-master` 重啟**：因為同時開啟了 RDB 與 AOF，Redis **永遠優先載入 AOF**（資料比 RDB 更新、遺失視窗最小），並於日誌印出 `DB loaded from append only file`。
- **`redis-replica-1` / `redis-replica-2` 重啟**：因未開啟 AOF，會先載入本地 `dump.rdb`（日誌印出 `DB loaded from disk`），接著連線至當前 Master 進行部分重同步（PSYNC）或全量同步。

---

## 故障轉移（Failover）後的注意事項與生產建議

1. **Sentinel 切換後的角色變化**：
   - 當 `redis-master` 故障停機，Sentinel 會將 `redis-replica-1` 或 `redis-replica-2` 升格為新 Master。
   - 由於目前 Replica 僅開啟 **RDB** 而未開啟 **AOF**，升格後的新 Master 在未手動調整設定前**不會寫入 AOF**，若此時新 Master 也異常斷電，可能遺失上一次 RDB 快照後的資料。
2. **生產環境建議**：
   - 若要求任意節點升格為 Master 後皆具備同等級的資料安全性，建議在 `redis-replica-1` 與 `redis-replica-2` 的 `command` 中同樣補上：
     ```text
     --appendonly yes
     --aof-use-rdb-preamble yes
     ```
   - 關於 RDB、AOF 與混合模式的完整原理與優缺點比較，請參考 [`rdb-vs-aof.md`](./rdb-vs-aof.md)。
