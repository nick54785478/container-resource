# ELK Stack (Elasticsearch + Logstash + Kibana)

基於 Docker Compose 建置的單節點 ELK（v8.12.2）日誌收集、處理與視覺化分析環境。

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **Elasticsearch** | `docker.elastic.co/elasticsearch/elasticsearch:8.12.2` | `elasticsearch` | `19200` → `9200` | 單節點模式（`xpack.security.enabled=false`、`ES_JAVA_OPTS=-Xms512m -Xmx512m`） |
| **Kibana** | `docker.elastic.co/kibana/kibana:8.12.2` | `kibana` | `5601` | Web 管理與查詢介面（[http://localhost:5601](http://localhost:5601)） |
| **Logstash** | `docker.elastic.co/logstash/logstash:8.12.2` | `logstash` | `5000` | TCP JSON Lines 日誌接收埠（`LS_JAVA_OPTS=-Xms256m -Xmx256m`） |

---

## 目錄結構準備

```text
elk/
├── docker-compose.yml
├── run.sh
├── images/
├── README.md
└── logstash/
    └── pipeline/
        └── logstash.conf
```

![目錄結構準備](./images/01-directory-structure.png)

---

## Logstash 設定檔（`logstash/pipeline/logstash.conf`）

Logstash Pipeline 由三個主要區塊組成：「從哪裡來（`input`）」、「怎麼處理（`filter`）」以及「送到哪裡去（`output`）」。

### 各區塊參數說明

| 區塊 | 插件 / 參數 | 說明 |
| :--- | :--- | :--- |
| **`input`**（資料輸入） | `tcp { port => 5000 }` | 開啟 TCP Port `5000` 監聽，供外部應用程式（如 Spring Boot Logback）或測試工具主動推送日誌 |
| | `codec => json_lines` | 以換行符（`\n`）作為分隔，將每一行純文字自動解析為一筆 JSON 結構化事件 |
| **`filter`**（資料處理） | *(目前留空)* | 預留給資料清洗、欄位擷取或轉換邏輯（例如 `grok` 正則解析、`date` 時間格式化、`mutate` 增刪欄位）；留空時原始 JSON 欄位會直接通過 |
| **`output`**（資料輸出） | `elasticsearch { hosts => ["http://elasticsearch:9200"] }` | 將處理後的事件寫入同一個 Docker 網路內的 Elasticsearch 節點 |
| | `index => "app-logs-%{+YYYY.MM.dd}"` | 依 UTC 日期自動滾動建立每日索引（例如 `app-logs-2026.12.16`），方便後續在 Kibana 以 `app-logs-*` 查詢與管理生命週期 |
| | `stdout { codec => rubydebug }` | 同步將每筆事件以可讀格式輸出至 Logstash 容器終端機（`docker logs logstash`），方便本地開發除錯 |

### 完整設定內容（[`logstash/pipeline/logstash.conf`](./logstash/pipeline/logstash.conf)）

```ruby
input {
  tcp {
    port => 5000
    codec => json_lines
  }
}

filter {
  # 這裡可以撰寫過濾或清洗邏輯 (例如解析日期、擷取特定欄位)
  # 目前先保持空白，讓原始 Log 直接通過
}

output {
  elasticsearch {
    hosts => ["http://elasticsearch:9200"]
    index => "app-logs-%{+YYYY.MM.dd}"
  }

  # 同時印出在終端機，方便本地開發 Debug
  stdout {
    codec => rubydebug
  }
}
```

---

## 啟動與測試流程

### 1. 啟動容器

在 `docker-compose.yml` 所在目錄執行：

```bash
docker compose up -d
# 或執行
./run.sh
```

停止服務：

```bash
docker compose down
```

### 2. 驗證 Logstash 是否運作（以 PuTTY 測試）

1. 打開 **PuTTY** 主程式，於 **Session** 設定畫面填寫：
   - **Host Name (or IP address)**：`127.0.0.1` 或 `localhost`
   - **Port**：`5000`
   - **Connection type**：務必選擇 **`Raw`**（預設通常為 SSH；選擇 `Raw` 才能確保僅送出純文字，不夾帶 SSH / Telnet 協定雜訊）
2. 點擊下方的 **Open** 開啟終端機視窗。
3. 貼上以下測試 JSON Log 資料並按 `Enter` 送出（在 PuTTY 畫面點滑鼠右鍵即為貼上）：

```json
{"message":"Hello ELK Stack!", "level":"INFO", "service":"my-backend-app"}
```

> **提示**：在 `Raw` 模式下，PuTTY 預設未開啟 Local Echo，畫面可能不會顯示輸入或貼上的字元，但資料實際上已經貼上，點右鍵後直接按 `Enter` 送出即可。

### 3. 於 Kibana 建立 Data View（首次使用必做）

首次使用 Kibana 8.x 時，需手動建立一次 Data View（資料視圖），之後新進來的資料就會自動套用：

1. **進入管理介面**：開啟 Kibana（[http://localhost:5601](http://localhost:5601)），點擊左側選單最下方的 **Management → Stack Management**。
2. **找到 Data Views**：在左側清單的 **Kibana** 分類下點擊 **Data Views**。
3. **建立視圖**：點擊右上角藍色的 **Create data view** 按鈕。
4. **填寫匹配規則**：
   - **Name / Index pattern**：輸入 `app-logs-*`（對應 `logstash.conf` 中的 `index => "app-logs-%{+YYYY.MM.dd}"`）。
   - 若測試資料已成功寫入 Elasticsearch，輸入完成時右側會提示 `Your index pattern matches 1 index`。
5. **指定時間欄位**：
   - **Timestamp field**：選擇 `@timestamp`（Logstash 會自動為每筆日誌加上此時間戳記欄位）。
6. **儲存**：點擊 **Save data view to Kibana**。

### 4. 在 Discover 檢視日誌

建立完成後，點擊 Kibana 最左側選單的 **Discover**（指南針圖示）：

- 確認畫面左上角下拉選單已選中剛建立的 `app-logs-*`
- 確認右上角時間範圍（例如 `Last 15 minutes`）涵蓋測試資料送出的時間

即可在畫面上看到剛才送入的 JSON Log：

![Kibana Discover 查詢結果](./images/02-kibana-discover-result.png)
