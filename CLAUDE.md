# CLAUDE.md

Trello 自動化測試作業：pytest + requests（API）+ Playwright（UI）+ allure 報告，建立在老師設計的分層框架上。

## 工作原則（最重要）

- 一律用**繁體中文**回覆。
- **只做被要求的事**。框架規範沒有、我也沒要求的設計、結構或功能，先提出來說明，等我同意再改。說明時要分清楚「框架規範」和「Claude 自己的建議」。
- **不可修改底層框架**，要改必須先問我：
  - `core/`（RestClient）
  - `page_object/core_page/`、`page_object/playwright_driver/`
  - `common/logger.py`
- 刪除我的程式碼前要先問我。
- 我說「先不要跑測試」時，不要執行測試。
- 只有我要求時才 commit / push。

## 機密資料

- 帳號、密碼、API key、token、登入狀態（storage_state）**不可 commit、不可輸出到畫面**。
- **機密和一般設定分開放**：
  - 機密只放在機密檔（`config/token.json`，用 `get_token` fixture 讀取）或登入狀態檔（`.auth/`），不寫死在程式碼裡；新增這類檔案時要加進 `.gitignore`。
  - 一般設定（網址、board_id 等）放 `config/config.ini`，可以 commit；**不可把機密放進 config.ini**。
- commit 前要確認沒有夾帶 token 或密碼。

## 分層架構

- 每一層只呼叫「下一層」，不跨層呼叫。
- 新增功能時，每一層各自加上該層負責的部分，不把工作塞到別的層。

### API：testcase → Service → Operation → Path → RestClient（底層）

| 層 | 負責 | 不負責 |
|---|---|---|
| Path | 一個方法 = 一支 API：網址 + HTTP 方法 + 帶上認證參數。命名用「HTTP 方法_動作_對象」，例如 `get_read_board`、`post_create_board`、`put_update_board`、`del_delete_board` | 不組 payload、不轉 model、不驗證 |
| Model | 用 Pydantic 定義資料的形狀：`XxxRequest`（送出去的）、`XxxResponse`（收回來的）；欄位名稱和 API 不同時用 `Field(alias=...)` 對應 | — |
| Operation | 1. 組 headers 和 payload（用 Request model 轉成 JSON）<br>2. 呼叫 Path<br>3. 把回應轉成 Response model 回傳（多筆資料用 `TypeAdapter`）<br>4. 加上 `-> Model` 型別提示 | **不做業務驗證（不寫 assert）** |
| Service | 呼叫 Operation、用 assert 驗證結果、回傳業務值 | 不碰網址、不組 payload |
| testcase | 只呼叫 Service；資料從 yaml 來，前置與清理交給 fixture | 不直接呼叫 Operation / Path |

- Path 依資源分檔：board、list、card 各一個 py 檔，不混在同一個檔案。
- 回應沒辦法轉成 model 時（例如確認已刪除時的 404），Operation 可以另外寫一個只回傳 status code 的方法。

### UI：testcase → Service → Operator → Locator → Driver（底層）

| 層 | 負責 | 不負責 |
|---|---|---|
| Locator | 記住元素在哪，每個元素直接用 `CoreLocator(...)` 定義，不寫成函式；會隨名稱變動的，在 xpath 用 `{card_name}` 預留位置，Operator 使用時用 `dump(card_name=...)` 帶入 | 不點擊、不輸入 |
| Operator | 對「單一元素」做「一個動作」：點擊、輸入、等待、讀文字；給驗證用的 `is_xxx` 回傳 True / False | 不串流程、**不寫 assert** |
| Service | 把多個 Operator 動作串成一個業務動作、用 assert 驗證 | 不寫 xpath |
| testcase | 只呼叫 Service | 不直接呼叫 Operator |

- Locator 寫法：
  - ✅ `card = CoreLocator(name='{card_name}', xpath='//*[... "{card_name}"]')`
  - ❌ `@staticmethod def card(card_name): return CoreLocator(...)`
- Locator 優先用 `data-testid`。沒有 `data-testid`、只能用相對位置定位的，容易壞，先註解起來。
- page 之間不互相呼叫：每個 page（`*_operator_page.py`）只操作自己畫面上的元素，不 import、不呼叫其他 page 的 Locator / Operator。
- 跨畫面的流程（例如建看板 → 進看板 → 建列表 → 點開卡片）由 Service 依序呼叫各 page 的 Operator 串接。

### 共用工具（utilities/）
- `config_reader.py`：讀 config.ini（`get_config` fixture 使用）
- `yaml_reader.py`：讀測試資料 yaml（conftest 的 `build_xxx_params()` 使用）
- `allure_helper.py`：`attach_screenshot`，測試裡需要留存畫面時使用
- 需要讀設定、讀 yaml、截圖時用這幾個，不另外重寫一份。

## Service 規則

框架規範：「以業務動詞命名，`create_card_and_verify`、`full_crud_flow` 而不是 `post_create_card`」、「返回業務關心的值，例如 `card_id`，而不是整個 response」。實際寫法：

1. **方法名稱 = `動作_對象_..._and_verify`**（業務動詞開頭、`_and_verify` 結尾）
   - ✅ `create_card_and_verify`、`create_card_in_list_and_verify`、`update_board_name_and_verify`、`open_board_from_home_and_verify`
   - ❌ `post_create_card`（這是 Path 的命名）、`create_card`（只有動作，沒有驗證）
2. **讀取 / 查詢類用 `get_xxx_and_verify`**
   - ✅ `get_board_and_verify`、`get_cards_in_list_and_verify`
   - ❌ `verify_cards_in_list`、`check_xxx`
