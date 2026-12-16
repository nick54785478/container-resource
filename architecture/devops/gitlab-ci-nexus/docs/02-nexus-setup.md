# 02. Nexus 3 私有製品庫建置與權限設定

本文件說明如何初始化 `infra-nexus`（Sonatype Nexus 3），檢視內建 Maven 倉庫結構，並依**最小權限原則**建立專供 GitLab CI 使用的發布帳號。

---

## 1. 取得初始密碼並完成初始化精靈

1. 確認 `infra-nexus` 啟動約 1～2 分鐘後，於終端機查詢初始隨機密碼：

```bash
docker exec infra-nexus cat /nexus-data/admin.password
```

![查詢 Nexus 初始密碼](./images/02-nexus-01.png)

2. 開啟瀏覽器前往 [http://localhost:8081](http://localhost:8081)，點擊右上角 **Sign in**，使用帳號 `admin` 與剛才取得的 UUID 密碼登入。
3. 依 Setup Wizard 完成設定：
   - **New Password**：設定新的 `admin` 管理員密碼。
   - **Configure Anonymous Access**：選擇 **Disable anonymous access**（關閉匿名存取，避免企業內部底層包在未經認證下被讀取），點擊 **Next** → **Finish**。

![完成 Nexus Setup Wizard](./images/02-nexus-02.png)

---

## 2. 檢視並確認 Maven 預設倉庫結構

點擊左側齒輪圖示（**Server administration and configuration**）→ **Repository → Repositories**：

![進入 Nexus Repositories 管理](./images/02-nexus-03.png)

確認系統已內建以下 4 個預設 Maven 倉庫：

![確認 4 個預設 Maven 倉庫](./images/02-nexus-04.png)

| 倉庫名稱 | 類型（Type） | 用途與注意事項 |
| :--- | :--- | :--- |
| `maven-releases` | `hosted`（本地託管） | 存放正式發布的底層包（版號不帶 `-SNAPSHOT`，例如 `1.0.0`）。確認 Deployment policy 為 **Disable redeploy**（禁止覆蓋同版號，確保建置可重現）。 |
| `maven-snapshots` | `hosted`（本地託管） | 存放開發測試版底層包（版號帶 `-SNAPSHOT`，例如 `1.0.0-SNAPSHOT`）。確認 Deployment policy 為 **Allow redeploy**（允許 CI 每次 Push 覆蓋上傳）。 |
| `maven-central` | `proxy`（代理快取） | 代理 Maven Central（`https://repo1.maven.org/maven2/`），自動快取外部第三方依賴套件。 |
| `maven-public` | `group`（聚合群組） | 將 `maven-releases`、`maven-snapshots`、`maven-central` 聚合為單一入口 URL，下游微服務只需在 `settings.xml` 指向此倉庫即可同時拉取私有與公開套件。 |

---

## 3. 建立 GitLab CI 專用發布帳號（最小權限原則）

> **安全提醒**：請勿直接在 `.gitlab-ci.yml` 或 `settings.xml` 中使用 `admin` 帳號，應建立僅具 Maven 讀寫權限的專用帳號。

### 3.1 建立角色（Role）

1. 進入 **Security → Roles → Create role**（選擇 **Nexus role**）：

![建立 Nexus Role](./images/02-nexus-05.png)

2. **Role ID / Role Name** 填入 `maven-deploy-role`：

![填入 maven-deploy-role](./images/02-nexus-06.png)

3. 在 **Privileges** 搜尋框篩選 `nx-repository-view-maven2`，將以下 5 項權限加入右側 **Applied** 後點擊 **Create role**：
   - `nx-repository-view-maven2-*-read`（讀取與下載所有 Maven 倉庫）
   - `nx-repository-view-maven2-*-browse`（瀏覽目錄索引）
   - `nx-repository-view-maven2-maven-releases-add`（上傳至 releases）
   - `nx-repository-view-maven2-maven-snapshots-add`（上傳至 snapshots）
   - `nx-repository-view-maven2-maven-snapshots-edit`（覆蓋更新 snapshots）

![指派 Maven 倉庫權限](./images/02-nexus-07.png)

### 3.2 建立使用者（User）

1. 進入 **Security → Users → Create local user**：

![建立 Local User](./images/02-nexus-08.png)

2. 填寫使用者資訊：
   - **ID**：`ci-deployer`（後續填進 Maven `settings.xml` / GitLab `NEXUS_USER`）
   - **First name / Last name / Email**：`CI` / `Deployer` / `ci@local.dev`
   - **Password**：設定專用密碼（後續存進 GitLab `NEXUS_PASSWORD`）
   - **Status**：`Active`

![填寫 ci-deployer 帳號資訊](./images/02-nexus-09.png)

3. 在 **Roles** 將 `maven-deploy-role` 加入右側 **Granted**，點擊 **Create local user**：

![指派 maven-deploy-role](./images/02-nexus-10.png)

4. **驗證**：登出 `admin` 後改以 `ci-deployer` 登入，確認可瀏覽 `maven-public`、`maven-releases` 與 `maven-snapshots`，且左側不會出現系統管理（齒輪）選單：

![驗證 ci-deployer 權限](./images/02-nexus-11.png)

---

## 4. 倉庫內外網端點對照說明

| 倉庫用途 | Docker 內網網址（供 GitLab Runner 使用） | 本機開發網址（供本機 IDE / `mvn` 使用） |
| :--- | :--- | :--- |
| **上傳正式版（Releases）** | `http://infra-nexus:8081/repository/maven-releases/` | `http://localhost:8081/repository/maven-releases/` |
| **上傳快照版（Snapshots）** | `http://infra-nexus:8081/repository/maven-snapshots/` | `http://localhost:8081/repository/maven-snapshots/` |
| **拉取所有依賴（Public Group）** | `http://infra-nexus:8081/repository/maven-public/` | `http://localhost:8081/repository/maven-public/` |

![Nexus 倉庫端點說明](./images/02-nexus-12.png)

![三個端點對應設定位置](./images/02-nexus-13.png)

> **內外網差異提醒**：
> - **GitLab Runner（容器內部）**：使用 `http://infra-nexus:8081/repository/...`（前提是 Runner 的 `config.toml` 已設定 `network_mode = "infra_devops_net"`）。
> - **Windows 本機開發（STS4 / IntelliJ）**：本機不在 Docker 網路內，請使用 `http://localhost:8081/repository/...` 以於本機執行 `mvn clean install` 拉取私有底層包。
