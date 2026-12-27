# 應用程式（AP）介接 Redis Sentinel 連線指南

本文件說明後端應用程式（AP）如何正確連線至 Redis Sentinel 架構、為何不需要額外架設 Nginx，以及本機 Docker Compose 與 Kubernetes（K8s）環境下的配置重點。

---

## 1. 核心原理：總機模式（Service Discovery），而非反向代理

AP **不應寫死連線單一 Redis 節點的 `6379` 埠**，而是透過 Redis Client 驅動（如 Spring Boot Lettuce / Jedis、`ioredis`、`redis-py`）開啟 **Sentinel 模式**，設定 **Sentinel 節點清單（`26379`）＋ Master 名稱（`mymaster`）**。

Sentinel **不是反向代理**（實際資料流量不經過 Sentinel），而是扮演「總機／指路人」角色：

```mermaid
sequenceDiagram
    participant AP as 應用程式 (Redis Client)
    participant S as Sentinel (:26379)
    participant M1 as Redis Master 1 (:6379)
    participant M2 as Redis Master 2 (:6379)

    AP->>S: 1. 詢問 mymaster 目前位址
    S-->>AP: 2. 回傳 redis-master:6379
    AP->>M1: 3. 直連 Master 執行讀寫（流量不經 Sentinel）
    Note over M1,S: 若 Master 1 故障，Sentinel 自動選舉 Master 2
    S-->>AP: 4. 推播 +switch-master 事件（新主為 Master 2）
    AP->>M2: 5. Client 驅動自動無縫切換至新 Master
```

### 為什麼不需要（也不建議）使用 Nginx？
- 一般 Nginx（TCP Stream Proxy）只檢查埠號是否存活，**無法辨別節點角色是可寫的 `master` 還是唯讀的 `replica`**；一旦將寫入請求轉發給 Replica，Redis 會直接報錯：`READONLY You can't write against a read only replica.`。
- 透過 Client 原生 Sentinel 模式，找主節點、監聽故障與自動輪換全部由 **Sentinel + Client 驅動**完成，業務程式碼無須關心主從切換。

---

## 2. Docker Compose 環境介接方式

### 情況 A：AP 也在同一個 Docker 網路內（推薦）

將 AP 容器加入本環境的 `redis-net`，即可直接解析容器名稱與內部 Port `26379` / `6379`：

```yaml
# Spring Boot (application.yml)
spring:
  data:
    redis:
      password: redis123
      sentinel:
        master: mymaster
        nodes:
          - redis-sentinel-1:26379
          - redis-sentinel-2:26379
          - redis-sentinel-3:26379
```

### 情況 B：AP 跑在 Windows 本機 IDE（Docker 外部）

本專案 [`sentinel.conf`](../sentinel.conf) 設定了 `sentinel announce-hostnames yes`，Sentinel 回覆給 Client 的位址是容器內部的 `redis-master:6379` 或 `redis-replica-1:6379`。

- 本機 Windows 無法直接解析 Docker 容器名稱，且對外映射埠為 `6379` / `6380` / `6381`。
- **建議作法**：
  1. 本機一般功能開發可先使用單節點 [`nosql/redis/redis/`](../../redis/README.md)。
  2. 需端到端測試 Sentinel Failover 時，將 AP 容器化並加入 `redis-net`；或為三個 Redis 節點分別設定 `--replica-announce-ip 127.0.0.1` 與對應的 `--replica-announce-port 6379 / 6380 / 6381`（注意此調整會使容器間互連改需走 `host.docker.internal`）。

### AP 連線是否需要修改 `sentinel.conf`？

**不需要。** [`sentinel.conf`](../sentinel.conf) 是給 Redis Sentinel 容器自身使用的設定檔，裡面已經配好監控目標與網路參數；AP 端只需要在自己的設定檔（例如 `application.yml`）中**對齊**以下三個既有欄位即可：

| AP 設定欄位（例：`application.yml`） | 要填的值 | 對應 `sentinel.conf` 設定 |
| :--- | :--- | :--- |
| `sentinel.master` | `mymaster` | `sentinel monitor mymaster redis-master 6379 2` |
| `sentinel.nodes` | `redis-sentinel-1:26379` 等 | `port 26379` |
| `redis.password` | `redis123` | `sentinel auth-pass mymaster redis123` |

> 只有在要變更 Master 群組名稱、調整故障判定秒數（`down-after-milliseconds`）或為 Sentinel 本身加上密碼（`requirepass`）時，才需要修改 `sentinel.conf`。

---

## 3. Kubernetes（K8s）容器環境介接方式

在 K8s 叢集內所有 Pod 位於同一個扁平網路，AP Pod 可直接透過固定 Pod DNS 與標準 `6379` / `26379` 埠互通，**不存在本機 Docker 的內外網 Port 映射問題，同樣不需要 Nginx**。

### K8s 標準架構
- **Redis 節點**：以 **StatefulSet** + **Headless Service（`clusterIP: None`）** 部署，提供固定 Pod DNS（例如 `redis-node-0.redis-headless.default.svc.cluster.local:6379`）。
- **Sentinel 節點**：透過 StatefulSet Pod DNS 或單一 **ClusterIP Service**（Port `26379`）提供服務發現。

### Spring Boot 於 K8s 內的連線範例

```yaml
spring:
  data:
    redis:
      password: ${REDIS_PASSWORD}
      sentinel:
        master: mymaster
        nodes:
          # 推薦：列出所有 Sentinel Pod 固定 DNS
          - redis-node-0.redis-headless.default.svc.cluster.local:26379
          - redis-node-1.redis-headless.default.svc.cluster.local:26379
          - redis-node-2.redis-headless.default.svc.cluster.local:26379
          # 或簡化為單一 Sentinel ClusterIP Service：
          # - redis-sentinel.default.svc.cluster.local:26379
```

### K8s 實務上線建議
1. **宣告固定 FQDN**：因 Pod 重建後 IP 會變動，務必搭配 `--replica-announce-ip <pod-fqdn>` 與 `sentinel resolve-hostnames yes` / `sentinel announce-hostnames yes`。
2. **使用成熟部署方案**：正式環境建議直接採用 **Bitnami Redis Helm Chart**（`architecture=replication` + `sentinel.enabled=true`）或 **Redis Operator**，自動處理 Headless Service、角色判別與重啟防搶主。
