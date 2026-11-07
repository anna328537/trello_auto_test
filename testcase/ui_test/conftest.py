import time

import pytest
from playwright.sync_api import sync_playwright
from service.ui_service.components_service import ComponentsService
from service.ui_service.board_operator_service import BoardOperatorService
from page_object.pages.login_page_operator import LoginService
from page_object.playwright_driver.playwright_driver import PlaywrightDriver

@pytest.fixture(scope="session")
def get_browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        yield  browser
        browser.close()

# 這裡不應該使用session，如果我用session代表我只能起一個url，應該用function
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

@pytest.fixture
def get_board_service(get_board_operator_service):
    # 原本的 BoardService 已刪除，UI 建立看板改寫在 BoardOperatorService.create_board
    # 跟 get_list_service、get_card_service 一樣，回傳同一個 BoardOperatorService
    return get_board_operator_service

@pytest.fixture
def get_board_operator_service(get_driver):
    return BoardOperatorService(get_driver)

@pytest.fixture
def get_list_service(get_board_operator_service):
    return get_board_operator_service

@pytest.fixture
def get_card_service(get_board_operator_service):
    return get_board_operator_service

@pytest.fixture
def create_board(trello_service):
    # ===== setup =====：用 API 建立看板，把整個 model 交給測試（需要 url、board_id）
    board_name = f"test_board_{time.strftime('%Y%m%d%H%M%S')}"
    board = trello_service.create_board_and_verify(board_name=board_name)
    yield board
    # ===== teardown =====：不論測試成功或失敗，都用 API 刪除看板，避免工作區看板數量爆滿
    trello_service.delete_board_and_verify(board_id=board.board_id)

@pytest.fixture
def ui_board_name(trello_service):
    # 給「用 UI 建立看板」的測試用（case4）
    # ===== setup =====：只產生看板名稱，看板本身由測試用 UI 建立
    board_name = f"test_board_UI_{time.strftime('%Y%m%d%H%M%S')}"
    yield board_name
    # ===== teardown =====：用 API 依名稱找出看板並刪除（刪除不是 case4 要測的內容，所以用 API）
    trello_service.delete_board_by_name_and_verify(board_name=board_name)