import time
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright
from service.ui_service.components_service import ComponentsService
from service.ui_service.board_service import BoardService
from service.ui_service.list_service import ListService
from service.ui_service.card_service import CardService
from service.ui_service.login_service import LoginService
from page_object.playwright_driver.playwright_driver import PlaywrightDriver

@pytest.fixture(scope="session")
def get_browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        yield  browser
        browser.close()

# 網址屬於環境設定，放在 config/config.ini 的 [trello_ui]，用 fixture 提供
@pytest.fixture(scope="session")
def login_url(get_config):
    return get_config.get('trello_ui', 'login_url')


@pytest.fixture(scope="session")
def home_url(get_config):
    # 登入後會自動導向首頁 /u/使用者/boards
    return get_config.get('trello_ui', 'home_url')


@pytest.fixture(scope="session")
def auth_state_path():
    """定義 Playwright storage_state.json 的儲存路徑"""
    # 登入狀態（cookies、localStorage）存放的位置；內容等同登入憑證，.auth/ 已加進 .gitignore，不可 commit
    return Path(".auth/storage_state.json")


@pytest.fixture(scope="session")
def logged_in_storage_state(get_browser, get_config, login_url, auth_state_path):
    # ===== 用 Playwright 的 storage_state 讓「登入」只做一次 =====
    # 1. 整次執行（session）一開始，開一個暫時的瀏覽器分頁用 UI 登入一次
    # 2. 登入成功後，把這個分頁的 cookies、localStorage 存成檔案（storage_state）
    # 3. 之後每個測試的 get_driver 開新分頁時套用這個檔案，一打開就是登入狀態，不用每次花 5～10 秒登入
    # 每次執行 pytest 都重新登入、重新存檔：登入狀態會過期，不重複使用上一次的檔案
    driver = PlaywrightDriver(get_browser, login_url)
    try:
        LoginService(driver, username=get_config.get('trello_ui', 'username'),
                     password=get_config.get('trello_ui', 'password')).login()
        driver.expect_url_in_page(r".*/boards.*")
        # 先關掉「功能介紹」彈窗再存檔：關掉的狀態會一起存進 storage_state，之後每個測試的分頁都不會再跳出來
        ComponentsService(driver).dismiss_feature_spotlight_once()
        auth_state_path.parent.mkdir(parents=True, exist_ok=True)
        driver.context.storage_state(path=str(auth_state_path))
    finally:
        # 登入用的暫時分頁存完就關掉，測試不會用到它
        driver.close()
    yield str(auth_state_path)
    # ===== teardown =====：整次執行結束就刪掉登入狀態檔，不讓登入憑證留在電腦上
    auth_state_path.unlink(missing_ok=True)


# 老師的建議：get_driver 不應該用 session（session 代表整次只能起一個頁面，測試會互相影響），應該用 function
# 用了 storage_state 之後，每個測試開新分頁也不用重新登入，所以改成 function：
#   - 每個測試都有自己全新的分頁，從首頁開始，不會被上一個測試停留的畫面（例如已刪除的看板頁、沒關的卡片視窗）影響
#   - 測試結束就關掉自己的分頁（driver.close() 關的是這個測試的 browser context）
@pytest.fixture
def get_driver(request, get_browser, home_url, logged_in_storage_state):
    driver = PlaywrightDriver(get_browser, home_url, storage_state=logged_in_storage_state)
    # 把 driver 掛在這個測試（request.node）身上，測試失敗時，
    # 最上層 conftest 的 pytest_runtest_makereport 才拿得到 driver 自動截圖
    request.node._driver_for_screenshot = driver
    try:
        ComponentsService(driver).register_popup_handler()
        yield driver
    finally:
        driver.close()


@pytest.fixture
def logged_in(get_driver):
    # setup：確認這個測試的分頁已經是登入狀態（在首頁 /u/使用者/boards），再把 driver 交給測試
    # 登入本身由 logged_in_storage_state 在 session 開始時做一次；這裡只負責確認，所以很快
    # 不做 teardown：get_driver 已經負責關閉分頁
    get_driver.expect_url_in_page(r".*/u/.*/boards.*")
    return get_driver

@pytest.fixture
def get_components_service(get_driver):
    return ComponentsService(get_driver)

# 看板、列表、卡片各自一個 Service，測試要用哪個就在參數寫哪個 fixture
@pytest.fixture
def get_board_service(get_driver):
    return BoardService(get_driver)

@pytest.fixture
def get_list_service(get_driver):
    return ListService(get_driver)

