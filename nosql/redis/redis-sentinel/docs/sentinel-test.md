# Redis 哨兵（Sentinel）故障轉移測試指南

本文件記錄如何模擬 Master 節點崩潰，驗證 Redis Sentinel 自動故障轉移（Failover）、舊 Master 自動降級歸隊，以及重啟後的持久化載入。

---

## 1. 寫入測試資料

```bash
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli SET test:rdb "persist_ok"
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli GET test:rdb
```

- **驗證標準**：回傳 `"persist_ok"`。

---

## 2. 用 `docker stop` 模擬真正崩潰，觸發哨兵切換

```bash
docker stop redis-master
```

> **重要提醒**：**不要用 `docker restart redis-master`**。  
> `docker restart` 重啟太快（通常 1～2 秒就恢復），尚未超過 `sentinel.conf` 中的 `down-after-milliseconds`（例如 3 秒、5 秒或 30 秒），哨兵還沒來得及判定斷線並發起選舉，舊 Master 就已恢復，導致不會觸發切換（`role:master` 不會改變）。

接著查看哨兵日誌（按 `Ctrl+C` 退出）：

```bash
docker logs -f --tail 20 redis-sentinel-1
```

- **驗證標準**：等待數秒後，日誌依序出現 `+sdown`、`+odown` 與 `+switch-master`，代表新的 Master 已經選出。

![Sentinel 日誌顯示 +sdown、+odown 與 +switch-master](./images/sentinel-01-switch-master.png)

---

## 3. 重啟舊 Master，確認自動降級為 Replica

```bash
docker start redis-master
```

等待約 5 秒後，查詢原 `redis-master` 的複製角色：

```bash
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli INFO replication
```

- **驗證標準**：第一行變成 `role:slave`，且下方顯示 `master_link_status:up`，即代表哨兵故障轉移與舊主自動歸隊完全成功。

![舊 Master 自動降級為 role:slave](./images/sentinel-02-demote-slave.png)

---

## 4. 確認重啟後從硬碟載入持久化檔案並驗證資料

檢視 `redis-master` 啟動日誌：

```bash
docker logs --tail 20 redis-master
```

- **驗證標準**：日誌中出現 `DB loaded from disk`（從 RDB 載入）或 `DB loaded from append only file`（從 AOF 載入）。

![確認重啟後從持久化檔案載入資料](./images/sentinel-03-db-loaded.png)

同時驗證 Replica 端資料一致：

```bash
docker exec -e REDISCLI_AUTH=redis123 redis-replica-1 redis-cli GET test:rdb
```

- **驗證標準**：同樣回傳 `"persist_ok"`。
