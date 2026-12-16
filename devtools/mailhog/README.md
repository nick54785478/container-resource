# MailHog

基於 Docker Compose 建置的本地 **MailHog** 測試用郵件伺服器，可攔截開發環境應用程式寄出的 SMTP 信件並透過 Web UI 檢視。

## 目錄結構

```text
devtools/mailhog/
├── docker-compose.yml
├── run.cmd
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **MailHog SMTP** | `mailhog/mailhog` | `mailhog` | `1025` | SMTP 伺服器（供應用程式發信） |
| **MailHog Web UI** | `mailhog/mailhog` | `mailhog` | `8025` | 信件檢視介面（[http://localhost:8025](http://localhost:8025)） |

## 快速啟動

```bash
docker compose up -d
# 或於 Windows 執行
run.cmd
```

停止服務：

```bash
docker compose down
```
