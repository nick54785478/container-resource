# Microsoft SQL Server (MSSQL 2022)

基於 Docker Compose 建置的本地 SQL Server 2022 資料庫服務。

## 目錄結構

```text
mssql/mssql/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 連接埠 | 資料掛載 |
| :--- | :--- | :--- | :--- |
| **local-mssql** | `mcr.microsoft.com/mssql/server:2022-latest` | `1433` | `./data`, `./log`, `./secrets` |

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
