from page_object.pages.login.login_operator_page import LoginOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 登入相關的 UI 操作：把 Page 層的單一步驟（輸入帳號、繼續、輸入密碼、登入）串成登入流程
# 不繼承 ComponentsService：登入頁是 id.atlassian.com，不是 Trello 頁面，沒有導覽列、彈窗這些共用區塊
class LoginService:
    def __init__(self, driver: PlaywrightDriver, username, password):
        self.operator = LoginOperator(driver)
        self.username = username
        self.password = password

    def login(self):
        self.operator.input_username(self.username)
        self.operator.click_continue()
        self.operator.input_password(self.password)
        self.operator.click_login_button()
