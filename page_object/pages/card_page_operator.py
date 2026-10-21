from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver
import time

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
    # 這裡待詢問，用aria-label會有多國語問題，有沒有更好找到關閉按鈕的方式?是用第一堂第五章的5.6嗎
    # label會有多國語問題，那我要怎麼讓我的程式也支援多國語；如果我的程式支援多國語了，那要怎麼知道現在要測的網頁是什麼語言

    close_card_btn = CoreLocator(name='close', xpath='//*[@id="overlay-contents"]//button[@aria-label="关闭对话框"]')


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
    def close_card_btn(self):
        self._driver.find_element(CardLocator.close_card_btn).click()

class CardService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = CardOperator(driver)

    def create_card(self, card_name, card_desc):
        # (這裡待詢問，如果我不讓他睡4秒那麼我後面就會卡住，那實務上應該怎麼解)
        time.sleep(4)
        # 這個對應外面那層的"新增卡片"按鈕
        self.operator.add_new_card_title()
        self.operator.input_card_name(card_name)
        # 這個對應裡面那層的"新增卡片"按鈕
        self.operator.add_new_card()
        time.sleep(2)
        self.operator.click_card(card_name=card_name)
        self.operator.click_description()
        self.operator.input_description(card_desc)
        self.operator.save_button()
        time.sleep(2)
        self.operator.close_card_btn()




