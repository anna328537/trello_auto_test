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
        return  CoreLocator(name=card_name, xpath=f'//*[@data-testid="card-name" and contains(., "{card_name}")]')

    add_description_button = CoreLocator(name='description', xpath='//*[@data-testid="description-button"]')

    input_description = CoreLocator(name='description', xpath='//*[@id="ak-editor-textarea"]/p')
    save_button = CoreLocator(name='save',xpath='//*[@data-testid="description-save-button"]')
    close_card_btn = CoreLocator(name='close', xpath='//*//*[@id="overlay-contents"]/div[2]/div/div[1]/div/div/header/div[1]/ul/li[3]/div/button/span')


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
        time.sleep(4)
        # 這個對應外面那層的"新增卡片"按鈕
        self.operator.add_new_card_title()
        self.operator.input_card_name(card_name)
        # 這個對應裡面那層的"新增卡片"按鈕
        self.operator.add_new_card()

        self.operator.click_card(card_name=card_name)
        time.sleep(2)
        self.operator.click_description()
        self.operator.input_description(card_desc)
        self.operator.save_button()
        self.operator.close_card_btn()

