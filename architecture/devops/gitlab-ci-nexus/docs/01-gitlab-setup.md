# 01. GitLab 初始化與 Root 密碼管理

GitLab 首次啟動時會自動生成一組隨機初始密碼（存放在容器內的 `/etc/gitlab/initial_root_password`，該檔案會在 **24 小時後自動刪除**），預設管理員帳號為 `root`。

---

## 1. 取得初始密碼並登入

1. 確認 `infra-gitlab` 啟動完成（CPU 負載降回正常）後，於終端機執行：

```bash
docker exec -it infra-gitlab grep 'Password:' /etc/gitlab/initial_root_password
```

2. 開啟瀏覽器前往 [http://localhost:8888](http://localhost:8888)：
   - **Username or primary email**：`root`
   - **Password**：貼上剛才查詢到的初始密碼並點擊 **Sign in**。

3. **立即修改密碼（建議）**：
   - 點擊左上角頭像 → **Edit profile** → 左側選單 **Password**。
   - 輸入目前初始密碼與自訂新密碼後儲存，避免 24 小時後初始密碼檔自動清除。

---

## 2. 若 `initial_root_password` 已不存在（透過 Rails Console 重設）

若執行 `grep` 時出現找不到檔案的訊息（表示已滿 24 小時自動刪除，或容器仍在初始化中）：

![initial_root_password 不存在](./images/01-gitlab-password-missing.png)

可直接透過 GitLab Rails Console 重設 `root` 密碼：

1. 進入 GitLab Rails Console（載入 Ruby 環境約需 15～30 秒）：

```bash
docker exec -it infra-gitlab gitlab-rails console -e production
```

![進入 GitLab Rails Console](./images/01-gitlab-rails-console.png)

2. 於 `irb(main):001:0>` 後方依序輸入以下三行指令（密碼需至少 8 個字元且不可過於簡單）：

```ruby
user = User.find_by(username: 'root')
user.password = 'YourStrongPassword2026!'
user.save!
```

> **注意**：若出現 `Validation failed: Password must not contain commonly used combinations of words and letters`，代表密碼強度不足，請更換較複雜的密碼再執行 `user.save!`。

出現 `=> true` 即代表密碼重設成功：

![重設密碼成功](./images/01-gitlab-password-reset-ok.png)
