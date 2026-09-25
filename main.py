import time
from dataclasses import dataclass
from playwright.sync_api import sync_playwright

from core.core_element import CoreLocator
from core.core_page import CorePage
from page_object.playwright_driver import PlaywrightDriver
from page_object.playwright_element import PlaywrightElement


class LoginLocator:
    input_username = CoreLocator(name='username', xpath='//*[@id="username-_r0_"]')
    continue_button = CoreLocator(name='continue', xpath='//*[@id="login-submit"]/span')
    input_password = CoreLocator(name='password', xpath='//*[@id="password"]')
    login_button = CoreLocator(name='login', xpath='//*[@id="login-submit"]/span')


class LoginOperator(CorePage[PlaywrightDriver]):
    def input_username(self, username):
        self._driver.find_element(LoginLocator.input_username).fill(username)

    def click_continue(self):
        self._driver.find_element(LoginLocator.continue_button).click()

    def input_password(self, password):
        self._driver.find_element(LoginLocator.input_password).fill(password)

    def click_login_button(self):
        self._driver.find_element(LoginLocator.login_button).click()


class LoginService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = LoginOperator(driver)

    def login(self):
        self.operator.input_username("")
        self.operator.click_continue()
        self.operator.input_password("")
        self.operator.click_login_button()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        driver = None

        try:
            driver = PlaywrightDriver(browser,"https://id.atlassian.com/login")
            service = LoginService(driver)
            service.login()
            time.sleep(50)

        finally:
            browser.close()


if __name__ == "__main__":
    main()


# 拆分檔案
# 資料用fixture
# 用yaml去產資料
# 用UI去新增卡片