# Hadoop Big Data Ecosystem (HDFS + YARN + Hive + Spark + HBase)

基於 Docker Compose 建置的本地大數據生態系環境，整合 **Hadoop 3.2.1（HDFS / YARN）**、**Apache Hive 2.3.2（PostgreSQL Metastore）**、**Apache Spark 3.0.0**、**Apache HBase** 與 **ZooKeeper 3.8**。

## 目錄結構

```text
architecture/bigdata/hadoop/
├── docker-compose.yml
├── hadoop.env
├── run.sh
└── README.md
```

## 服務與連接埠總覽

| 元件分類 | 服務 / 容器名稱 | Image | 連接埠 | 用途 / Web UI |
| :--- | :--- | :--- | :--- | :--- |
| **協調服務** | `zookeeper` | `zookeeper:3.8` | `2181` | HBase 叢集協調與鎖定服務 |
| **HDFS** | `namenode` | `bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8` | `9870`, `8020` | NameNode Web UI（[http://localhost:9870](http://localhost:9870)）、HDFS IPC |
| **HDFS** | `datanode` | `bde2020/hadoop-datanode:2.0.0-hadoop3.2.1-java8` | `9864`, `9866` | DataNode Web UI（[http://localhost:9864](http://localhost:9864)）、資料傳輸埠 |
| **YARN** | `resourcemanager` | `bde2020/hadoop-resourcemanager:2.0.0-hadoop3.2.1-java8` | `8088` | YARN ResourceManager Web UI（[http://localhost:8088](http://localhost:8088)） |
| **YARN** | `nodemanager` | `bde2020/hadoop-nodemanager:2.0.0-hadoop3.2.1-java8` | `8042` | NodeManager Web UI（[http://localhost:8042](http://localhost:8042)） |
| **YARN** | `historyserver` | `bde2020/hadoop-historyserver:2.0.0-hadoop3.2.1-java8` | `8188` | Timeline / History Server Web UI（[http://localhost:8188](http://localhost:8188)） |
| **Hive** | `hive-metastore-db` | `postgres:13` | — | Hive Metastore 資料庫（DB: `metastore`，帳密 `hive` / `hive`） |
| **Hive** | `hive-server` | `bde2020/hive:2.3.2-postgresql-metastore` | `10000`, `10002` | HiveServer2 Thrift (`10000`)、Hive Web UI（[http://localhost:10002](http://localhost:10002)） |
| **Spark** | `spark-master` | `bde2020/spark-master:3.0.0-hadoop3.2` | `8080`, `7077` | Spark Master Web UI（[http://localhost:8080](http://localhost:8080)）、Master Port (`7077`) |
| **Spark** | `spark-worker` | `bde2020/spark-worker:3.0.0-hadoop3.2` | `8081` | Spark Worker Web UI（[http://localhost:8081](http://localhost:8081)）（預設 `2 Cores` / `2G RAM`） |
| **HBase** | `hbase-master` | `dajobe/hbase:latest` | `16010`, `16000` | HBase Master Web UI（[http://localhost:16010](http://localhost:16010)）、Master RPC |
| **HBase** | `hbase-regionserver` | `dajobe/hbase:latest` | `16030`, `16020` | HBase RegionServer Web UI（[http://localhost:16030](http://localhost:16030)）、RegionServer RPC |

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
# 查看 HDFS 狀態與目錄
docker exec -it namenode hdfs dfs -ls /

# 進入 Hive Beeline CLI
docker exec -it hive-server beeline -u jdbc:hive2://localhost:10000

# 進入 HBase Shell
docker exec -it hbase-master hbase shell
```
