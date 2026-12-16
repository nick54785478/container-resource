# ELK Stack (Elasticsearch + Logstash + Kibana)

基於 Docker Compose 建置的單節點 ELK 日誌收集與分析環境（v8.12.2）。

## 目錄結構

```text
elk/
├── docker-compose.yml
├── run.sh
├── ELK Docker Compose 建立參考文件.docx
└── logstash/
    └── pipeline/
        └── logstash.conf
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 |
| :--- | :--- | :--- | :--- |
| **Elasticsearch** | `docker.elastic.co/elasticsearch/elasticsearch:8.12.2` | `elasticsearch` | `19200` → `9200` |
| **Kibana** | `docker.elastic.co/kibana/kibana:8.12.2` | `kibana` | `5601` |
| **Logstash** | `docker.elastic.co/logstash/logstash:8.12.2` | `logstash` | `5000` |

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

## 相關檔案

- [`docker-compose.yml`](./docker-compose.yml)：ELK 服務編排（單節點模式，關閉 xpack security）
- [`logstash/pipeline/logstash.conf`](./logstash/pipeline/logstash.conf)：Logstash Pipeline 處理規則
- 參考文件：`ELK Docker Compose 建立參考文件.docx`