@pytest.fixture
def get_card_service(get_driver):
    return CardService(get_driver)

# ===== 產生唯一的看板名稱 =====
# 原本只用「時間到秒」當名稱，同一秒建兩個看板就會同名（例如之後平行執行時），
# 依名稱刪除的 teardown 會把別的測試的看板一起刪掉；所以在時間後面再加 uuid 的前 8 碼，保證不會重複
# 格式：前綴_年月日時分秒_8碼亂數，例如 test_board_UI_20261111203015_3f9a1c2b
#   - 保留時間：在 Trello 上看得出是什麼時候建的
#   - 保留前綴（test_board_、test_board_UI_）：清理殘留看板時可以依前綴找
def unique_board_name(prefix):
    return f"{prefix}_{time.strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}"


@pytest.fixture
def create_board(api_board_service):
    # ===== setup =====：用 API 建立看板，把整個 model 交給測試（需要 url、board_id）
    board_name = unique_board_name("test_board")
    board = api_board_service.create_board_and_verify(board_name=board_name)
    yield board
    # ===== teardown =====：不論測試成功或失敗，都用 API 刪除看板，避免工作區看板數量爆滿
    api_board_service.delete_board_and_verify(board_id=board.board_id)

@pytest.fixture(scope="class")
def ui_board_name(api_board_service):
    # 給「用 UI 建立看板」的測試用（case1：TestTrelloE2E）
    # scope="class"：case1 拆成多個 testcase，同一個 class 內的步驟共用同一個看板名稱，整個 class 跑完才刪除
    # ===== setup =====：只產生看板名稱，看板本身由測試用 UI 建立
    board_name = unique_board_name("test_board_UI")
    yield board_name
    # ===== teardown =====：用 API 依名稱找出看板並刪除（刪除不是 case1 要測的內容，所以用 API）
    api_board_service.delete_board_by_name_and_verify(board_name=board_name)

@pytest.fixture
def board_crud_names(api_board_service):
    # 給看板 CRUD 測試用：產生「原本的名稱」和「改名後的名稱」，看板本身由測試用 UI 建立、改名、刪除
    # 改名後的名稱 = 原本名稱 + _updated，一樣是唯一的
    board_name = unique_board_name("test_board_UI")
    new_board_name = f"{board_name}_updated"
    yield board_name, new_board_name
    # ===== teardown =====：用 API 刪除看板（UI 的 Delete 步驟定位容易壞，目前先註解，所以由這裡負責刪除）
    # 看板名稱可能是改名前（Update 之前就失敗）或改名後，所以兩個名稱都用 API 找一次並刪除；找不到就不刪
    for name in (board_name, new_board_name):
        api_board_service.delete_board_by_name_and_verify(board_name=name)

@pytest.fixture
def ui_temp_board(logged_in, get_board_service, api_board_service):
    # 給 list、card 的 UI 測試當前置條件：建一個暫時看板，建好後畫面會停在這個看板頁
    # 前置條件用 API 建、被測的步驟才用 UI（業界常見做法，也是老師的建議）：
    #   - list、card 測試要測的不是「建立看板」，用 UI 點一輪建看板只會拖慢時間、多一個容易失敗的地方
    #   - 「用 UI 建立看板」已經由 test_board_full_crud_flow、E2E 流程（test_full_flow_new.py）負責測
    # 每個測試各自產生看板名稱：同一個 class 有多個測試時，每個測試都有自己的看板
    board_name = unique_board_name("test_board_UI")
    # ===== setup =====
    # default_lists=False：跟用 UI 建立的新看板一樣是空的，不要 Trello 自動建立的「待辦/進行中/完成」三個列表
    board = api_board_service.create_board_and_verify(board_name=board_name, default_lists=False)
    try:
        # API 建好看板後，瀏覽器不會自己跳過去：用 API 回傳的看板網址直接打開
        get_board_service.open_board_by_url_and_verify(board_url=board.url, board_name=board_name)
    except Exception:
        # 打開看板失敗時 yield 之後的 teardown 不會執行，這裡先刪掉看板，避免留下測試資料
        api_board_service.delete_board_and_verify(board_id=board.board_id)
        raise
    # 回傳整個看板 model（board_id、name、url）：卡片測試的 ui_temp_card 要用 board_id 建列表、用 url 重新打開看板
    yield board
    # ===== teardown =====：用 API 刪除看板（刪除不是要測的內容，所以用 API）
    api_board_service.delete_board_and_verify(board_id=board.board_id)