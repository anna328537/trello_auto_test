import pytest
from playwright.sync_api import sync_playwright

from page_object.pages.board_page_operator import BoardService
from page_object.pages.card_page_operator import CardService
from page_object.pages.list_page_operator import ListService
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
    return PlaywrightDriver(get_browser,"https://id.atlassian.com/login?application=trello--direct-signup&continue=https%3A%2F%2Ftrello.com%2Fauth%2Fatlassian%2Fcallback&anonId=49367dea-9ceb-4c31-b2cb-54e1d792c29d")

@pytest.fixture
def login_service(get_driver, get_config):
    return LoginService(get_driver, username=get_config.get('trello_ui', 'username'),password=get_config.get('trello_ui', 'password'))

@pytest.fixture
def get_board_service(get_driver):
    return BoardService(get_driver)

@pytest.fixture
def get_list_service(get_driver):
    return ListService(get_driver)

@pytest.fixture
def get_card_service(get_driver):
    return CardService(get_driver)