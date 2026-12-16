# Flowable (BPMN Workflow Engine + PostgreSQL)

基於 Docker Compose 建置的 **Flowable UI** 流程引擎環境，搭配 **PostgreSQL 14** 作為持久化資料庫。

## 目錄結構

```text
architecture/workflow/flowable/
├── docker-compose.yml
├── run.sh
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **Flowable UI** | `flowable/flowable-ui` | `flowable-ui` | `8888` → `8080` | Web 流程設計與管理介面（[http://localhost:8888/flowable-ui](http://localhost:8888/flowable-ui)） |
| **PostgreSQL** | `postgres:14` | `flowable-postgres` | `5432` | DB / User / Password 皆為 `flowable` |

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
