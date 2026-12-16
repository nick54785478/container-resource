# MySQL 8.0 主從集群 (Master-Slave)

基於 Docker Compose 建置的 MySQL 8.0 一主一從（Master / Slave）架構環境。

## 目錄結構

```text
mysql/mysql-cluster/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 設定與初始化掛載 |
| :--- | :--- | :--- | :--- | :--- |
| **mysql-master** | `mysql:8.0` | `mysql-master` | `3308` → `3306` | `./master/conf`, `./master/init` |
| **mysql-slave** | `mysql:8.0` | `mysql-slave` | `3309` → `3306` | `./slave/conf`, `./slave/init` |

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
