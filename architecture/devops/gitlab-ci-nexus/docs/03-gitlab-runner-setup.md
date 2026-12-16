# 03. GitLab Runner 註冊與 `infra_devops_net` 網路綁定

為讓 `infra-gitlab-runner` 執行 CI 任務時啟動的暫存 Maven 容器能直接透過容器名稱存取 `http://infra-nexus:8081` 與 `http://infra-sonarqube:9000`，需建立全域 Instance Runner 並在 `config.toml` 綁定 `infra_devops_net` 網路與 `.m2` 依賴快取。

---

## 1. 在 GitLab 取得 Instance Runner Authentication Token

建議建立全域（Instance）Runner，讓所有 Java 底層包與微服務專案共用，無需逐一註冊：

1. 於 [http://localhost:8888](http://localhost:8888) 進入 **Admin Area** → 左側選單 **CI/CD → Runners**：

![進入 GitLab Admin Runners](./images/03-runner-01.png)

2. 點擊 **New instance runner**：
   - 勾選 **Run untagged jobs**（允許執行未指定 Tag 的 CI 任務）
   - **Description** 可填 `infra-docker-runner`
   - 點擊 **Create runner**

![建立 Instance Runner 步驟 1](./images/03-runner-02.png)

![建立 Instance Runner 步驟 2](./images/03-runner-03.png)

3. 複製畫面上顯示的 Runner authentication token（格式為 `glrt-xxxxxxxxxxxxxxxxxxxx`，離開此頁面後將無法再次檢視）：

![複製 Runner Token](./images/03-runner-04.png)

---

## 2. 在 `infra-gitlab-runner` 容器執行註冊

於終端機執行非互動式註冊指令（將 `<YOUR_GLRT_TOKEN>` 替換為上一步取得的 Token）：

```bash
docker exec -it infra-gitlab-runner gitlab-runner register \
  --non-interactive \
  --url "http://infra-gitlab:8888" \
  --token "<YOUR_GLRT_TOKEN>" \
  --executor "docker" \
  --docker-image "maven:3.9-eclipse-temurin-21" \
  --description "infra-docker-runner"
```

![Runner 註冊成功輸出](./images/03-runner-05.png)

回到 GitLab **Admin → CI/CD → Runners** 重新整理，確認該 Runner 顯示綠色圓點（**Online**）：

![確認 Runner 為 Online](./images/03-runner-06.png)

---

## 3. 修改 `config.toml` 綁定 `infra_devops_net` 網路與 Maven 快取

預設註冊後，Runner 啟動的暫存 Maven 容器會落在預設 `bridge` 網路中，導致無法解析 `infra-nexus` 與 `infra-sonarqube`。

1. 檢視目前生成的 `config.toml`：

```bash
docker exec infra-gitlab-runner cat /etc/gitlab-runner/config.toml
```

![檢視 config.toml](./images/03-runner-07.png)

2. 寫入 `network_mode = "infra_devops_net"` 與 `/root/.m2:/root/.m2` 依賴快取掛載（避免每次 CI 建置都重新下載所有 Maven 依賴）：

```bash
docker exec infra-gitlab-runner sed -i '/volumes =/c\    network_mode = "infra_devops_net"\n    volumes = ["/cache", "/root/.m2:/root/.m2"]' /etc/gitlab-runner/config.toml
```

> 若同時遇到容器內無法 Clone `localhost:8888`，亦請於 `[[runners]]` 區塊補上 `clone_url = "http://infra-gitlab:8888"`。

3. 重啟 Runner 容器讓設定生效並確認內容：

```bash
docker restart infra-gitlab-runner
docker exec infra-gitlab-runner cat /etc/gitlab-runner/config.toml
```

![確認修改後的 config.toml](./images/03-runner-08.png)
