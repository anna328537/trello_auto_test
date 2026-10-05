import pytest
from playwright.sync_api import sync_playwright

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