from page_object.pages.board.board_operator_page import BoardOperatorPageOperator, BoardOperatorPageLocator
from service.ui_service.components_service import ComponentsService


# 列表相關的 UI 操作
class ListService(ComponentsService):
    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver
        self.board_operator_operator = BoardOperatorPageOperator(driver)

    def create_list(self, list_name="待辦事項2"):
        field = self.driver.find_element(BoardOperatorPageLocator.input_list_name, wait_until_element=False)
        if not field.is_visible():
            self.board_operator_operator.click_add_list_button()
        self.board_operator_operator.input_list_name(list_name)
        self.board_operator_operator.click_create_new_list_button()
        # 剛建立的列表先用暫時 ID（Optimistic_List_...）顯示，伺服器回應後會換成正式 ID 並重新渲染
        # 如果在重新渲染前就去開卡片輸入框，輸入框會被重置收起來，所以要等列表變成正式 ID 再往下
        self.board_operator_operator.wait_list_saved(list_name)
