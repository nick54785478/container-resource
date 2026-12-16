# GitLab CI/CD + SonarQube 本地 DevOps 環境

基於 Docker Compose 建置的本地 **GitLab CE + GitLab Runner + SonarQube + PostgreSQL** 一站式 CI/CD 與程式碼品質檢測環境。

---

## 目錄

- [目錄結構](#目錄結構)
- [服務與連接埠](#服務與連接埠)
- [快速啟動與預設登入](#快速啟動與預設登入)
  - [1. 啟動容器與取得 GitLab 初始密碼](#1-啟動容器與取得-gitlab-初始密碼)
  - [2. SonarQube 預設登入與資料重置](#2-sonarqube-預設登入與資料重置)
- [建立 GitLab CI 完整流程](#建立-gitlab-ci-完整流程)
  - [步驟 1：註冊 GitLab Runner](#步驟-1註冊-gitlab-runner)
  - [步驟 2：為專案配置 SonarQube 與產生 Token](#步驟-2為專案配置-sonarqube-與產生-token)
  - [步驟 3：在 GitLab 專案中設定 CI 變數](#步驟-3在-gitlab-專案中設定-ci-變數)
  - [步驟 4：建立 `.gitlab-ci.yml`](#步驟-4建立-gitlab-ciyml)
  - [步驟 5：建立 `dev` 分支並設為預設主支](#步驟-5建立-dev-分支並設為預設主支)
  - [步驟 6：觸發並驗證 Pipeline](#步驟-6觸發並驗證-pipeline)
- [Runner `config.toml` 調整與常見問題排解](#runner-configtoml-調整與常見問題排解)
  - [調整 `config.toml` 解決容器內無法 Clone](#調整-configtoml-解決容器內無法-clone)
  - [問題與調整彙總表](#問題與調整彙總表)
- [附錄：`.gitlab-ci.yml` 範本](#附錄gitlab-ciyml-範本)

---

## 目錄結構

```text
gitlabci/
├── docker-compose.yml
├── .gitignore
├── runner-config/
│   └── config.toml.example
├── images/
└── README.md
```

> 執行期產生的 `gitlab/`（設定、金鑰、儲存庫資料與日誌）與含實際 Token 的 `runner-config/config.toml` 已列入 `.gitignore`，避免敏感金鑰與龐大資料進入版控。

---

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **GitLab CE** | `gitlab/gitlab-ce:latest` | `gitlabci-web-1` | `8888` (HTTP), `2222` → `22` (SSH) | Web UI：[http://localhost:8888](http://localhost:8888)（已關閉內建 Prometheus、限制 Puma/Sidekiq 節省記憶體） |
| **GitLab Runner** | `gitlab/gitlab-runner:latest` | `gitlabci-runner-1` | — | 掛載 `/var/run/docker.sock` 與 `./runner-config:/etc/gitlab-runner` |
| **SonarQube** | `sonarqube:lts-community` | `gitlabci-sonarqube-1` | `9000` | Web UI：[http://localhost:9000](http://localhost:9000)（預設帳密 `admin` / `admin`） |
| **SonarQube DB** | `postgres:15-alpine` | `gitlabci-sonarqube-db-1` | — | 內部資料庫（DB: `sonarqube`，帳號 `sonar` / 密碼 `sonarpassword`） |

---

## 快速啟動與預設登入

### 1. 啟動容器與取得 GitLab 初始密碼

```bash
docker compose up -d
```

> GitLab 首次啟動約需 2～5 分鐘完成初始化。

取得 GitLab 初始 `root` 密碼：

```bash
docker exec -it gitlabci-web-1 grep 'Password:' /etc/gitlab/initial_root_password
```

開啟 [http://localhost:8888](http://localhost:8888)，使用帳號 `root` 與上述密碼登入。

停止服務：

```bash
docker compose down
```

### 2. SonarQube 預設登入與資料重置

#### 預設網頁登入帳密

開啟 SonarQube（[http://localhost:9000](http://localhost:9000)）：

- **帳號 (Login)**：`admin`
- **密碼 (Password)**：`admin`

> **注意**：首次使用 `admin` / `admin` 登入成功後，系統會強制要求設定一組新密碼，輸入新密碼確認後即可進入主畫面。

#### 若輸入 `admin` / `admin` 仍提示失敗（強制重置）

通常因先前啟動失敗或資料庫中斷導致初始資料損毀，請依以下步驟重置 SonarQube 資料：

```powershell
# 1. 停止容器（若使用 Named Volume，可加 -v 一併清除 Volume）
docker compose down

# 2. 若有使用本機掛載的 ./sonar 資料夾，將其刪除以清空舊資料
Remove-Item -Recurse -Force ./sonar
# （若權限卡住，可在 Windows 檔案總管直接手動刪除專案下的 sonar 資料夾；若使用 docker-compose Named Volume，則執行 docker compose down -v）

# 3. 重新啟動
docker compose up -d
```

等待約 1～2 分鐘後，重新開啟 [http://localhost:9000](http://localhost:9000) 使用 `admin` / `admin` 登入即可。

---

## 建立 GitLab CI 完整流程

配置本機 GitLab CI/CD 包含以下階段：註冊 Runner、配置 SonarQube 與產生 Token、在 GitLab 設定 CI 變數、撰寫 `.gitlab-ci.yml`，以及建立 `dev` 分支觸發 Pipeline。

### 步驟 1：註冊 GitLab Runner

Runner 容器需要與 GitLab 實例配對才能接收 Job。

#### 1.1 取得 Runner Registration Token

1. 進入 GitLab 管理者頁面：[http://localhost:8888/admin](http://localhost:8888/admin)。
2. 點擊 **Admin Area（板手圖示）→ CI/CD → Runners**（或直接在專案內進入 **Settings → CI/CD → Runners**）。

![GitLab Admin Runners 頁面](./images/01-gitlab-admin-runners.png)

3. 建立一個新的 **Instance runner** 或 **Project runner**，取得系統自動產生的 `glrt-...` 註冊 Token。

![建立 Runner 步驟 1](./images/02-create-runner-1.png)

![建立 Runner 步驟 2](./images/03-create-runner-2.png)

![取得 Runner Token](./images/04-runner-token.png)

> **注意**：此 Token 只會在建立時顯示一次，建議先複製保存。

<details>
<summary>補充說明：GitLab CI 中 Tag 的作用與選擇</summary>

在 GitLab CI/CD 中，**Tag** 主要用來指定「哪一台 Runner 負責執行哪一個 Job」：

1. **寫 Tag（指定標籤）**
   - **運作機制**：在 Runner 上打標籤（例如 `docker`、`gpu`、`k8s`），`.gitlab-ci.yml` 中宣告相同 `tags` 的 Job 只會被擁有該標籤的 Runner 接收。
   - **適用情境**：硬體／環境隔離（如 macOS 實體機、GPU 機器）、正式環境部署隔離（如 `prod-deployer`）。

```yaml
build-job:
  stage: build
  tags:
    - docker # 只有帶有 "docker" 標籤的 Runner 才會抓這個 Job
  script:
    - docker build -t my-app .
```

2. **不寫 Tag（留空 / 勾選 Run untagged jobs）**
   - **運作機制**：當 Runner 勾選 **Run untagged jobs** 時，會自動接收所有未宣告 `tags` 的 Job。
   - **適用情境**：本機開發測試（單一 Runner 共用）或一般單元測試、程式碼檢查的 Shared Pool。

</details>

#### 1.2 在終端機註冊 Runner

因為 GitLab Runner 以 Docker 容器運行，**不能直接照抄畫面上的 `localhost:8888`**（容器內 `localhost` 指向 Runner 自己），請在 PowerShell 執行以下指令（將 `<YOUR_RUNNER_TOKEN>` 替換為剛才取得的 Token）：

```powershell
docker exec -it gitlabci-runner-1 gitlab-runner register `
  --non-interactive `
  --url "http://web:8888" `
  --token "<YOUR_RUNNER_TOKEN>" `
  --executor "docker" `
  --docker-image "docker:latest" `
  --docker-network-mode "gitlabci_devops-net"
```

> **關鍵參數說明**：
> - `--url`：填入容器內網服務名稱 `http://web:8888`，而非 `localhost`。
> - `--docker-network-mode`：指定為 Compose 建立的網路名稱（`gitlabci_devops-net`，可用 `docker network ls` 確認），讓 CI 啟動的建置容器能直接連到 `web:8888` 與 `sonarqube:9000`。

出現以下結果即代表註冊成功：

![Runner 註冊成功輸出](./images/05-runner-register-ok.png)

#### 1.3 驗證 Runner 狀態

回到 GitLab 網頁的 Runners 清單，確認該 Runner 狀態顯示綠色圓點（**Online**）：

![Runner 狀態為 Online](./images/06-runner-online.png)

---

### 步驟 2：為專案配置 SonarQube 與產生 Token

#### 2.1 在 GitLab 產生 Personal Access Token

SonarQube 需要一把具備 `api` 權限的 GitLab Token 才能讀取專案並回傳 MR 狀態：

1. 進入 **Profile → Access → Personal access tokens → Generate Token**，在下拉清單中選擇 **Legacy token**。

![建立 GitLab Personal Access Token](./images/07-gitlab-pat-menu.png)

2. 填寫表單欄位：
   - **Token name**：輸入名稱，例如 `sonarqube-integration`
   - **Expiration date**：依需求選擇較遠日期或留空
   - **Scopes（最關鍵）**：務必勾選 **`api`**

![填寫 PAT 表單](./images/08-gitlab-pat-form.png)

![取得建立好的 PAT](./images/09-gitlab-pat-created.png)

#### 2.2 在 SonarQube 連結 GitLab 並匯入專案

1. 進入 SonarQube（[http://localhost:9000](http://localhost:9000)），選擇 GitLab 整合設定：

![SonarQube GitLab 設定](./images/10-sonarqube-gitlab-config.png)

2. 貼上剛才建立的 GitLab Personal Access Token 並按下 **Save**，畫面會自動列出 GitLab 上的所有 Repositories：

![輸入 GitLab PAT](./images/11-sonarqube-pat-input.png)

3. 找到目標專案點擊 **Set up**，設置 Project Key 並選擇 **Maven**（或對應語言）進行下一步：

![點選 Set up 匯入專案](./images/12-sonarqube-setup-project.png)

![選擇 Maven 分析方式](./images/13-sonarqube-maven-select.png)

#### 2.3 在 SonarQube 產生分析 Token（二擇一）

- **方式 A：產生 Project Token**（僅限單一專案使用）
  在目前畫面點擊 **Generate a token**，複製產生的 Token 字串：

![產生 SonarQube Project Token](./images/14-sonarqube-project-token.png)

- **方式 B：建立 Global Analysis Token**（可分析所有專案，不受特定 Project Key 限制）
  進入 **Administration → Security → Users → Tokens**：

![SonarQube Administration Security](./images/15-sonarqube-admin-security.png)

  輸入設定並點擊 **Generate**：
  - **Name**：`gitlab-global-token`
  - **Type**：選擇 **Global Analysis Token**（或 User Token）
  - **Expires in**：`30 days` 或 `No expiration`

![填寫 Global Analysis Token 表單](./images/16-sonarqube-global-token-form.png)

  複製產生的 Token：

![複製 Global Analysis Token](./images/17-sonarqube-global-token-copy.png)

---

### 步驟 3：在 GitLab 專案中設定 CI 變數

1. 在 GitLab 建立或進入目標專案（例如 `scs-facade`），前往左側選單 **Settings → CI/CD → Variables**：

![進入 GitLab CI/CD Variables](./images/18-gitlab-ci-variables-menu.png)

2. 點擊 **Add variable** 依序新增以下三組變數：

![新增 CI Variable](./images/19-gitlab-add-variable.png)

| Key | Value | 選項建議 |
| :--- | :--- | :--- |
| `SONAR_HOST_URL` | `http://sonarqube:9000` | 取消勾選 **Protect variable**（方便各分支測試） |
| `SONAR_TOKEN` | `<剛才產生的 SonarQube Token>` | 勾選 **Mask variable**、取消勾選 **Protect variable** |
| `CI_SERVER_URL` | `http://web:8888` | 取消勾選 **Protect variable** |

3. 確認 Variables 清單中已顯示這三組變數，接著回到 SonarQube 分頁點擊左下角 **Continue**：

![確認 CI Variables 清單](./images/20-gitlab-variables-list.png)

---

### 步驟 4：建立 `.gitlab-ci.yml`

![建立 .gitlab-ci.yml 步驟](./images/21-gitlab-ci-yml-step.png)

在專案根目錄建立 `.gitlab-ci.yml`，可依專案類型選用對應範本：

- **情境 A（通用專案）**：使用 Sonar Scanner CLI 掃描任何語言 → 參考 [附錄 A](#附錄-a通用專案sonar-scanner-cli)
- **情境 B（Java / Maven 專案）**：整合 Sonar Maven Plugin 於建置階段一併分析 → 參考 [附錄 B](#附錄-bjava--maven-專案sonar-maven-plugin)

評估與選擇建議：

![Sonar Scanner 與 Maven Plugin 比較建議](./images/22-scanner-comparison.png)

---

### 步驟 5：建立 `dev` 分支並設為預設主支

#### 5.1 建立 `dev` 分支

1. 開啟 GitLab 專案頁面（例如 `http://localhost:8888/mygroup/scs-facade`），點擊分支選單旁的 **`+` → New branch**。

![點擊 New branch](./images/23-gitlab-new-branch-menu.png)

2. **Branch name** 輸入 `dev`，**Create from** 選擇 `main`，點擊 **Create branch**。

![建立 dev 分支](./images/24-gitlab-create-dev-branch.png)

3. 確認分支清單中已出現 `dev` 分支：

![確認 dev 分支已建立](./images/25-gitlab-dev-branch-created.png)

#### 5.2 將 `dev` 設為預設主支

進入專案左側 **Settings → Repository → Branch defaults**，將 **Default branch** 切換為 `dev` 並點擊 **Save changes**：

![設定 dev 為 Default branch](./images/26-gitlab-default-branch-dev.png)

#### 5.3 Clone 專案並推送 `.gitlab-ci.yml`

```bash
# 1. Clone 指定 dev 分支
git clone -b dev http://localhost:8888/mygroup/scs-facade.git
cd scs-facade
git branch

# 2. 將 .gitlab-ci.yml 加入並推送至 dev
git status
git add .gitlab-ci.yml
git commit -m "ci: add gitlab-ci configuration"
git push origin dev
```

在 GitLab 專案畫面看到 `.gitlab-ci.yml` 即代表推送成功：

![確認 .gitlab-ci.yml 已推送至 GitLab](./images/27-gitlab-ci-yml-pushed.png)

---

### 步驟 6：觸發並驗證 Pipeline

1. 進入 GitLab 專案的 **Build → Pipelines** 觀察執行過程。
2. **驗收標準**：
   - GitLab Pipeline 顯示綠色勾勾（**Passed**）。
   - 開啟 SonarQube（[http://localhost:9000](http://localhost:9000)），首頁即可看到該專案的程式碼品質分析報告與 Quality Gate 狀態。

---

## Runner `config.toml` 調整與常見問題排解

### 調整 `config.toml` 解決容器內無法 Clone

若 Pipeline 發生建置容器無法連線到 `localhost:8888` 下載程式碼的錯誤（如下圖）：

![Runner 無法連線 localhost:8888 錯誤](./images/28-runner-clone-error.png)

> 若使用本目錄 `docker-compose.yml`（已掛載 `./runner-config:/etc/gitlab-runner`），可直接編輯 `./runner-config/config.toml`（可參考 [`runner-config/config.toml.example`](./runner-config/config.toml.example)）；若未掛載本機目錄，則可透過 `docker cp` 取出修改：

```bash
# 1. 複製容器內的設定檔至本機
docker cp gitlabci-runner-1:/etc/gitlab-runner/config.toml ./config.toml
```

![複製出 config.toml](./images/29-runner-copy-config-toml.png)

2. 在所有 `[[runners]]` 區塊中補上（網路名稱需與 `docker-compose.yml` 的內部網路同名）：

```toml
clone_url = "http://web:8888"
network_mode = "gitlabci_devops-net"
```

![編輯 config.toml 加入 clone_url 與 network_mode](./images/30-runner-config-toml-edit.png)

```bash
# 3. 拷貝回容器內並重啟 Runner
docker cp ./config.toml gitlabci-runner-1:/etc/gitlab-runner/config.toml
docker restart gitlabci-runner-1
```

### 問題與調整彙總表

| 階段 | 錯誤訊息 / 現象 | 根本原因 | 調整方案 |
| :--- | :--- | :--- | :--- |
| **1. 網路解析** | `Failed to connect to localhost:8888 after 0 ms` | Runner 執行建置容器時預設讀取 GitLab 外部網址 `localhost:8888`，容器內 `localhost` 指向自己；或設定檔內多個 runner 未全部配置。 | 在 Runner 的 `config.toml` 中為所有 `[[runners]]` 加上 `clone_url = "http://web:8888"` 與 `network_mode = "gitlabci_devops-net"`，強制透過 Docker 內網服務名稱拉取程式碼。 |
| **2. Maven 專案結構** | `there is no POM in this directory` | 專案根目錄尚未推送 `pom.xml`，或 Windows 隱藏副檔名導致實際檔名為 `pom.xml.txt`。 | 在專案根目錄補上標準命名的 `pom.xml` 並推送至 GitLab `dev` 分支。 |
| **3. 外掛解析** | `No plugin found for prefix 'sonar'` | Maven 預設只搜尋 Apache 與 Codehaus 插件前綴，Sonar 外掛屬於 `org.sonarsource.scanner.maven`，無法直接用 `sonar:sonar`。 | 將指令改為完整外掛座標：`org.sonarsource.scanner.maven:sonar-maven-plugin:sonar`。 |
| **4. 應用打包** | `Execution repackage ... failed: Unable to find main class` | Spring Boot 外掛在 `verify`/`package` 階段自動觸發打包，但專案未含 `@SpringBootApplication` 主程式（或僅為模組庫）。 | 在 Maven 指令加入 `-Dspring-boot.repackage.skip=true`，僅需 `compile` 產出 `.class` 檔即可進行靜態分析。 |
| **5. 伺服器網址格式** | `Failed to query server version: URI with undefined scheme` | 傳入 `-Dsonar.host.url` 的變數為空值或缺少 `http://` 協定前綴。 | 在 `.gitlab-ci.yml` 加上預設 fallback：`-Dsonar.host.url="${SONAR_HOST_URL:-http://sonarqube:9000}"`。 |
| **6. 權限認證** | `You're not authorized to run analysis` | 1. 使用 Project Token 但 Maven 預設送出的 `groupId:artifactId` 與 Project Key 不符。<br>2. GitLab 變數勾選了 **Protect variable**，在未保護分支執行時為空值。 | 1. 改用 **Global Analysis Token** 或明確指定 `-Dsonar.projectKey="scs-facade"`。<br>2. GitLab CI 變數取消勾選 **Protect variable**。<br>3. 補上相容參數 `-Dsonar.login="${SONAR_TOKEN}"`。 |

---

## 附錄：`.gitlab-ci.yml` 範本

### 附錄 A：通用專案（Sonar Scanner CLI）

<details>
<summary>展開查看通用專案 .gitlab-ci.yml 範本</summary>

```yaml
stages:
  - test
  - sonarqube-check

unit-test:
  stage: test
  image: alpine:latest
  script:
    - echo "Running unit tests..."
    - echo "Tests passed!"

sonarqube-analysis:
  stage: sonarqube-check
  image:
    name: sonarsource/sonar-scanner-cli:latest
    entrypoint: [""]
  variables:
    SONAR_USER_HOME: "${CI_PROJECT_DIR}/.sonar"
    GIT_DEPTH: "0"
  cache:
    key: "${CI_JOB_NAME}"
    paths:
      - .sonar/cache
  script:
    - >-
      sonar-scanner
      -Dsonar.host.url="${SONAR_HOST_URL}"
      -Dsonar.token="${SONAR_TOKEN}"
      -Dsonar.projectKey="${CI_PROJECT_PATH_SLUG}"
      -Dsonar.projectName="${CI_PROJECT_NAME}"
      -Dsonar.sources="."
      -Dsonar.qualitygate.wait=true
  allow_failure: true
  only:
    - main
    - dev
```

</details>

### 附錄 B：Java / Maven 專案（Sonar Maven Plugin）

<details>
<summary>展開查看 Java / Maven 專案 .gitlab-ci.yml 完整註解範本</summary>

```yaml
# ==========================================
# 定義 CI/CD Pipeline 階段流程
# ==========================================
stages:
  - sonarqube-check # 程式碼品質與靜態檢測階段

# ==========================================
# SonarQube 分析任務定義
# ==========================================
sonarqube-analysis:
  stage: sonarqube-check
  image: maven:3.9-eclipse-temurin-17 # Maven 3.9 + Eclipse Temurin JDK 17
  variables:
    # 將 Sonar 快取目錄導向專案工作目錄，以便 GitLab Cache 正確保存
    SONAR_USER_HOME: "${CI_PROJECT_DIR}/.sonar"
    # 關閉 Git 淺層複製（Fetch full history），讓 SonarQube 可分析 Git Blame
    GIT_DEPTH: "0"
    # 指定 Maven 本地倉庫路徑以啟用跨 Pipeline 快取
    MAVEN_OPTS: "-Dmaven.repo.local=.m2/repository"

  # ==========================================
  # 快取機制設定（跨 Pipeline 保留依賴）
  # ==========================================
  cache:
    key: "${CI_COMMIT_REF_SLUG}"
    paths:
      - .sonar/cache   # 快取 SonarQube 下載的分析插件與規則包
      - .m2/repository # 快取 Maven 下載的 Jar 依賴套件

  # ==========================================
  # 實際執行的建置與掃描指令
  # ==========================================
  script:
    - >-
      mvn clean compile
      org.sonarsource.scanner.maven:sonar-maven-plugin:sonar
      -Dspring-boot.repackage.skip=true
      -Dsonar.host.url="${SONAR_HOST_URL:-http://sonarqube:9000}"
      -Dsonar.token="${SONAR_TOKEN}"
      -Dsonar.login="${SONAR_TOKEN}"
      -Dsonar.projectKey="scs-facade"
      -Dsonar.qualitygate.wait=true
    # 參數說明：
    # 1. mvn clean compile: 清理並編譯原始碼產出 .class 檔供靜態分析使用
    # 2. org.sonarsource.scanner.maven:sonar-maven-plugin:sonar: 使用完整外掛座標避免 prefix 找不到
    # 3. -Dspring-boot.repackage.skip=true: 跳過 Spring Boot 打包避免缺少 Main Class 報錯
    # 4. -Dsonar.host.url: SonarQube 位址（若未設定變數則預設 http://sonarqube:9000）
    # 5. -Dsonar.token / -Dsonar.login: 同時傳入確保不同 scanner 版本相容性
    # 6. -Dsonar.projectKey="scs-facade": 明確鎖定與 SonarQube 一致的專案 Key
    # 7. -Dsonar.qualitygate.wait=true: 等待 Quality Gate 判定結果回傳後才結束 Job

  # 允許此任務失敗：Quality Gate 未通過時顯示黃色 Warning 而非阻擋 Pipeline
  allow_failure: true

  # ==========================================
  # 觸發條件
  # ==========================================
  only:
    - main
    - dev
```

</details>
