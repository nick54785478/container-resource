# Camunda BPM Platform (Run + MySQL 8.0)

基於 Docker Compose 建置的 **Camunda BPM Platform (Run)** 流程引擎環境，搭配 **MySQL 8.0**（`READ-COMMITTED` 隔離等級）作為持久化資料庫。

## 目錄結構

```text
architecture/workflow/camunda/
├── docker-compose.yml
├── run.cmd
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **Camunda BPM** | `camunda/camunda-bpm-platform:run-latest` | `local-camunda` | `8888` → `8080` | Web UI 與 REST API（[http://localhost:8888](http://localhost:8888)） |
| **MySQL 8.0** | `mysql:8.0` | `mysql` | `3310` → `3306` | DB: `camunda`，帳號 `root` / 密碼 `root` |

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
