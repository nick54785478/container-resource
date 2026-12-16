# ☁️ Airflow 整合與排程自動化紀錄文件

這份文件記錄了如何將 Apache Airflow 導入現有架構，並透過 DockerOperator 解決在容器內呼叫宿主機 Java 專案的問題。

---

## 🏗️ 挑戰與架構設計

**面臨挑戰**：
Airflow 運行於 Python 的 Docker 容器中，但我們的 `spark-recommender` (ALS 大數據推薦專案) 是一個在宿主機 (Host) 上的 Java/Maven 專案，Airflow 無法直接執行它。

**解決方案 (Cloud-Native Approach)**：
我們不把 Java/Maven 安裝進 Airflow 容器內，而是**將宿主機的 Docker Socket (`docker.sock`) 掛載給 Airflow**。
當 Airflow 排程時間到時，利用 **`DockerOperator`** 指揮宿主機動態生成一個臨時的 Maven 容器去執行 Spark Job，執行完畢後隨即銷毀。

---

## 🛠️ 實作細節

### 1. 賦予 Airflow 操作 Docker 的權限
在 `docker-compose.yml` 中，將 `/var/run/docker.sock` 掛載進所有的 Airflow 容器中：
```yaml
x-airflow-common: &airflow-common
  image: apache/airflow:2.9.2
  volumes:
    - /var/run/docker.sock:/var/run/docker.sock # 關鍵掛載
    - ./airflow/dags:/opt/airflow/dags
```

### 2. DAG 腳本撰寫 (DockerOperator)
撰寫了 `recommendation_dag.py`，配置如下特點：
- **映像檔**：使用 `maven:3.9.6-eclipse-temurin-17` 提供乾淨的執行環境。
- **網路互通**：指定 `network_mode='ecommerce_ecommerce-network'`，讓臨時的 Maven 容器能夠解析 `ecommerce-minio` 與 `ecommerce-redis`。
- **專案掛載**：利用 `Mount` 將宿主機的原始碼 `D:/桌面/MonoRepository/e-commerce-platform/spark-recommender` 綁定進臨時容器。
- **自動清理**：設定 `auto_remove='force'`，任務結束後不留垃圾。

---

## 🔍 常見問題與除錯 (Troubleshooting)

### Q: 為什麼剛寫好的 DAG 腳本，在 Airflow Web UI 上看不到？
> [!NOTE]
> **發生原因**：
> Airflow 的 **Scheduler (任務調度器)** 為了節省系統 I/O 資源，預設每 **5 分鐘 (`dag_dir_list_interval`)** 才會完整掃描一次 `dags/` 資料夾尋找新檔案。如果您剛新增腳本，直接打開網頁通常會顯示 `No results`。

> [!TIP]
> **解決方案**：
> 1. **自然等待**：給它泡杯咖啡的時間，最多 5 分鐘後重新整理就會自動出現。
> 2. **手動強制掃描 (推薦測試時使用)**：直接重新啟動 Scheduler 容器，它在啟動時會立刻執行一次全掃描：
>    ```powershell
>    docker restart ecommerce-airflow-scheduler
>    ```

### Q: IDE 顯示找不到 airflow 或 docker 模組？
> [!NOTE]
> 這是正常現象。因為 DAG 腳本是在 Airflow 容器內執行的，您的 Windows 本機並沒有安裝這些 Python 套件，所以編輯器會顯示紅線警告，請直接忽略即可。
