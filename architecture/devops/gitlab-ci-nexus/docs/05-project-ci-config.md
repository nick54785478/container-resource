# 05. Java 21 底層包專案 CI/CD 與 Maven 配置指南

要讓 Java 21 底層函式庫（Library / Starter）在每次 Push 或打 Tag 時自動完成 **編譯測試 → SonarQube 靜態分析 → 發布至 `infra-nexus`**，需於專案根目錄配置三個核心檔案：`pom.xml`、`ci-settings.xml` 與 `.gitlab-ci.yml`。

> **底層包重點優化**：設定 `-Dspring-boot.repackage.skip=true`（並於 `pom.xml` 設定 `spring-boot-maven-plugin` `skip=true`），確保產出標準 JAR 而非無法被其他微服務引入的 Fat JAR。

---

## 1. 底層包 `pom.xml` 關鍵配置

加入 Java 21 屬性、SonarQube 內部連線位址與 `<distributionManagement>`（`<id>` 必須與 `ci-settings.xml` 中的 `<server><id>` 一致）：

<details>
<summary>展開查看完整 pom.xml 關鍵設定範本</summary>

```xml
<project>
  <!-- 省略 groupId, artifactId, version（開發期建議設為 1.0.0-SNAPSHOT） -->

  <properties>
    <java.version>21</java.version>
    <maven.compiler.source>21</maven.compiler.source>
    <maven.compiler.target>21</maven.compiler.target>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    <!-- SonarQube 內部連線位址 -->
    <sonar.host.url>http://infra-sonarqube:9000</sonar.host.url>
  </properties>

  <!-- 指定 mvn deploy 上傳目標（id 必須與 settings.xml 的 server id 一致） -->
  <distributionManagement>
    <repository>
      <id>nexus-releases</id>
      <name>Nexus Release Repository</name>
      <url>http://infra-nexus:8081/repository/maven-releases/</url>
    </repository>
    <snapshotRepository>
      <id>nexus-snapshots</id>
      <name>Nexus Snapshot Repository</name>
      <url>http://infra-nexus:8081/repository/maven-snapshots/</url>
    </snapshotRepository>
  </distributionManagement>

  <build>
    <plugins>
      <!-- 若底層包有引入 spring-boot-maven-plugin，必須設定 skip=true 才能產出標準 JAR -->
      <plugin>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-maven-plugin</artifactId>
        <configuration>
          <skip>true</skip>
        </configuration>
      </plugin>
    </plugins>
  </build>
</project>
```

</details>

---

## 2. GitLab CI 專用 `ci-settings.xml`

於專案根目錄建立 `ci-settings.xml`（透過環境變數讀取 GitLab 設定的 `NEXUS_USER` 與 `NEXUS_PASSWORD`，避免明文寫死密碼，並透過 `maven-public` Mirror 統一拉取依賴）：

<details>
<summary>展開查看完整 ci-settings.xml 範本</summary>

```xml
<?xml version="1.0" encoding="UTF-8"?>
<settings xmlns="http://maven.apache.org/SETTINGS/1.0.0"
          xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
          xsi:schemaLocation="http://maven.apache.org/SETTINGS/1.0.0 http://maven.apache.org/xsd/settings-1.0.0.xsd">

  <!-- 綁定上傳認證，id 必須與 pom.xml 的 distributionManagement 完全一致 -->
  <servers>
    <server>
      <id>nexus-releases</id>
      <username>${env.NEXUS_USER}</username>
      <password>${env.NEXUS_PASSWORD}</password>
    </server>
    <server>
      <id>nexus-snapshots</id>
      <username>${env.NEXUS_USER}</username>
      <password>${env.NEXUS_PASSWORD}</password>
    </server>
    <server>
      <id>nexus-public</id>
      <username>${env.NEXUS_USER}</username>
      <password>${env.NEXUS_PASSWORD}</password>
    </server>
  </servers>

  <!-- 統一透過 Nexus 的 maven-public 群組拉取所有公開與私有依賴 -->
  <mirrors>
    <mirror>
      <id>nexus-public</id>
      <mirrorOf>*</mirrorOf>
      <name>Infra Nexus Public Group</name>
      <url>http://infra-nexus:8081/repository/maven-public/</url>
    </mirror>
  </mirrors>
</settings>
```

