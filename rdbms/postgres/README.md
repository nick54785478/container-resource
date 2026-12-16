# PostgreSQL 16 (單節點)

基於 Docker Compose 建置的本地 **PostgreSQL 16** 單節點資料庫服務（Alpine 輕量映像檔，含健康檢查與 Named Volume 資料持久化）。

## 目錄結構

```text
rdbms/postgres/
├── docker-compose.yml
├── run.sh
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 預設連線資訊 |
| :--- | :--- | :--- | :--- | :--- |
| **postgres** | `postgres:16-alpine` | `local-postgres` | `5432` | DB: `app_db`、帳號 `postgres` / 密碼 `postgres`（時區 `Asia/Taipei`） |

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

## 常用連線驗證

```bash
# 透過 psql 進入資料庫
docker exec -it local-postgres psql -U postgres -d app_db
```
