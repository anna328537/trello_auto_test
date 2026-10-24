from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


class BoardLocator:
    create_board_button = CoreLocator(name='board',xpath='//*[@data-testid="create-board-tile"]')
    create_board = CoreLocator(name='create_board',xpath="//*[@data-testid='create-board-button']")
    input_board_name = CoreLocator(name='board_name',xpath='//*[@data-testid="create-board-title-input"]')
    create_button = CoreLocator(name='creart_button',xpath='//*[@data-testid="create-board-submit-button"]')


class BoardOperator(CorePage[PlaywrightDriver]):
    def click_create_board_button(self):
        self._driver.find_element(BoardLocator.create_board_button).click()
    def click_create_board(self):
        element = self._driver.find_element(BoardLocator.create_board)
        element.click()
    def input_board_name(self,board_name):
        self._driver.find_element(BoardLocator.input_board_name).fill(board_name)
    def click_create_button(self):
        self._driver.find_element(BoardLocator.create_button).click()

class BoardService:
    def __init__(self, driver: PlaywrightDriver):
        self.operator = BoardOperator(driver=driver)

    def create_board(self):
        self.operator.click_create_board_button()
        self.operator.click_create_board()
        self.operator.input_board_name('anna_2026-10-01')
        self.operator.click_create_button()