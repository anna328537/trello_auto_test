import time
from dataclasses import dataclass
from playwright.sync_api import sync_playwright
from unicodedata import name

from core.core_element import CoreLocator
from core.core_page import CorePage
from page_object.playwright_driver import PlaywrightDriver
from page_object.playwright_element import PlaywrightElement

# Locator 層（例如 BoardLocator）：它的唯一職責是「宣告與存放元素在哪裡」（就像一張地圖，只標註地址，例如：「紅色的房子在 10 號」）。它只負責靜態的資料描述，裡面絕對不能包含任何「動作」（如點擊、輸入等）。
# Operator / Page 層（例如 BoardOperator）：它的職責是「對網頁發動實際行為」（就像司機，負責開車、踩煞車、點擊按鈕）。所有動態的邏輯、流程、點擊動作，都應該寫在這裡。

class LoginLocator:
    input_username = CoreLocator(name='username', xpath='//*[@id="username-_r0_"]')
    continue_button = CoreLocator(name='continue', xpath='//*[@id="login-submit"]/span')
    input_password = CoreLocator(name='password', xpath='//*[@id="password"]')
    login_button = CoreLocator(name='login', xpath='//*[@id="login-submit"]/span')

class BoardLocator:
    create_board_button = CoreLocator(name='board',xpath='//*[@data-testid="create-board-tile"]')
    create_board = CoreLocator(name='create_board',xpath="//*[@data-testid='create-board-button']")
    input_board_name = CoreLocator(name='board_name',xpath='//*[@data-testid="create-board-title-input"]')
    create_button = CoreLocator(name='creart_button',xpath='//*[@data-testid="create-board-submit-button"]')

class AdLocator:
    clear_ad_button = CoreLocator(name='clear',xpath='//*[@id="layer-manager-discovery-ad"]/div/div/div[1]/button/span')

class ListLocator:
    create_new_list_button = CoreLocator(name='list',xpath='//*[@data-testid="list-composer-button"]')

    input_list_name = CoreLocator(name='list_name',xpath='//*[@data-testid="list-name-textarea"]')
    create_list = CoreLocator(name='create_list',xpath='//*[@data-testid="list-composer-add-list-button"]')


class CardLocator:
    # 這個對應裡面那層的"新增卡片"按鈕
    add_new_card_button = CoreLocator(name='add_card', xpath='//*[@data-testid="list-card-composer-add-card-button"]')

    # 這個對應外面那層的"新增卡片"按鈕
    add_new_card_button_title = CoreLocator(name='add_card_title', xpath='//*[@data-testid="list-add-card-button"]')
    input_card_name = CoreLocator(name='card_name', xpath='//*[@data-testid="list-card-composer-textarea"]')

    @staticmethod
    def card(card_name: str) -> CoreLocator:
        return  CoreLocator(name=card_name, xpath=f'//*[@data-testid="card-name" and contains(text(), "{card_name}")]')

    add_description_button = CoreLocator(name='description', xpath='//*[@data-testid="description-button"]')

    input_description = CoreLocator(name='description', xpath='//*[@id="ak-editor-textarea"]/p')
    save_button = CoreLocator(name='save',xpath='//*[@data-testid="description-save-button"]')


class LoginOperator(CorePage[PlaywrightDriver]):
    def input_username(self, username):
        self._driver.find_element(LoginLocator.input_username).fill(username)

    def click_continue(self):
        self._driver.find_element(LoginLocator.continue_button).click()

    def input_password(self, password):
        self._driver.find_element(LoginLocator.input_password).fill(password)

    def click_login_button(self):
        self._driver.find_element(LoginLocator.login_button).click()

class BoardOperator(CorePage[PlaywrightDriver]):
    def click_create_board_button(self):
        self._driver.find_element(BoardLocator.create_board_button).click()
    def click_create_board(self):
        element = self._driver.find_element(BoardLocator.create_board)
        element.click()
    def input_boardname(self,boardname):
        self._driver.find_element(BoardLocator.input_board_name).fill(boardname)
    def click_create_button(self):
        self._driver.find_element(BoardLocator.create_button).click()