</details>

---

## 3. 完整 `.gitlab-ci.yml`（三階段自動分流發布）

Pipeline 共分為三個階段：
1. **`test` (`build-and-test`)**：所有分支與 Tag 皆執行編譯與單元測試，產出 Surefire / JaCoCo 報告。
2. **`quality` (`sonarqube-check`)**：推送至 `main` / `develop` / `dev` 或建立 Tag 時執行 SonarQube 掃描並等待 Quality Gate。
3. **`deploy`**：
   - **`deploy-snapshot`**：推送至 `develop` / `dev` 時自動發布 `-SNAPSHOT` 至 `maven-snapshots`。
   - **`deploy-release`**：建立語意化 Tag（如 `v1.0.0`）時先防呆檢查 `pom.xml` 不得含 `-SNAPSHOT`，再發布正式版至 `maven-releases`。

<details>
<summary>展開查看完整 .gitlab-ci.yml 範本</summary>

```yaml
image: maven:3.9-eclipse-temurin-21

variables:
  # 指定 Maven 本地快取與 CI 專用 settings.xml 路徑
  MAVEN_OPTS: "-Dmaven.repo.local=/root/.m2/repository"
  MAVEN_CLI_OPTS: "-s ci-settings.xml --batch-mode --errors --fail-at-end"
  SONAR_USER_HOME: "${CI_PROJECT_DIR}/.sonar"
  GIT_DEPTH: "0"

stages:
  - test
  - quality
  - deploy

# 階段 1：編譯與執行單元測試（所有分支與 Tag 皆執行）
build-and-test:
  stage: test
  script:
    - mvn $MAVEN_CLI_OPTS clean test
  artifacts:
    when: always
    paths:
      - target/surefire-reports/
      - target/jacoco.exec
    expire_in: 1 day

# 階段 2：SonarQube 程式碼品質掃描（推送至 main / develop / dev 或打 Tag 時執行）
sonarqube-check:
  stage: quality
  needs: ["build-and-test"]
  script:
    - >-
      mvn $MAVEN_CLI_OPTS
      org.sonarsource.scanner.maven:sonar-maven-plugin:sonar
      -Dsonar.host.url="${SONAR_HOST_URL:-http://infra-sonarqube:9000}"
      -Dsonar.token="${SONAR_TOKEN}"
      -Dsonar.login="${SONAR_TOKEN}"
      -Dsonar.qualitygate.wait=true
  rules:
    - if: $CI_COMMIT_BRANCH == "main" || $CI_COMMIT_BRANCH == "develop" || $CI_COMMIT_BRANCH == "dev"
    - if: $CI_COMMIT_TAG

# 階段 3A：推送至 develop / dev 分支時，自動發布 SNAPSHOT 快照版至 Nexus
deploy-snapshot:
  stage: deploy
  needs: ["sonarqube-check"]
  script:
    - mvn $MAVEN_CLI_OPTS deploy -DskipTests -Dspring-boot.repackage.skip=true
  rules:
    - if: $CI_COMMIT_BRANCH == "develop" || $CI_COMMIT_BRANCH == "dev"

# 階段 3B：建立 Git Release Tag（如 v1.0.0）時，自動發布正式 Release 版至 Nexus
deploy-release:
  stage: deploy
  needs: ["sonarqube-check"]
  script:
    # 發布前檢查：pom.xml 版號不得包含 -SNAPSHOT，避免誤傳至 releases 倉庫報錯
    - |
      if grep -q "<version>.*-SNAPSHOT</version>" pom.xml; then
        echo "=========================================================="
        echo "錯誤：建立正式 Tag ($CI_COMMIT_TAG) 時，pom.xml 版號不可包含 -SNAPSHOT！"
        echo "請修改 pom.xml 為正式版號 (例如 1.0.0) 後再重新打 Tag。"
        echo "=========================================================="
        exit 1
      fi
    - mvn $MAVEN_CLI_OPTS deploy -DskipTests -Dspring-boot.repackage.skip=true
  rules:
    - if: $CI_COMMIT_TAG =~ /^v\d+\.\d+\.\d+$/
```

</details>
