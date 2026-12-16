# MySQL 8.0 (單節點)

基於 Docker Compose 建置的本地 MySQL 8.0 單節點資料庫服務。

## 目錄結構

```text
mysql/mysql/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 資料掛載 |
| :--- | :--- | :--- | :--- | :--- |
| **db** | `mysql:8.0` | `local-mysql` | `3306` | `./data`, `./conf` |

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
