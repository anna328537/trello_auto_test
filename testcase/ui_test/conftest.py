import pytest
from playwright.sync_api import sync_playwright

from page_object.pages.board_page_operator import BoardService
from service.ui_service.compoents_service import ComponentsService
from service.ui_service.board_operator_service import BoardOperatorService
from page_object.pages.login_page_operator import LoginService
from page_object.playwright_driver.playwright_driver import PlaywrightDriver

@pytest.fixture(scope="session")
def get_browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        yield  browser
        browser.close()

@pytest.fixture(scope="session")
def get_driver(get_browser):
    driver = PlaywrightDriver(get_browser,"https://id.atlassian.com/login?application=trello--direct-signup&continue=https%3A%2F%2Ftrello.com%2Fauth%2Fatlassian%2Fcallback&anonId=49367dea-9ceb-4c31-b2cb-54e1d792c29d")
    try:
        ComponentsService(driver).register_popup_handler()
        yield driver
    finally:
        driver.close()

@pytest.fixture
def login_service(get_driver, get_config):
    return LoginService(get_driver, username=get_config.get('trello_ui', 'username'),password=get_config.get('trello_ui', 'password'))

@pytest.fixture
def get_board_service(get_driver):
    return BoardService(get_driver)

@pytest.fixture
def get_board_operator_service(get_driver):
    return BoardOperatorService(get_driver)

@pytest.fixture
def get_list_service(get_board_operator_service):
    return get_board_operator_service

@pytest.fixture
def get_card_service(get_board_operator_service):
    return get_board_operator_service