# Infra DevOps Stack (GitLab CE + Runner + SonarQube + Nexus 3)

基於 Docker Compose 建置的完整本地端 **企業級 Java DevOps 基礎設施**（Compose 專案名 `infra-devops`），整合 **GitLab CE**、**GitLab Runner**、**SonarQube（PostgreSQL）** 與 **Sonatype Nexus 3 私有製品庫**，透過統一橋接網路 `infra_devops_net` 實現從 **Push → 單元測試 → SonarQube 品質掃描 → Maven 私有庫自動發布（Snapshot / Release 分流）** 的完整 CI/CD 閉環。

---

## 建置文件索引（建議依序操作）

| 順序 | 文件 | 涵蓋內容 |
| :-: | :--- | :--- |
| **01** | [GitLab 初始化與 Root 密碼管理](./docs/01-gitlab-setup.md) | 取得初始 `root` 密碼、登入修改密碼、24 小時過期後透過 Rails Console 重設 |
| **02** | [Nexus 3 私有製品庫建置與權限設定](./docs/02-nexus-setup.md) | 初始化精靈、4 個預設 Maven 倉庫說明、建立最小權限 `ci-deployer` 帳號、內外網端點對照 |
| **03** | [GitLab Runner 註冊與網路綁定](./docs/03-gitlab-runner-setup.md) | 建立 Instance Runner、非互動式註冊、綁定 `infra_devops_net` 與 `/root/.m2` Maven 快取 |
| **04** | [SonarQube 與 GitLab CI/CD Variables 配置](./docs/04-sonarqube-and-variables.md) | SonarQube 初次登入與 Global Analysis Token 建立、於 GitLab 設定 `SONAR_TOKEN` / `NEXUS_USER` / `NEXUS_PASSWORD` |
| **05** | [Java 21 底層包專案 CI/CD 配置指南](./docs/05-project-ci-config.md) | `pom.xml`、`ci-settings.xml` 與三階段 `.gitlab-ci.yml`（測試 → 品質掃描 → Snapshot/Release 分流發布） |

---

## 目錄結構

```text
architecture/devops/gitlab-ci-nexus/
├── docker-compose.yml
├── run.sh
├── .gitignore
├── config.toml.example
├── docs/
│   ├── 01-gitlab-setup.md
│   ├── 02-nexus-setup.md
│   ├── 03-gitlab-runner-setup.md
│   ├── 04-sonarqube-and-variables.md
│   ├── 05-project-ci-config.md
│   └── images/
└── README.md
```

---

## 服務與連接埠總覽

所有服務皆加入固定名稱的共用橋接網路 `infra_devops_net`：

| 服務 | Image | 容器名稱 | 連接埠 | Web UI / 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **GitLab CE** | `gitlab/gitlab-ce:latest` | `infra-gitlab` | `8888` (HTTP), `2224` → `22` (SSH) | [http://localhost:8888](http://localhost:8888)（關閉內建 Prometheus 節省記憶體） |
| **GitLab Runner** | `gitlab/gitlab-runner:latest` | `infra-gitlab-runner` | — | 掛載 `/var/run/docker.sock`，執行 Maven 21 CI 容器 |
| **SonarQube** | `sonarqube:lts-community` | `infra-sonarqube` | `9000` | [http://localhost:9000](http://localhost:9000)（預設帳密 `admin` / `admin`） |
| **SonarQube DB** | `postgres:15-alpine` | `infra-sonarqube-db` | — | 內部資料庫（DB: `sonar`，帳密 `sonar` / `sonarpassword`） |
| **Nexus 3** | `sonatype/nexus3:latest` | `infra-nexus` | `8081` | [http://localhost:8081](http://localhost:8081)（Maven 私有製品庫，JVM Heap `1G ~ 2G`） |

---

## 快速啟動

```bash
# 啟動所有基礎設施服務
docker compose up -d
# 或執行
./run.sh

# 查看容器狀態與健康檢查
docker compose ps

# 停止服務
docker compose down
```

> **首次啟動提醒**：GitLab 與 Nexus 首次啟動約需 2～5 分鐘完成初始化，請待容器穩定後再依上方 [建置文件索引](#建置文件索引建議依序操作) 依序完成 01 ～ 05 步驟。
