

from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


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
        self.operator.input_username("***REMOVED***")
        self.operator.click_continue()
        self.operator.input_password("***REMOVED***")
        self.operator.click_login_button()