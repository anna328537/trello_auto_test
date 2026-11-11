import time

import pytest
from playwright.sync_api import sync_playwright
from service.ui_service.components_service import ComponentsService
from service.ui_service.board_service import BoardService
from service.ui_service.list_service import ListService
from service.ui_service.card_service import CardService
from page_object.pages.login_page_operator import LoginService
from page_object.playwright_driver.playwright_driver import PlaywrightDriver

@pytest.fixture(scope="session")
def get_browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        yield  browser
        browser.close()

# 這裡不應該使用session，如果我用session代表我只能起一個url，應該用function
# 目前先維持 session：login_service 是 session（整次只登入一次），它依賴的 get_driver 不能比它短命，
# 改成 function 會出現 ScopeMismatch；要改 function 需連同 login_service 一起調整
@pytest.fixture(scope="session")
def get_driver(get_browser):
    driver = PlaywrightDriver(get_browser,"https://id.atlassian.com/login?application=trello--direct-signup&continue=https%3A%2F%2Ftrello.com%2Fauth%2Fatlassian%2Fcallback&anonId=49367dea-9ceb-4c31-b2cb-54e1d792c29d")
    try:
        ComponentsService(driver).register_popup_handler()
        yield driver
    finally:
        driver.close()

@pytest.fixture(scope="session")
def login_service(get_driver, get_config):
    # get_driver 是 session 共用同一個瀏覽器，登入一次後就一直是登入狀態
    # 所以登入也只做一次（scope="session"），測試裡不用再呼叫 login_service.login()
    # 否則 parametrize 的第 2 筆以後會去找已經不存在的登入頁帳號輸入框而失敗
    service = LoginService(get_driver, username=get_config.get('trello_ui', 'username'),password=get_config.get('trello_ui', 'password'))
    service.login()
    get_driver.expect_url_in_page(r".*/boards.*")
    return service

# 每個頁面都有的共用區塊（例如最上方的搜尋列）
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

@pytest.fixture
def create_board(api_board_service):
    # ===== setup =====：用 API 建立看板，把整個 model 交給測試（需要 url、board_id）
    board_name = f"test_board_{time.strftime('%Y%m%d%H%M%S')}"
    board = api_board_service.create_board_and_verify(board_name=board_name)
    yield board
    # ===== teardown =====：不論測試成功或失敗，都用 API 刪除看板，避免工作區看板數量爆滿
    api_board_service.delete_board_and_verify(board_id=board.board_id)

@pytest.fixture(scope="class")
def ui_board_name(api_board_service):
    # 給「用 UI 建立看板」的測試用（case1：TestTrelloE2E）
    # scope="class"：case1 拆成多個 testcase，同一個 class 內的步驟共用同一個看板名稱，整個 class 跑完才刪除
    # ===== setup =====：只產生看板名稱，看板本身由測試用 UI 建立
    board_name = f"test_board_UI_{time.strftime('%Y%m%d%H%M%S')}"
    yield board_name
    # ===== teardown =====：用 API 依名稱找出看板並刪除（刪除不是 case1 要測的內容，所以用 API）
    api_board_service.delete_board_by_name_and_verify(board_name=board_name)

@pytest.fixture
def create_board_by_ui(login_service, get_board_service, api_board_service):
    # 給 list、card 的 UI 測試當前置條件：用 UI 建一個暫時看板，建好後畫面會停在這個看板頁
    # 跟 create_board（用 API 建）的差別：整個測試從前置到操作都走畫面，不依賴 API
    # 每個測試各自產生看板名稱（不用 class 共用的 ui_board_name）：同一個 class 有多個測試時，每個測試都有自己的看板
    board_name = f"test_board_UI_{time.strftime('%Y%m%d%H%M%S')}"
    # ===== setup =====
    # 先回首頁再建看板：上一個測試可能讓畫面停在已刪除的看板頁，從那裡建新看板，「新增列表」輸入框不會自動打開
    get_board_service.go_to_home()
    get_board_service.create_board(board_name=board_name)
    yield board_name
    # ===== teardown =====：用 API 依名稱找出看板並刪除（刪除不是要測的內容，所以用 API）
    api_board_service.delete_board_by_name_and_verify(board_name=board_name)