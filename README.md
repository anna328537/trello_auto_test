# Trello 自動化測試專案

[![API Tests](https://github.com/anna328537/trello_auto_test/actions/workflows/api-tests.yml/badge.svg?branch=main)](https://github.com/anna328537/trello_auto_test/actions/workflows/api-tests.yml)

以 **Trello** 為測試對象，同時涵蓋 **API 測試**與 **UI 測試**的自動化測試專案。
採用分層架構設計，測試資料與程式分離，並以 Allure 產生測試報告。

## 技術

| 用途 | 工具 |
|---|---|
| 程式語言 | Python 3 |
| 測試框架 | pytest |
| API 測試 | requests、Pydantic（回應資料轉成 model 驗證） |
| UI 測試 | Playwright |
| 測試資料 | YAML |
| 測試報告 | Allure |

## 測試範圍

共 15 個測試案例：API 4 個、UI 11 個。

### API 測試

| 測試 | 內容 |
|---|---|
| 看板 CRUD | 建立 → 讀取 → 修改 → 刪除，刪除後再查一次確認回傳 404 |
| 列表 CRUD | 建立 → 讀取 → 修改 → 封存（Trello 的列表不能刪除），封存後確認看板上已找不到 |
| 卡片 CRUD | 建立 → 讀取 → 修改 → 刪除（2 組資料） |

### UI 測試

| 測試 | 內容 |
|---|---|
| 看板 CRUD | 用 UI 建立、讀取、修改看板 |
| 列表 CRUD | 用 UI 建立、讀取、修改列表 |
| 卡片 CRUD | 用 UI 建立、讀取、修改、刪除卡片，最後重新整理頁面確認已刪除 |
| 卡片功能 | 新增標籤、設定期限、新增待辦清單 |
| 導覽列 | 搜尋看板、點 Trello 圖示回到首頁 |
| E2E 流程 | 登入 → 建看板 → 建列表 → 建卡片 → 新增描述，全程 UI 操作 |

> 「新增待辦清單」的定位是**刻意寫錯**的，用來示範測試失敗時 Allure 報告如何呈現（失敗步驟、自動截圖）。

## 架構設計

每一層只呼叫下一層，職責分開，網站改版時只需要修改對應的那一層。

### API：testcase → Service → Operation → Path → RestClient

| 層 | 位置 | 負責 |
|---|---|---|
| Path | `api_object/api/` | 一個方法對應一支 API（網址、HTTP 方法），依資源分成 board / list / card |
| Model | `api_object/model/` | 用 Pydantic 定義請求與回應的資料格式 |
| Operation | `api_object/operation/` | 組 payload、呼叫 Path、把回應轉成 model |
| Service | `service/api_service/` | 業務動作 + 驗證，例如 `create_board_and_verify` |
| RestClient | `core/` | 共用的 HTTP 請求與 log |

### UI：testcase → Service → Operator → Locator → Driver

| 層 | 位置 | 負責 |
|---|---|---|
| Locator | `page_object/pages/` | 元素定位，優先使用 `data-testid` |
| Operator | `page_object/pages/` | 對單一元素做單一動作（點擊、輸入、等待） |
| Service | `service/ui_service/` | 串起多個操作成為業務動作 + 驗證 |
| Driver | `page_object/playwright_driver/` | 包裝 Playwright 的共用操作 |

### 專案結構

```
├── api_object/          API 的 Path、Operation、Model
├── page_object/         UI 的 Locator、Operator、Driver
├── service/             API / UI 的 Service（業務動作 + 驗證）
├── core/                RestClient
├── common/              logger
├── testcase/
│   ├── conftest.py      共用 fixture、失敗截圖、自動產生報告
│   ├── api_test/        API 測試
│   └── ui_test/         UI 測試
├── utilities/
│   └── test_data/       測試資料（api_test_case.yaml、ui_test_case.yaml）
├── config/
│   ├── config.ini       一般設定（網址、ID）
│   └── token.json       機密（不進版控，需自行建立）
└── pytest.ini
```

## 設計重點

- **UI 測試的前置作業用 API 建立**：只有測項真正要驗證的操作才用 UI 點擊，看板、列表、卡片等前置資料用 API 建立、測完用 API 刪除。縮短執行時間，也減少與主測無關的失敗。另外保留一條全程 UI 的 E2E 流程，確認完整操作串得起來。
- **只登入一次**：用 Playwright 的 `storage_state` 在整次執行開始時登入一次並保存登入狀態，之後每個測試開新的分頁直接套用，不必重複登入；每個測試仍是獨立的分頁，互不影響。執行結束後刪除登入狀態檔。
- **資料驅動**：測試資料放在 YAML，由各資料夾的 `conftest.py` 透過 `pytest_generate_tests` 帶入，yaml 裡一筆資料就是跑一次測試，新增案例不用改程式。
- **測試互相獨立、不留下資料**：每個測試建立的資料名稱加上「時間 + uuid」確保唯一，並在 fixture 的 teardown 刪除；即使測試中途失敗也會清理。
- **報告**：Allure 步驟寫在 Service 層（`@allure.step`），同一個動作在不同測試中顯示的步驟名稱一致；測試失敗時自動截圖附在報告上，執行結束後自動產生報告。
- **機密與設定分開**：API key、token、帳號密碼放在不進版控的 `config/token.json`，一般設定放 `config/config.ini`。

## 環境安裝

```bash
# 1. 建立虛擬環境並安裝套件
python -m venv .venv
.venv\Scripts\activate          # macOS / Linux：source .venv/bin/activate
pip install -r requirements.txt

# 2. 安裝 Playwright 的瀏覽器
playwright install chromium

# 3.（選用）安裝 Allure CLI，用來產生 HTML 報告
#    Windows：scoop install allure　　macOS：brew install allure
```

## 設定

### 1. 建立 `config/token.json`（機密，不進版控）

```json
{
  "trello":    { "api_key": "你的 Trello API key", "token": "你的 Trello token" },
  "trello_ui": { "username": "Trello 登入帳號", "password": "Trello 登入密碼" }
}
```

API key 與 token 可在 Trello 的 Power-Up 管理頁面申請。

### 2. 修改 `config/config.ini`

`board_id`、`list_id` 等是測試帳號上既有的資料 ID，請換成自己帳號的值。

### 3. 修改測試資料中的固定看板

導覽列的搜尋、回到首頁測試會使用一個事先建立的看板，名稱設定在 `utilities/test_data/trello/ui_test_case.yaml`，請改成自己帳號上的看板名稱。

## 執行

```bash
pytest                          # 全部測試
pytest testcase/api_test        # 只跑 API 測試
pytest testcase/ui_test         # 只跑 UI 測試
pytest testcase/ui_test/card    # 只跑卡片的 UI 測試
```

## 測試報告

測試結果存放在 `allure-results/`。有安裝 Allure CLI 時，執行結束會自動產生報告：

```
allure-report/index.html
```

也可以手動開啟：

```bash
allure serve allure-results
```

報告的 **Behaviors** 頁面依「API / UI → 功能」分類，每個測試可以看到 Service 層的步驟、截圖；失敗的測試會附上失敗當下的畫面。

## 已知限制

- 看板與列表的 UI「刪除 / 封存」按鈕沒有 `data-testid`，只能用相對位置定位，容易因網站改版失效，目前先註解，改由 fixture 用 API 清理。
- UI 測試以繁體中文介面撰寫，部分驗證文字（例如期限日期格式）會隨介面語言改變。
