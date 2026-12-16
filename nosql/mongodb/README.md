# MongoDB + Mongo Express

基於 Docker Compose 建置的 MongoDB 7 資料庫與 Mongo Express Web 管理介面。

## 目錄結構

```text
mongodb/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 |
| :--- | :--- | :--- | :--- |
| **MongoDB** | `mongo:7` | `my-mongodb-container` | `27017` |
| **Mongo Express** | `mongo-express:1.0.2` | `my-mongo-express` | `8081` |

## 快速啟動

```bash
docker compose up -d
# 或執行
./run.sh
```

啟動後可開啟瀏覽器訪問 Mongo Express：[http://localhost:8081](http://localhost:8081)

停止服務：

```bash
docker compose down
```
