from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


class ListLocator:
    create_new_list_button = CoreLocator(name='list',xpath='//*[@data-testid="list-composer-button"]')

    input_list_name = CoreLocator(name='list_name',xpath='//*[@data-testid="list-name-textarea"]')
    create_list = CoreLocator(name='create_list',xpath='//*[@data-testid="list-composer-add-list-button"]')

class ListOperator(CorePage[PlaywrightDriver]):
    def click_add_list_button(self):
        self._driver.find_element(ListLocator.create_new_list_button).click()
    def input_list_name(self, list_name):
        self._driver.find_element(ListLocator.input_list_name).fill(list_name)
    def click_create_new_list_button(self):
        self._driver.find_element(ListLocator.create_list).click()

class ListService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = ListOperator(driver)

    def create_list(self):
        self.operator.click_create_new_list_button()
        self.operator.input_list_name("待辦事項")
        self.operator.click_create_new_list_button()