# Redis RDB 持久化測試指南

本文件記錄如何在 Redis Sentinel 環境中驗證 RDB 快照（`BGSAVE` / `dump.rdb`）與容器重啟後的資料留存。

---

## 1. 寫入測試資料並觸發背景快照

寫入測試鍵值並手動觸發背景 RDB 快照：

```bash
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli SET test:rdb "persist_ok"
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli BGSAVE
```

- **驗證標準**：分別回傳 `OK` 與 `Background saving started`。

![SET 與 BGSAVE 執行結果](./images/rdb-01-bgsave.png)

---

## 2. 確認 `dump.rdb` 檔案已寫入本機掛載目錄

在容器內查詢最後一次 RDB 快照時間：

```bash
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli LASTSAVE
```

- **驗證標準**：回傳一串 Unix 時間戳數字（例如 `(integer) 1766229120`）。

![LASTSAVE 回傳時間戳](./images/rdb-02-lastsave.png)

於本機檢查掛載目錄：

- **驗證標準**：`./data/master` 內出現 `dump.rdb`（檔案大小大於 0）。

![確認本機掛載目錄產生 dump.rdb](./images/rdb-03-dump-rdb-file.png)

---

## 3. 重啟 Master 容器，確認資料留存

```bash
docker restart redis-master
```

驗證資料是否完整保留：

```bash
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli GET test:rdb
```

- **驗證標準**：回傳 `"persist_ok"`。

> **補充**：若 `redis-master` 同時開啟了 `--appendonly yes`，重啟時會優先載入 AOF；若想確認純 RDB 落地，可順便檢查 `./data/replica-1` 目錄下是否也有 `dump.rdb`。

---

## 4. 驗證主從同步與 Failover 後資料一致性

```bash
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli INFO replication
docker exec -e REDISCLI_AUTH=redis123 redis-master redis-cli GET test:failover
```

- **驗證標準**：`INFO replication` 顯示 `role:slave`，且 `GET test:failover` 成功回傳 `"new_master_ok"`。

> **環境注意事項（Windows Docker Desktop）**：  
> 推薦在 Linux 環境執行。Windows Docker Desktop 若使用本機目錄掛載（`./data/master:/data`），由於 Redis 同步 RDB 時會先寫入暫存檔再執行 Linux `rename()` 覆蓋與讀取，透過 Windows 檔案系統掛載進容器時，容易因為檔案鎖定或權限相容性而失敗（建議改用 Docker Named Volume 或於 WSL2 Linux 檔案系統內運行）。
