# Kafka (KRaft 單節點) + Kafka UI

基於 Docker Compose 建置的單節點 Kafka（KRaft 模式，無需 ZooKeeper）與 Kafka UI 管理介面。

## 目錄結構

```text
kafka/kafka/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 |
| :--- | :--- | :--- | :--- |
| **Kafka (KRaft)** | `confluentinc/cp-kafka:7.5.1` | `kafka-kraft` | `9092`, `29093` |
| **Kafka UI** | `provectuslabs/kafka-ui:latest` | `kafka-ui` | `8028` → `8080` |

## 快速啟動

```bash
docker compose up -d
# 或執行
./run.sh
```

啟動後可開啟瀏覽器訪問 Kafka UI：[http://localhost:8028](http://localhost:8028)

停止服務：

```bash
docker compose down
```
