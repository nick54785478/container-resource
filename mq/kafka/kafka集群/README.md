# Kafka 集群 (ZooKeeper + 3 Brokers + Kafka Manager)

基於 Docker Compose 建置的 3 節點 Kafka 集群環境，搭配 ZooKeeper 與 Kafka Manager 管理介面。

## 目錄結構

```text
kafka/kafka集群/
├── docker-compose.yml
├── run.sh
└── server.properties
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 |
| :--- | :--- | :--- | :--- |
| **ZooKeeper** | `confluentinc/cp-zookeeper:7.0.1` | `zookeeper` | `2181` |
| **Kafka Broker 1** | `confluentinc/cp-kafka:7.0.1` | `kafka1` | `9092` |
| **Kafka Broker 2** | `confluentinc/cp-kafka:7.0.1` | `kafka2` | `9093` |
| **Kafka Broker 3** | `confluentinc/cp-kafka:7.0.1` | `kafka3` | `9094` |
| **Kafka Manager** | `hlebalbau/kafka-manager:latest` | `kafka-manager` | `9000` |

## 快速啟動

```bash
docker compose up -d
# 或執行
./run.sh
```

啟動後可開啟瀏覽器訪問 Kafka Manager：[http://localhost:9000](http://localhost:9000)

停止服務：

```bash
docker compose down
```