3. **動作和驗證寫在同一個方法裡**，做完動作一定會檢查結果，不拆成 `create_card()` + `verify_card()` 讓測試自己組合。
4. **只給 Service 內部用的方法用底線開頭**，例如 `_verify_board_opened`；testcase 不呼叫底線開頭的方法。
5. **回傳業務值，不回傳 response**
   - ✅ 回傳 `card_id`；後面還需要多個欄位時回傳 model
   - ❌ `return res`
6. **整段流程**可以用流程名稱命名，例如 `full_crud_flow`。
7. 每個對外方法都加 `@allure.step`（見 allure 規則）。

## allure 規則

- **testcase**：每個測試都要有 `@allure.feature`、`@allure.story`、`@allure.title`、`@allure.description`、`@allure.severity`。測試裡**不寫** `allure.step`。
  - feature 只分兩種：`Trello API Test`、`Trello UI Test`。
- **Service**：步驟寫在方法上，用 `@allure.step('…')` 裝飾器；名稱帶入參數，例如 `'UI 建立看板 {board_name}'`；名稱前加 `API` / `UI`。
- 需要留存畫面時，在測試裡用 `attach_screenshot` 截圖。
- 失敗截圖、產生報告已經由 `testcase/conftest.py` 的 hook 自動處理，測試裡不另外寫。
- `pytest.ini` **不加** `--clean-alluredir`，要保留歷次結果。

## 測試寫法

- CRUD 測試一律寫成一支 `test_xxx_full_crud_flow`，不另外拆成單獨的建立、更新測試。
- **UI 測試：這個測項主測用 UI，前置作業則用 API。**
  - 主測 = 這個測項真正要驗證的操作，一定用 UI 點擊。
  - 前置作業 = 主測之前要先準備好的資料（例如看板、列表、卡片），用 API 建立；清理（teardown）也用 API。
  - 例如「卡片加標籤」：建看板、建列表、建卡片用 API；點開卡片加標籤用 UI。
  - 用 API 建好資料後，要用網址打開頁面（或重新整理），UI 才看得到 API 建的資料。
  - 例外：**主測要測的動作，不能用 API 代替**。如果這個測項要測的就是「建立某個資料」，那這個資料就要用 UI 建。
    - 例如「卡片加標籤」要測的是加標籤，看板只是前置作業 → 看板用 API 建。
    - 例如「看板 CRUD」要測的就是建立看板 → 看板一定要用 UI 建，用 API 建等於沒測到。
  - 另外保留少量從頭到尾都用 UI 操作的 E2E 流程（登入 → 建看板 → 建列表 → 建卡片），確認真實使用者的完整操作串得起來。
- 每個測試不依賴其他測試，可以單獨執行（E2E 這種刻意依序執行的多步驟流程除外）。
- 測試建立的資料名稱要唯一（加上「時間 + uuid 前 8 碼」），避免依名稱刪除時刪到別的資料。
- 故意失敗的測試（例如 `test_add_card_checklist`）不要修正。

## fixture 放置位置

- **前置作業（set up）和清理（teardown）寫在 conftest.py 的 fixture 裡**，不寫在測試本體，也不寫進 Service（例如不在 ui_service 裡呼叫 api_service 建資料）。測試本體只寫主測。
- **誰用就放在誰旁邊**：只有某類測試用的 fixture，放在最靠近它的資料夾的 conftest.py。
- API、UI 都要用的才放最上層 `testcase/conftest.py`。
- fixture 有建立資料的，要在 `yield` 之後用 API 刪除（teardown），不留下測試資料。

## 測試資料

- 測試資料放在 yaml，不寫死在測試裡；yaml 裡一筆資料 = 跑一次測試。
- 測試參數由該測試資料夾的 conftest.py 帶入，測試檔不寫 `@pytest.mark.parametrize`：
  1. conftest 讀 yaml，用 `build_xxx_params()` 函式整理成 `pytest.param` 清單
  2. 在 `PARAMS` 對照表登記「測試名稱 → (參數名稱, `build_xxx_params()`)」
  3. 由 conftest 的 `pytest_generate_tests` 依測試名稱帶入
  - 新增要帶參數的測試時，記得到 `PARAMS` 登記，否則測試會因為找不到參數而報錯。
  - 函式命名：`build_` + 測試主題 + `_params`，主題要看得出是哪份資料，跟 yaml 的 key 對應。
  - ✅ `build_board_crud_params()`（對應 `api_board_crud_cases`）、`build_card_label_params()`（對應 `ui_card_label_cases`）
  - ❌ `build_crud_params()`（看不出是哪份資料）、`card_params()`（沒有動詞，像變數）、`get_xxx_params()`（跟 Service 的 `get_xxx` 混淆）
- 讀 yaml、把資料整理成測試參數的程式碼，放在該測試資料夾的 conftest.py（例如 `test_flow/` 的放 `test_flow/conftest.py`、`list/` 的放 `list/conftest.py`），不寫在測試檔裡。
- 網址等環境設定放在 `config/config.ini`，並包成 fixture 提供（fixture 裡用 `get_config` 讀取）；不寫死在程式碼裡，也不在 conftest 最上方寫成常數。
  - ✅ `def login_url(get_config): return get_config.get('trello_ui', 'login_url')`
  - ❌ `LOGIN_URL = "https://..."`
- API 的資料放 `api_test_case.yaml`、key 以 `api_` 開頭；UI 的放 `ui_test_case.yaml`、key 以 `ui_` 開頭。不另外開新的 yaml 檔。
- 每個 key 上方用註解寫「給哪個測試用、一筆代表什麼」。
- 測試建立的看板、列表、卡片名稱以 `test_` 開頭，方便辨識和清理。

## 執行

- 改完程式後，只跑受影響的測試確認，不要每次都跑全部。
