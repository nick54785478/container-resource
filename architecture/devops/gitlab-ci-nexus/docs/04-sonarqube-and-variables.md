# 04. SonarQube 設定與 GitLab CI/CD Variables 配置

要在 GitLab CI 中自動執行 SonarQube 靜態程式碼掃描與 Nexus 發布，需先於 `infra-sonarqube` 取得全域分析 Token，再與 Nexus 發布帳密一起設定至 GitLab CI/CD Variables。

---

## 1. 登入 SonarQube 並產生 Global Analysis Token

### 1.1 初次登入與修改密碼
1. 開啟瀏覽器前往 [http://localhost:9000](http://localhost:9000)。
2. 預設帳號與密碼皆為 **`admin`**，點擊 **Log in**。
3. 系統會強制要求修改密碼，輸入舊密碼 `admin` 並設定新密碼後點擊 **Update**，即可進入 Projects 總覽頁。

> **異常重置提示**：若使用 `admin` / `admin` 登入持續失敗（通常是先前初始化中斷導致資料異常），可執行 `docker compose down -v && docker compose up -d` 重置資料卷後重新初始化。

### 1.2 產生 Global Analysis Token（推薦，全專案共用）
1. 點擊右上角圓形頭像（**A**）→ **My Account** → 切換至 **Security** 分頁。
2. 在 **Generate Tokens** 區塊填寫：
   - **Name**：`gitlab-ci-scanner`
   - **Type**：選擇 **Global Analysis Token**（可掃描所有新建專案，無需逐一建 Token）
   - **Expires in**：`No expiration`（本機開發環境最省事）
3. 點擊 **Generate**：

![產生 SonarQube Global Analysis Token](./images/04-sonar-01.png)

4. 立即複製以 `sqa_` / `squ_` 開頭的明文 Token（離開此畫面後將無法再次檢視）：

![複製 SonarQube Token](./images/04-sonar-02.png)

---

## 2. 在 GitLab 設定 CI/CD Variables

建議將變數設定在 **Group（群組）層級** 或 **Admin 全域層級**，未來新增任何 Java 底層包或微服務專案即可直接繼承：

- **Group 層級**：進入 GitLab Group → 左側選單 **Settings → CI/CD → Variables**
- **單一專案層級**：進入專案 → 左側選單 **Settings → CI/CD → Variables**

點擊 **Add variable**，依序建立以下 3 組變數：

![新增 GitLab CI/CD Variables](./images/04-sonar-03.png)

| Key | Value | 選項建議 |
| :--- | :--- | :--- |
| `SONAR_TOKEN` | `<剛才產生的 SonarQube Global Analysis Token>` | 勾選 **Mask variable**、**取消勾選 Protect variable** |
| `NEXUS_USER` | `ci-deployer` | **取消勾選 Protect variable** |
| `NEXUS_PASSWORD` | `<ci-deployer 的密碼>` | 勾選 **Mask variable**、**取消勾選 Protect variable** |

> **為什麼要取消勾選 `Protect variable`？**  
> 預設勾選 `Protect variable` 時，僅有 `main` 等受保護分支可讀取該變數；取消勾選後，在 `develop`、`dev` 或 `feature/*` 分支 Push 程式碼時，CI 才能順利執行 SonarQube 掃描與 `-SNAPSHOT` 發布。

確認清單中 3 組變數皆已建立完成：

![確認 Variables 建立完成](./images/04-sonar-04.png)
