# RustFS

基於 Docker Compose 建置的 RustFS（Apache 2.0 開源 S3 相容物件儲存）服務。

## 目錄結構

```text
rustfs/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **RustFS S3 API** | `rustfs/rustfs:latest` | `rustfs` | `9000` | S3 相容 API |
| **RustFS Console** | `rustfs/rustfs:latest` | `rustfs` | `9001` | Web 管理介面（[http://localhost:9001](http://localhost:9001)） |

> 預設帳號：`rustfsadmin` / 預設密碼：`rustfssecret123`（定義於 `docker-compose.yml`）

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
