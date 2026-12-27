# 雲原生全訊號可觀測性平台（OTel + LGTM Stack + RustFS）

本專案整合 **OpenTelemetry Collector** 與 **LGTM Stack**（Loki、Grafana、Tempo、Prometheus），並搭配 **RustFS** 作為 S3 相容物件儲存後端，提供完整的可觀測性（Metrics、Logs、Traces）三訊號收集、儲存、視覺化與雙向關聯跳轉功能。

---

## 目錄

- [服務與端點總覽](#服務與端點總覽)
- [目錄結構規劃](#目錄結構規劃)
- [快速啟動](#快速啟動)
- [各元件設定檔說明](#各元件設定檔說明)
- [驗收與測試指南](#驗收與測試指南)
  - [1. 基礎設施與資料來源連線檢查](#1-基礎設施與資料來源連線檢查)
  - [2. 發送全訊號測試數據（Metrics / Traces / Logs）](#2-發送全訊號測試數據metrics--traces--logs)
  - [3. Grafana 查詢與三訊號雙向跳轉驗證](#3-grafana-查詢與三訊號雙向跳轉驗證)
- [附錄：完整設定檔](#附錄完整設定檔)

---

## 服務與端點總覽

| 服務 | 容器名稱 | 連接埠 | 用途 / 備註 |
| :--- | :--- | :--- | :--- |
| **Grafana** | `lgtm-grafana` | `3000` | 統一視覺化與三訊號跳轉（[http://localhost:3000](http://localhost:3000)，帳號 `admin` / 密碼 `adminpassword`） |
| **OTel Collector** | `lgtm-otel-collector` | `4317` (gRPC), `4318` (HTTP), `8888` (Metrics) | 統一接收 OTLP 並分發至 Prometheus、Loki、Tempo |
| **Prometheus** | `lgtm-prometheus` | `9090` | Metrics 儲存與告警（啟用 Remote Write 與 Exemplar） |
| **Grafana Loki** | `lgtm-loki` | `3100` | Logs 儲存（原生 OTLP HTTP 接收、TSDB v13 索引） |
| **Grafana Tempo** | `lgtm-tempo` | `3200` | Traces 儲存與 Metrics Generator |
| **RustFS** | `lgtm-rustfs` | `9000` (S3 API), `9001` (Web Console) | S3 相容物件儲存（[http://localhost:9001](http://localhost:9001)，帳號 `admin` / 密碼 `adminpassword`） |
| **RustFS Init** | `lgtm-rustfs-init` | — | 初始化容器，自動建立 `loki-data` 與 `tempo-data` Bucket 後正常結束 |

---

## 目錄結構規劃

```text
otel-lgtm-stack/
├── docker-compose.yml
├── otel-collector-config.yaml
├── prometheus.yaml
├── loki-config.yaml
├── tempo-config.yaml
├── grafana-datasources.yaml
├── images/
└── README.md
```

![目錄結構規劃](./images/01-directory-structure.png)

---

## 快速啟動

在 `otel-lgtm-stack` 目錄下執行：

```bash
docker compose up -d
```

停止並清除容器：

```bash
docker compose down
```

---

## 各元件設定檔說明

### 1. [`docker-compose.yml`](./docker-compose.yml)

透過 `rustfs-init` 自動建立 `loki-data` 與 `tempo-data` 兩個 S3 Bucket，並啟用 Prometheus 的 Remote Write 接收器（`--web.enable-remote-write-receiver`）與 Exemplar 儲存功能（`--enable-feature=exemplar-storage`）。詳細配置請參考 [附錄 1](#附錄-1docker-composeyml)。

### 2. [`otel-collector-config.yaml`](./otel-collector-config.yaml)

利用原生 OTLP Exporter 直接將 Logs 推入 Loki、Traces 推入 Tempo，並透過 `prometheusremotewrite` 將 Metrics 推入 Prometheus（完整保留 Exemplars）。詳細配置請參考 [附錄 2](#附錄-2otel-collector-configyaml)。

### 3. [`prometheus.yaml`](./prometheus.yaml)

建立 Prometheus 伺服器的核心主設定檔，負責定義 Prometheus 要「去哪裡抓指標（Scrape Targets）」、「多久抓一次（Scrape Interval）」，以及「什麼時候觸發告警（Alerting Rules）」。詳細配置請參考 [附錄 3](#附錄-3prometheusyaml)。

### 4. [`loki-config.yaml`](./loki-config.yaml)

啟用 Loki 3.x 的 TSDB 索引與原生 OTLP 接收設定，並將區塊儲存指向 RustFS（S3 相容物件儲存）的 `loki-data`。詳細配置請參考 [附錄 4](#附錄-4loki-configyaml)。

### 5. [`tempo-config.yaml`](./tempo-config.yaml)

接收 OTel Collector 傳來的 OTLP gRPC Traces，並將區塊存入 RustFS 的 `tempo-data`，同時啟用 `metrics_generator`（`service-graphs`、`span-metrics`）回寫至 Prometheus。詳細配置請參考 [附錄 5](#附錄-5tempo-configyaml)。

### 6. [`grafana-datasources.yaml`](./grafana-datasources.yaml)

**關鍵配置檔**：透過固定 `uid` 預先建立三個資料來源的雙向聯動關係：

- **Metrics Exemplars → Tempo**（透過 `trace_id` 跳轉）
- **Tempo Span → Loki Logs**（透過 `tracesToLogsV2` 篩選相同 Trace ID）
- **Loki `trace_id` → Tempo**（透過 `derivedFields` 產生 Tempo 跳轉連結）

詳細配置請參考 [附錄 6](#附錄-6grafana-datasourcesyaml)。

---

## 驗收與測試指南

### 1. 基礎設施與資料來源連線檢查

在發送測試資料前，先確認底層儲存桶與 Grafana Data Sources 皆已就緒。

#### 1.1 檢查容器運行狀態

在 `otel-lgtm-stack` 目錄執行：

```bash
docker compose ps
```

- **成功標準**：`lgtm-rustfs-init` 狀態為 `Exited (0)`，其餘 6 個服務（`otel-collector`、`prometheus`、`loki`、`tempo`、`grafana`、`rustfs`）皆為 `Up`。

![檢查容器運行狀態](./images/02-docker-compose-ps.png)

#### 1.2 檢查 RustFS 儲存桶

開啟瀏覽器前往 [http://localhost:9001](http://localhost:9001)，透過以下資訊登入：

- 帳號：`admin`
- 密碼：`adminpassword`

- **成功標準**：左側清單存在 `loki-data` 與 `tempo-data` 兩個 Bucket。

![檢查 RustFS 儲存桶](./images/03-rustfs-buckets.png)

#### 1.3 檢查 Grafana Data Sources 連線

開啟瀏覽器前往 [http://localhost:3000](http://localhost:3000)，透過以下資訊登入：

- 帳號：`admin`
- 密碼：`adminpassword`

進入 **Connections → Data sources**。

![Grafana Data Sources 清單](./images/04-grafana-datasources-list.png)

- **成功標準**：`Prometheus`、`Tempo`、`Loki` 三個資料來源點進去按最下方的 **Save & test**，皆顯示綠色 `Successfully queried...` 提示。

![Grafana Data Source 測試成功](./images/05-grafana-datasource-test.png)

---

### 2. 發送全訊號測試數據（Metrics / Traces / Logs）

開啟 **Windows PowerShell**（建議使用 PowerShell 以自動對齊當前奈秒時間戳記，避免資料落在 Grafana 時間窗之外），依序執行以下三段指令：

#### 2.1 發送模擬 Metrics（測試 OTel Collector → Prometheus）

```powershell
docker run --rm --network otel-lgtm-stack_lgtm-net ghcr.io/open-telemetry/opentelemetry-collector-contrib/telemetrygen:latest metrics --otlp-endpoint=otel-collector:4317 --otlp-insecure --service=verify-service --metrics=10
```

- **成功標準**：終端機輸出 `metrics generated`，無 `rpc error` 或連線超時報錯。

![發送模擬 Metrics](./images/06-telemetrygen-metrics.png)

#### 2.2 發送帶有固定 Trace ID 的異常 Trace（測試 OTel Collector → Tempo）

> **注意**：請透過 PowerShell 執行。

```powershell
$NOW_NS = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() * 1000000
$END_NS = $NOW_NS + 1500000000
$traceBody = @"
{
  "resourceSpans": [{
    "resource": {
      "attributes": [
        { "key": "service.name", "value": { "stringValue": "verify-service" } },
        { "key": "deployment.environment", "value": { "stringValue": "local" } }
      ]
    },
    "scopeSpans": [{
      "spans": [{
        "traceId": "aaabbbcccdddeeefff00011122233344",
        "spanId": "aaabbbcccdddeee1",
        "name": "POST /api/v1/orders/verify",
        "kind": 2,
        "startTimeUnixNano": "$NOW_NS",
        "endTimeUnixNano": "$END_NS",
        "status": { "code": 2, "message": "Verify test timeout" }
      }]
    }]
  }]
}
"@
Invoke-RestMethod -Uri "http://localhost:4318/v1/traces" -Method Post -ContentType "application/json" -Body $traceBody
```

- **成功標準**：PowerShell 回傳空物件（無任何紅色錯誤訊息，代表 HTTP 200 OK）。

![發送異常 Trace](./images/07-send-trace-powershell.png)

#### 2.3 發送對應同一個 Trace ID 的 Error Log（測試 OTel Collector → Loki）

> **注意**：請在同一個 PowerShell 視窗執行（沿用上一步的 `$NOW_NS`）。

```powershell
$LOG_NS = $NOW_NS + 500000000
$logBody = @"
{
  "resourceLogs": [{
    "resource": {
      "attributes": [
        { "key": "service.name", "value": { "stringValue": "verify-service" } },
        { "key": "deployment.environment", "value": { "stringValue": "local" } }
      ]
    },
    "scopeLogs": [{
      "logRecords": [{
        "timeUnixNano": "$LOG_NS",
        "severityNumber": 17,
        "severityText": "ERROR",
        "body": { "stringValue": "VerifyException: Simulated downstream failure for OTel LGTM check" },
        "traceId": "aaabbbcccdddeeefff00011122233344",
        "spanId": "aaabbbcccdddeee1"
      }]
    }]
  }]
}
"@
Invoke-RestMethod -Uri "http://localhost:4318/v1/logs" -Method Post -ContentType "application/json" -Body $logBody
```

- **成功標準**：PowerShell 回傳空物件（HTTP 200 OK）。

![發送 Error Log](./images/08-send-log-powershell.png)

---

### 3. Grafana 查詢與三訊號雙向跳轉驗證

進入 Grafana（[http://localhost:3000](http://localhost:3000)）左側選單的 **Explore**（指南針圖示），確認右上角時間範圍為 **Last 15 minutes**：

![進入 Grafana Explore](./images/09-grafana-explore-menu.png)

依序驗證以下三個項目：
1. Metrics 寫入驗證
2. Tempo → Loki 跳轉
3. Loki → Tempo 跳轉

#### 3.1 Metrics 寫入驗證

進入 **Explore** → 頂部選 **Prometheus** → 點擊 **Metrics browser >** → 搜尋並選取 `gen` → 按 `Shift + Enter`。

![Prometheus 查詢 gen 指標](./images/10-prometheus-metrics-query.png)

- **成功驗收標準**：圖表區域出現數值點位或折線（非 `No data`）。

![Prometheus 查詢結果](./images/11-prometheus-metrics-result.png)

#### 3.2 Tempo → Loki 跳轉

頂部切換為 **Tempo** → Query type 選 **TraceQL** → 輸入 `aaabbbcccdddeeefff00011122233344` → 按 `Shift + Enter` → 點擊 Span 旁的 **Logs for this span**。

![Tempo 查詢 Trace ID](./images/12-tempo-trace-query.png)

- **成功驗收標準**：右側自動分割視窗開啟 Loki，並精準過濾出 `VerifyException: Simulated downstream failure...` 錯誤日誌。

![Tempo 跳轉 Loki 分割視窗](./images/13-tempo-to-loki-split.png)

![Loki 過濾出的錯誤日誌](./images/14-tempo-to-loki-log-detail.png)

#### 3.3 Loki → Tempo 跳轉

頂部切換為 **Loki** → 切至 **Code** 模式 → 輸入 `{service_name="verify-service"}` → 按 `Shift + Enter` → 點開該筆日誌詳情。

![Loki 查詢 verify-service 日誌](./images/15-loki-log-query.png)

- **成功驗收標準**：在欄位列表中看到 `trace_id`（或 `traceId`）旁出現藍色 **Tempo** 按鈕，點擊後能跳回該筆 Trace 火焰圖。

![Loki 跳轉 Tempo 按鈕](./images/16-loki-to-tempo-button.png)

---

## 附錄：完整設定檔

### 附錄 1：`docker-compose.yml`

<details>
<summary>展開查看 docker-compose.yml 完整內容</summary>

```yaml
services:
  # 1. RustFS (Apache 2.0 開源 S3 相容物件儲存)
  rustfs:
    image: rustfs/rustfs:latest
    container_name: lgtm-rustfs
    user: "0:0" # 本地開發環境直接以 root 運行避免 Named Volume 權限問題；生產環境建議改用 10001:10001
    environment:
      RUSTFS_ROOT_USER: admin
      RUSTFS_ROOT_PASSWORD: adminpassword
      RUSTFS_ADDRESS: ":9000"
      RUSTFS_CONSOLE_ADDRESS: ":9001"
      RUSTFS_CONSOLE_ENABLE: "true"
    ports:
      - "9000:9000" # S3 API
      - "9001:9001" # RustFS Web Console
    volumes:
      - rustfs-data:/data
      - rustfs-logs:/logs
    healthcheck:
      test: ["CMD-SHELL", "curl -f http://localhost:9000/health || exit 1"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - lgtm-net

  # 使用相容 S3 的 mc 工具自動建立 Loki 與 Tempo 所需的 Buckets
  rustfs-init:
    image: minio/mc:latest
    container_name: lgtm-rustfs-init
    depends_on:
      rustfs:
        condition: service_healthy
    entrypoint: >
      /bin/sh -c "
      mc alias set local http://rustfs:9000 admin adminpassword;
      mc mb --ignore-existing local/loki-data;
      mc mb --ignore-existing local/tempo-data;
      exit 0;
      "
    networks:
      - lgtm-net

  # 2. OpenTelemetry Collector (統一接收 OTLP 並分發至 LGTM)
  otel-collector:
    image: otel/opentelemetry-collector-contrib:0.114.0
    container_name: lgtm-otel-collector
    command: ["--config=/etc/otel-collector-config.yaml"]
    volumes:
      - ./otel-collector-config.yaml:/etc/otel-collector-config.yaml:ro
    ports:
      - "4317:4317" # OTLP gRPC Receiver
      - "4318:4318" # OTLP HTTP Receiver
      - "8888:8888" # Collector 自身指標
    depends_on:
      - prometheus
      - loki
      - tempo
    networks:
      - lgtm-net

  # 3. Prometheus (Metrics 儲存與告警)
  prometheus:
    image: prom/prometheus:v3.0.1
    container_name: lgtm-prometheus
    command:
      - --config.file=/etc/prometheus/prometheus.yaml
      - --storage.tsdb.path=/prometheus
      - --web.enable-remote-write-receiver
      - --enable-feature=exemplar-storage
    volumes:
      - ./prometheus.yaml:/etc/prometheus/prometheus.yaml:ro
      - prometheus-data:/prometheus
    ports:
      - "9090:9090"
    networks:
      - lgtm-net

  # 4. Grafana Loki (Logs 儲存)
  loki:
    image: grafana/loki:3.3.0
    container_name: lgtm-loki
    command: -config.file=/etc/loki/local-config.yaml
    volumes:
      - ./loki-config.yaml:/etc/loki/local-config.yaml:ro
      - loki-data:/loki
    ports:
      - "3100:3100"
    depends_on:
      rustfs-init:
        condition: service_completed_successfully
    networks:
      - lgtm-net

  # 5. Grafana Tempo (Traces 儲存)
  tempo:
    image: grafana/tempo:2.6.1
    container_name: lgtm-tempo
    command: ["-config.file=/etc/tempo.yaml"]
    volumes:
      - ./tempo-config.yaml:/etc/tempo.yaml:ro
      - tempo-data:/var/tempo
    ports:
      - "3200:3200" # Tempo HTTP Query API
    depends_on:
      rustfs-init:
        condition: service_completed_successfully
    networks:
      - lgtm-net

  # 6. Grafana (統一視覺化與三訊號關聯跳轉)
  grafana:
    image: grafana/grafana:11.4.0
    container_name: lgtm-grafana
    environment:
      GF_SECURITY_ADMIN_USER: admin
      GF_SECURITY_ADMIN_PASSWORD: adminpassword
      GF_FEATURE_TOGGLES_ENABLE: traceqlEditor tempoSearch tempoBackendSearch
    volumes:
      - ./grafana-datasources.yaml:/etc/grafana/provisioning/datasources/datasources.yaml:ro
      - grafana-data:/var/lib/grafana
    ports:
      - "3000:3000"
    depends_on:
      - prometheus
      - loki
      - tempo
    networks:
      - lgtm-net

volumes:
  rustfs-data:
  rustfs-logs:
  prometheus-data:
  loki-data:
  tempo-data:
  grafana-data:

networks:
  lgtm-net:
    driver: bridge
```

</details>

### 附錄 2：`otel-collector-config.yaml`

<details>
<summary>展開查看 otel-collector-config.yaml 完整內容</summary>

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  batch:
    send_batch_size: 1024
    timeout: 2s
  memory_limiter:
    check_interval: 1s
    limit_mib: 512

exporters:
  # 推送 Traces 至 Tempo (OTLP gRPC)
  otlp/tempo:
    endpoint: tempo:4317
    tls:
      insecure: true

  # 推送 Logs 至 Loki 原生 OTLP HTTP 端點
  otlphttp/loki:
    endpoint: http://loki:3100/otlp
    tls:
      insecure: true

  # 推送 Metrics 至 Prometheus Remote Write 端點
  prometheusremotewrite:
    endpoint: http://prometheus:9090/api/v1/write
    tls:
      insecure: true
    resource_to_telemetry_conversion:
      enabled: true

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [otlp/tempo]
    metrics:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [prometheusremotewrite]
    logs:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [otlphttp/loki]
```

</details>

### 附錄 3：`prometheus.yaml`

<details>
<summary>展開查看 prometheus.yaml 完整內容</summary>

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'otel-collector'
    static_configs:
      - targets: ['otel-collector:8888']
```

</details>

### 附錄 4：`loki-config.yaml`

<details>
<summary>展開查看 loki-config.yaml 完整內容</summary>

```yaml
auth_enabled: false

server:
  http_listen_port: 3100

common:
  path_prefix: /loki
  replication_factor: 1
  ring:
    kvstore:
      store: inmemory

schema_config:
  configs:
    - from: 2024-01-01
      store: tsdb
      object_store: s3
      schema: v13
      index:
        prefix: index_
        period: 24h

storage_config:
  aws:
    endpoint: rustfs:9000
    bucketnames: loki-data
    access_key_id: admin
    secret_access_key: adminpassword
    s3forcepathstyle: true
    insecure: true

limits_config:
  allow_structured_metadata: true
  otlp_config:
    resource_attributes:
      attributes_config:
        - action: index_label
          attributes:
            - service.name
            - deployment.environment
```

</details>

### 附錄 5：`tempo-config.yaml`

<details>
<summary>展開查看 tempo-config.yaml 完整內容</summary>

```yaml
server:
  http_listen_port: 3200

distributor:
  receivers:
    otlp:
      protocols:
        grpc:
          endpoint: 0.0.0.0:4317

storage:
  trace:
    backend: s3
    s3:
      bucket: tempo-data
      endpoint: rustfs:9000
      access_key: admin
      secret_key: adminpassword
      insecure: true
    wal:
      path: /var/tempo/wal
    local:
      path: /var/tempo/blocks

metrics_generator:
  registry:
    external_labels:
      source: tempo
  storage:
    path: /var/tempo/generator/wal
    remote_write:
      - url: http://prometheus:9090/api/v1/write
        send_exemplars: true

overrides:
  defaults:
    metrics_generator:
      processors: [service-graphs, span-metrics]
```

</details>

### 附錄 6：`grafana-datasources.yaml`

<details>
<summary>展開查看 grafana-datasources.yaml 完整內容</summary>

```yaml
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    uid: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    jsonData:
      httpMethod: POST
      exemplarTraceIdDestinations:
        - name: trace_id
          datasourceUid: tempo

  - name: Tempo
    type: tempo
    uid: tempo
    access: proxy
    url: http://tempo:3200
    jsonData:
      tracesToLogsV2:
        datasourceUid: loki
        spanStartTimeShift: '-1h'
        spanEndTimeShift: '1h'
        filterByTraceID: true
        filterBySpanID: false
      serviceMap:
        datasourceUid: prometheus
      nodeGraph:
        enabled: true

  - name: Loki
    type: loki
    uid: loki
    access: proxy
    url: http://loki:3100
    jsonData:
      derivedFields:
        - datasourceUid: tempo
          matcherType: label
          matcherRegex: "trace_id"
          name: TraceID
          url: "$${__value.raw}"
```

</details>
