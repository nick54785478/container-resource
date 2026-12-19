# OpenBao 密鑰管理環境集合

本目錄提供 **OpenBao 2.6.6**（HashiCorp Vault 開源分支）兩種部署模式的 Docker Compose 環境，可視開發測試或高可用演練需求選用：

| 部署模式 | 目錄 | 架構說明 | 適用場景 | README |
| :--- | :--- | :--- | :--- | :--- |
| **單節點版** | [`openbao/`](./openbao/) | 單一 OpenBao Raft 節點（Port `8200`）+ 外部掛載 `config/config.hcl` | 本機開發、快速驗證密鑰引擎與 API | [README.md](./openbao/README.md) |
| **高可用叢集版** | [`openbao-cluster/`](./openbao-cluster/) | 3 節點 Raft 叢集（`8201`/`8202`/`8204`）+ Nginx LB 統一入口（`8200`） | HA 叢集測試、Leader 自動選舉與 Failover 演練 | [README.md](./openbao-cluster/README.md) |

## 目錄結構

```text
architecture/security/openbao/
├── openbao/           # 單節點 Raft 部署
├── openbao-cluster/   # 3 節點 Raft HA 叢集 + Nginx Load Balancer
└── README.md
```
