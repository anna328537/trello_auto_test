import time

from page_object.pages.board.board_operator_page import BoardOperatorPageOperator, BoardOperatorPageLocator
from page_object.pages.login_page_operator import LoginOperator


class BoardOperatorService(ComponentsService):
    def __init__(self, driver):
        self.driver = driver
        self.board_operator_operator = BoardOperatorPageOperator(driver)

    def _close_popup(self):
        self.board_operator_operator.add_new_card()
        self.close_jira_popup

    def create_list(self):
        field = self.driver.find_element(BoardOperatorPageLocator.input_list_name, wait_until_element=False)
        if not field.is_visible():
            self.board_operator_operator.click_add_list_button()
        self.board_operator_operator.input_list_name("待辦事項")
        self.board_operator_operator.click_create_new_list_button()

    def create_card(self, card_name = None):
        if card_name is None:
            card_name = "test_card"
        # 這個對應外面那層的"新增卡片"按鈕
        self.board_operator_operator.add_new_card_title()
        self.board_operator_operator.input_card_name(card_name)
        # 這個對應裡面那層的"新增卡片"按鈕
        self._close_popup()
        self.board_operator_operator.add_new_card_title()
        self.board_operator_operator.input_card_name(card_name)
        self.board_operator_operator.add_new_card()

    def add_card_desc(self, card_name, card_desc):
        self.board_operator_operator.click_card(card_name)
        self.board_operator_operator.click_description()
        self.board_operator_operator.input_description(card_desc)
        self.board_operator_operator.save_button()
        self.board_operator_operator.close_card_btn()