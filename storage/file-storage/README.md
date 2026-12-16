# File Storage Mock Stack (SFTP / FTP / FTPS + FileBrowser + MSSQL)

基於 Docker Compose 建置的檔案傳輸與儲存模擬環境，整合 **SFTP**、**FTP**、**FTPS (TLS Explicit)** 三種協定伺服器、**FileBrowser** 免登入統一檔案視覺化管理介面，以及 **SQL Server 2022** 資料庫。

## 目錄結構

```text
storage/file-storage/
├── docker-compose.yml
├── run.sh
├── docker-data/
│   ├── sftp/
│   ├── ftp/
│   └── ftps/
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 帳密 / 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **SFTP Server** | `atmoz/sftp:latest` | `mock-sftp-server` | `2222` → `22` | 帳號 `tester` / 密碼 `password`（掛載 `./docker-data/sftp` 至 `/home/tester/upload`） |
| **FTP Server** | `stilliard/pure-ftpd:latest` | `mock-ftp-server` | `2121` → `21`, `21100-21110` | 帳號 `tester` / 密碼 `password`（被動埠 `21100-21110`，無 TLS） |
| **FTPS Server** | `stilliard/pure-ftpd:latest` | `mock-ftps-server` | `2122` → `21`, `21120-21130` | 帳號 `tester` / 密碼 `password`（TLS Explicit，自動生成自簽憑證，被動埠 `21120-21130`） |
| **FileBrowser UI** | `filebrowser/filebrowser:latest` | `mock-file-manager-ui` | `8088` → `80` | [http://localhost:8088](http://localhost:8088)（`--noauth` 免登入，統一檢視 `./docker-data`） |
| **MSSQL 2022** | `mcr.microsoft.com/mssql/server:2022-latest` | `mock-mssql-server` | `1433` | 帳號 `sa` / 密碼 `Root@123456` |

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
