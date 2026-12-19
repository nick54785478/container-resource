# OpenBao 密鑰管理服務

基於 Docker Compose 建置的 **OpenBao**（v2.6.6，HashiCorp Vault 開源分支）單節點 Raft 金鑰管理服務，提供 Web UI 與密鑰引擎管理功能。

## 目錄結構

```text
architecture/security/openbao/openbao/
├── docker-compose.yml
├── run.sh
├── config/
│   └── config.hcl
├── images/
└── README.md
```

## 服務與連接埠

| 服務 | Image | 容器名稱 | 連接埠 | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **OpenBao** | `openbao/openbao:2.6.6` | `openbao` | `8200` | Web UI（[http://localhost:8200/ui/](http://localhost:8200/ui/)）與 HTTP API |

- 儲存後端：`raft`（單節點 `openbao-node-1`，資料持久化於 `openbao-data` Volume）
- 開發模式已於 [`config/config.hcl`](./config/config.hcl) 設定 `tls_disable = 1` 與 `ui = true`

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

---

## OpenBao 初始化與密鑰設定流程

容器啟動後，開啟瀏覽器前往 OpenBao UI：[http://localhost:8200/ui/](http://localhost:8200/ui/)

### 1. 初始化節點

![初始化節點 - 建立新的 Raft 叢集](./images/01-init-raft-cluster.png)

選擇第二個選項：**Create a new Raft cluster**（建立新的 Raft 叢集），然後點擊 **Next**。

> 由於目前是全新的單節點（`openbao-node-1`）首次初始化，尚無既有的 Raft 叢集可以加入。

### 2. 設定分片並產生金鑰

![設定 Key shares 與 Key threshold](./images/02-key-shares-threshold.png)

輸入 **Key shares**（例如 `5`）與 **Key threshold**（例如 `3`），點擊 **Initialize**。

### 3. 下載金鑰

畫面顯示生成好的 **Unseal Keys** 與 **Initial Root Token**，請點擊 **Download keys** 將金鑰 JSON 檔下載妥善保存。

![下載金鑰畫面 1](./images/03-download-keys-1.png)

![下載金鑰畫面 2](./images/04-download-keys-2.png)

### 4. Unseal 金鑰

![Unseal 金鑰畫面](./images/05-unseal-keys.png)

點擊 **Continue to Unseal**，依序貼上剛才取得的 **Unseal Keys**（輸入達到 `Key threshold` 設定的數量即可完成解封）。

### 5. 使用 Initial Root Token 登入

最後使用剛才保存的 **Initial Root Token** 進行登入：

![使用 Initial Root Token 登入](./images/06-root-token-login.png)

成功進入 OpenBao 主畫面，且左側可看到 **Secrets Engines** 選單即代表初始化完成：

![OpenBao 主畫面與 Secrets Engines](./images/07-openbao-dashboard.png)

---

## 設定檔說明（`config/config.hcl`）

[`config/config.hcl`](./config/config.hcl) 掛載至容器內 `/openbao/config/config.hcl`，定義 OpenBao 的監聽介面、Raft 儲存後端與叢集位址。各參數說明如下：

| 區段 / 參數 | 設定值 | 說明 |
| :--- | :--- | :--- |
| `ui` | `true` | 啟用 OpenBao 內建 Web 管理介面（`http://localhost:8200/ui/`） |
| `disable_mlock` | `true` | 停用 `mlock` 記憶體鎖定，避免一般 Docker 容器缺少 `IPC_LOCK` 權限而無法啟動（生產環境建議於容器加入 `cap_add: [IPC_LOCK]` 並設為 `false`，防止敏感資料被 swap 至磁碟） |
| `listener "tcp"` → `address` | `"0.0.0.0:8200"` | 對外提供 HTTP API 與 Web UI 的監聽位址與埠號 |
| `listener "tcp"` → `cluster_address` | `"0.0.0.0:8201"` | Raft 叢集節點之間同步與轉發請求用的內部通訊埠號 |
| `listener "tcp"` → `tls_disable` | `1` | 停用 TLS 加密（`1` 為關閉），方便本機開發測試；**生產環境務必改為 `0` 並配置 `tls_cert_file` 與 `tls_key_file`** |
| `storage "raft"` → `path` | `"/openbao/file"` | 內建 Integrated Storage（Raft）的資料持久化目錄，對應 `docker-compose.yml` 中的 `openbao-data` Volume |
| `storage "raft"` → `node_id` | `"openbao-node-1"` | 此節點在 Raft 叢集中的唯一識別名稱（多節點部署時各節點不可重複） |
| `api_addr` | `"http://127.0.0.1:8200"` | 對外宣告的 API 存取位址，供客戶端或 HA 節點重新導向使用 |
| `cluster_addr` | `"https://127.0.0.1:8201"` | 對外宣告的節點間叢集通訊位址，供其他 Raft 節點連線加入與同步使用 |

<details>
<summary>展開查看 config/config.hcl 完整內容</summary>

```hcl
ui = true
disable_mlock = true

listener "tcp" {
  address         = "0.0.0.0:8200"
  cluster_address = "0.0.0.0:8201"
  tls_disable     = 1
}

storage "raft" {
  path    = "/openbao/file"
  node_id = "openbao-node-1"
}

api_addr     = "http://127.0.0.1:8200"
cluster_addr = "https://127.0.0.1:8201"
```

</details>
