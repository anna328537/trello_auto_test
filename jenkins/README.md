# 在自己的電腦上用 Docker 跑 Jenkins

以下指令都在 Windows PowerShell 執行。

## 1. 啟動 Jenkins

先打開 Docker Desktop，等它顯示正在執行，再輸入：

```powershell
cd $HOME\trello_auto_test
git pull
docker build -t trello-jenkins .\jenkins
docker run -d --name jenkins -p 127.0.0.1:8080:8080 -v jenkins_home:/var/jenkins_home trello-jenkins
```

- `docker build`：照 `Dockerfile` 做出一份裝好 Jenkins、Python、Allure 的映像檔（安裝包），第一次會比較久
- `docker run`：用映像檔啟動 Jenkins
- `127.0.0.1:8080`：只有這台電腦連得到
- `jenkins_home`：Docker 自己管理的儲存空間，設定和紀錄都放這裡，不會用到 Windows 的資料夾路徑

## 2. 第一次設定

1. 瀏覽器打開 <http://localhost:8080>，第一次啟動要等一下才會出現畫面
2. 取得一次性密碼，貼到網頁上：

   ```powershell
   docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
   ```

3. 選 **Install suggested plugins**（安裝建議的外掛）
4. 建立自己的管理員帳號，一路按到完成

## 3. 存入 Trello key 和 token

**Manage Jenkins → Credentials → System → Global credentials → Add Credentials**，新增兩筆：

| Kind | ID | Secret |
|---|---|---|
| Secret text | `TRELLO_API_KEY` | Trello API key |
| Secret text | `TRELLO_TOKEN` | Trello token |

ID 要一模一樣，`Jenkinsfile` 會用這個名稱去找。

## 4. 設定 Allure 報告

讓報告可以直接在 Jenkins 頁面打開，只要設定一次。

1. 打開 <http://localhost:8080/manage/pluginManager/available>，搜尋 `Allure`，勾選後按 **Install**，等它顯示成功
2. 打開 <http://localhost:8080/manage/configureTools/>，找到 **Allure 安裝**，按 **新增Allure**（英文介面是 Add Allure）
3. 設定這三項：
   - 名稱（Name）：`allure`，全小寫，`Jenkinsfile` 會用這個名稱去找
   - 自動安裝（Install automatically）：取消勾選
   - 安裝目錄（Home）：`/opt/allure`，`Dockerfile` 已經把 Allure 裝在這裡，不用再下載
4. 按 **Save**

## 5. 建立 job

1. 首頁按 **New Item**，名稱填 `trello-api-tests`，選 **Pipeline**，按 **OK**
2. 在 **Pipeline** 區塊填：
   - Definition：**Pipeline script from SCM**
   - SCM：**Git**
   - Repository URL：`https://github.com/anna328537/trello_auto_test.git`
   - Branch Specifier：`*/main`
   - Script Path：`Jenkinsfile`
3. 按 **Save**，再按 **Build Now**

## 6. 看結果

點進左邊的執行編號（例如 `#1`）：

- **Console Output**：完整的執行過程，失敗時先看這裡
- **Test Result**：每個測試通過或失敗
- **Allure Report**：直接打開 Allure 報告

跑過兩次以上，報告首頁的 **Trend** 會出現趨勢圖，可以比較每次通過和失敗的數量。

## 常用指令

```powershell
docker stop jenkins      # 停止，設定會保留
docker start jenkins     # 再次啟動
docker logs jenkins      # Jenkins 打不開時，看它的紀錄
```

不要和 GitHub Actions 同時跑：兩邊用同一個 Trello 帳號，會互相刪到測試卡片。
