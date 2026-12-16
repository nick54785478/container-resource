# MinIO

基於 Docker Compose 建置的 MinIO S3 相容物件儲存服務。

## 目錄結構

```text
minio/
├── docker-compose.yml
└── run.sh
```

## 服務與連接埠

| 服務 | Image | 連接埠 | 用途 |
| :--- | :--- | :--- | :--- |
| **MinIO** | `minio/minio` | `9000` | S3 API |
| **MinIO Console** | `minio/minio` | `9090` | Web 管理介面 |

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
