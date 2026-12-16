# Redis

基於 Docker Compose 建置的本地 Redis 快取與記憶體資料庫服務。

## 目錄結構

```text
nosql/redis/redis/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 資料掛載 |
| :--- | :--- | :--- | :--- | :--- |
| **redis** | `redis:latest` | `local-redis` | `6379` | `./data:/data` |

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
