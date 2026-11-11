

from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


class LoginLocator:
    # 原本用 id="username-_r0_"，但這個 id 是 React 依建立順序自動編號的，每次載入可能變成 _r5_、_r8_ 等，會找不到
    # 改用網站給測試用的固定屬性 data-testid="username"，不會隨頁面載入改變
    input_username = CoreLocator(name='username', xpath='//*[@data-testid="username"]')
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
    def __init__(self, driver: PlaywrightDriver,username ,password):
        self.operator = LoginOperator(driver)
        self.username = username
        self.password = password
    def login(self):
        self.operator.input_username(self.username)
        self.operator.click_continue()
        self.operator.input_password(self.password)
        self.operator.click_login_button()