class AdOperator(CorePage[PlaywrightDriver]):
    def click_clear_ad_button(self):
        self._driver.find_element(AdLocator.clear_ad_button).click()

class ListOperator(CorePage[PlaywrightDriver]):
    def click_add_list_button(self):
        self._driver.find_element(ListLocator.create_new_list_button).click()
    def input_list_name(self, list_name):
        self._driver.find_element(ListLocator.input_list_name).fill(list_name)
    def click_create_new_list_button(self):
        self._driver.find_element(ListLocator.create_list).click()

class CardOperator(CorePage[PlaywrightDriver]):
    # 這個對應裡面那層的"新增卡片"按鈕
    def add_new_card(self):
        self._driver.find_element(CardLocator.add_new_card_button).click()

    # 這個對應外面那層的"新增卡片"按鈕
    def add_new_card_title(self):
        self._driver.find_element(CardLocator.add_new_card_button_title).click()
    def input_card_name(self, card_name):
        self._driver.find_element(CardLocator.input_card_name).fill(card_name)

    def click_card(self, card_name):
        self._driver.find_element(CardLocator.card(card_name=card_name)).click()

    def click_description(self):
        self._driver.find_element(CardLocator.add_description_button).click()

    def input_description(self,description):
        self._driver.find_element(CardLocator.input_description).fill(description)
    def save_button(self):
        self._driver.find_element(CardLocator.save_button).click()



class LoginService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = LoginOperator(driver)

    def login(self):
        self.operator.input_username("***REMOVED***")
        self.operator.click_continue()
        self.operator.input_password("***REMOVED***")
        self.operator.click_login_button()

class BoardService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = BoardOperator(driver)

    def create_board(self):
        self.operator.click_create_board_button()
        self.operator.click_create_board()
        self.operator.input_boardname('anna_2026-10-01')
        self.operator.click_create_button()

class ADService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = AdOperator(driver)
    def clear_ad(self):
        self.operator.click_clear_ad_button()

class ListService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = ListOperator(driver)

    def create_list(self):
        self.operator.click_create_new_list_button()
        self.operator.input_list_name("待辦事項")
        self.operator.click_create_new_list_button()

class CardService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = CardOperator(driver)

    def create_card(self):
        card_name = '課後作業'
        # 這個對應外面那層的"新增卡片"按鈕
        self.operator.add_new_card_title()

        self.operator.input_card_name(card_name)
        self.operator.add_new_card_title()

        # # 這個對應裡面那層的"新增卡片"按鈕
        self.operator.add_new_card()
        self.operator.click_card(card_name=card_name)
        self.operator.click_description()
        self.operator.input_description("這是課後作業進行")
        self.operator.save_button()



def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        driver = None

        try:
            driver = PlaywrightDriver(browser,"https://id.atlassian.com/login?application=trello--direct-signup&continue=https%3A%2F%2Ftrello.com%2Fauth%2Fatlassian%2Fcallback&anonId=49367dea-9ceb-4c31-b2cb-54e1d792c29d")
            service = LoginService(driver)
            service.login()
            driver.expect_url_in_page(r".*/boards.*")
            driver.screenshot(path="screen_shot/login_success.png")

            board_service = BoardService(driver)
            # 下述代表我叫這個board_service執行board這個function
            board_service.create_board()
            driver.screenshot(path="screen_shot/board_created.png")

            # ad_service = ADService(driver)
            # ad_service.clear_ad()
            # time.sleep(5)

            list_service = ListService(driver)
            list_service.create_list()

            card_service = CardService(driver)
            card_service.create_card()
            driver.screenshot(path="screen_shot/card_created.png")





            time.sleep(30)

        finally:
            browser.close()


if __name__ == "__main__":
    main()


# 拆分檔案
# 資料用fixture
# 用yaml去產資料
# 用UI去新增卡片