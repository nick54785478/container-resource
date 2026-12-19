# OpenBao HA 叢集（3 節點 Raft + Nginx Load Balancer）

基於 Docker Compose 建置的 **OpenBao 2.6.6 高可用（HA）3 節點 Raft 叢集**，搭配 **Nginx** 作為統一入口與自動故障切換負載平衡器（`proxy_next_upstream`），當 Leader 節點異常停機時，Raft 會自動選舉新 Leader 且外部存取不中斷。

---

## 架構總覽

```mermaid
flowchart LR
    Client["Client / 瀏覽器<br/>http://localhost:8200"] --> LB["openbao-lb (Nginx :8200)<br/>proxy_next_upstream 自動切流"]
    LB --> N1["openbao-1 (:8201)<br/>openbao-node-1"]
    LB --> N2["openbao-2 (:8202)<br/>openbao-node-2 (retry_join)"]
    LB --> N3["openbao-3 (:8204)<br/>openbao-node-3 (retry_join)"]
    N1 <-->|"Raft :8201"| N2
    N1 <-->|"Raft :8201"| N3
    N2 <-->|"Raft :8201"| N3
```

## 目錄結構

```text
architecture/security/openbao/openbao-cluster/
├── docker-compose.yml
├── nginx.conf
├── run.sh
├── .gitignore
├── images/
└── README.md
```

> 初始化下載的金鑰檔案（`vault-cluster-*.json`）已列入 `.gitignore`，避免 Unseal Keys 與 Root Token 外洩至版控。

## 服務與連接埠

| 服務 / 容器名稱 | Image | 連接埠 | 角色 / 備註 |
| :--- | :--- | :--- | :--- |
| **`openbao-lb`** | `nginx:alpine` | `8200` | 統一對外入口（[http://localhost:8200/ui/](http://localhost:8200/ui/)），節點失敗時自動轉送至健康節點 |
| **`openbao-1`** | `openbao/openbao:2.6.6` | `8201` → `8200` | Raft 節點 1（`openbao-node-1`，初始 Leader） |
| **`openbao-2`** | `openbao/openbao:2.6.6` | `8202` → `8200` | Raft 節點 2（`openbao-node-2`，透過 `retry_join` 自動加入 `openbao-1`） |
| **`openbao-3`** | `openbao/openbao:2.6.6` | `8204` → `8200` | Raft 節點 3（`openbao-node-3`，透過 `retry_join` 自動加入 `openbao-1`） |

- **Nginx 負載平衡設定（[`nginx.conf`](./nginx.conf)）**：三個後端皆設定 `max_fails=1 fail_timeout=5s`，並啟用 `proxy_next_upstream error timeout invalid_header http_500 http_502 http_503 http_504` 與 `proxy_connect_timeout 2s`，確保單一節點失效時外部請求無感重試。

---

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

## 叢集初始化與解封流程

### 1. 初始化首個節點（`openbao-1`）

開啟瀏覽器前往 [http://localhost:8201/ui/](http://localhost:8201/ui/)（或透過統一入口 [http://localhost:8200/ui/](http://localhost:8200/ui/)）：

1. **建立新的 Raft 叢集**：選擇第二個選項 **Create a new Raft cluster**，點擊 **Next**。

![初始化節點 - 建立新的 Raft 叢集](./images/01-init-raft-cluster.png)

2. **設定金鑰分片**：輸入 **Key shares**（例如 `5`）與 **Key threshold**（例如 `3`），點擊 **Initialize**。

![設定 Key shares 與 Key threshold](./images/02-key-shares-threshold.png)

3. **下載並保存金鑰**：點擊 **Download keys** 下載包含 Unseal Keys 與 Initial Root Token 的 JSON 檔妥善保存。

![下載金鑰畫面 1](./images/03-download-keys-1.png)

![下載金鑰畫面 2](./images/04-download-keys-2.png)

4. **解封（Unseal）`openbao-1`**：點擊 **Continue to Unseal**，依序貼上達到 `Key threshold` 數量的 Unseal Keys。

![Unseal 金鑰畫面](./images/05-unseal-keys.png)

5. **使用 Initial Root Token 登入**：

![使用 Initial Root Token 登入](./images/06-root-token-login.png)

成功進入 OpenBao 主畫面且左側顯示 **Secrets Engines** 即代表 `openbao-1` 初始化完成：

![OpenBao 主畫面](./images/07-openbao-dashboard.png)

---

### 2. 解封 `openbao-2` 與 `openbao-3`（自動加入成為 Standby）

因為設定了 `retry_join`，`openbao-2` 與 `openbao-3` 在 `openbao-1` 解封後會自動同步叢集狀態，只需使用**同一組由 `openbao-1` 產生的 Unseal Keys** 依序解封即可：

- 前往 [http://localhost:8202/ui](http://localhost:8202/ui)（`openbao-2`）輸入 Unseal Keys 解封。
- 前往 [http://localhost:8204/ui](http://localhost:8204/ui)（`openbao-3`）輸入 Unseal Keys 解封。

成功成為 Standby 節點後畫面如下：

![Standby 節點解封完成](./images/08-standby-nodes-unsealed.png)

---

### 3. 驗證 Raft 叢集狀態（CLI）

透過 `openbao-1` 容器查詢叢集節點清單：

```bash
docker exec -e BAO_ADDR=http://127.0.0.1:8200 -e BAO_TOKEN=<YOUR_ROOT_TOKEN> openbao-1 bao operator raft list-peers
```

- **成功標準**：輸出表格列出 `openbao-node-1`（`leader`）以及 `openbao-node-2`、`openbao-node-3`（`follower` / `voter`）。

![查詢 Raft 叢集節點狀態](./images/09-raft-list-peers.png)

---

## 測試故障轉移（Failover，選用）

### 1. 查詢故障前的叢集狀態

```bash
docker exec -e BAO_ADDR=http://openbao-lb:8200 -e BAO_TOKEN=<YOUR_ROOT_TOKEN> openbao-1 bao operator raft list-peers
```

確認 `openbao-lb`、`openbao-1`、`openbao-2`、`openbao-3` 皆為 `Up`，且健康檢查回傳 `"initialized":true,"sealed":false`：

![故障前叢集狀態](./images/10-failover-before.png)

### 2. 模擬 Leader 節點故障停機

手動停止當前 Leader 容器（此處以 `openbao-1` 為例）：

```bash
docker stop openbao-1
```

### 3. 驗證統一入口服務不中斷

等待約 **3～5 秒**讓 Raft 完成重新選舉，繼續向統一入口 `http://localhost:8200` 發送健康檢查請求：

```powershell
curl.exe -i http://localhost:8200/v1/sys/health
```

![Failover 後統一入口健康檢查成功](./images/11-failover-health-check.png)

### 4. 確認新 Leader 已自動產生

改對仍在運行的 `openbao-2` 查詢 Raft 叢集狀態：

```bash
docker exec -e BAO_ADDR=http://openbao-lb:8200 -e BAO_TOKEN=<YOUR_ROOT_TOKEN> openbao-2 bao operator raft list-peers
```

- **成功標準**：`openbao-node-2` 或 `openbao-node-3` 的 State 已自動從 `follower` 升格為新的 `leader`。

![CLI 確認新 Leader 升格](./images/12-failover-new-leader-cli.png)

於叢集 UI 畫面亦可看到 Leader 已從 `openbao-1` 自動切換為 `openbao-3`：

![UI 確認新 Leader 切換為 openbao-3](./images/13-failover-new-leader-ui.png)
