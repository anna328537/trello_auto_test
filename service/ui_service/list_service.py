import allure

from page_object.pages.board.board_operator_page import BoardOperatorPageOperator, BoardOperatorPageLocator
from service.ui_service.components_service import ComponentsService


# 列表相關的 UI 操作
# 命名規則：動作_對象_..._and_verify（見 ComponentsService 上方說明）
class ListService(ComponentsService):
    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver
        self.board_operator_operator = BoardOperatorPageOperator(driver)

    def create_list_and_verify(self, list_name="待辦事項2"):
        with allure.step(f'點「新增列表」→ 輸入「{list_name}」→「新增列表」，等列表存到伺服器'):
            field = self.driver.find_element(BoardOperatorPageLocator.input_list_name, wait_until_element=False)
            if not field.is_visible():
                self.board_operator_operator.click_add_list_button()
            self.board_operator_operator.input_list_name(list_name)
            self.board_operator_operator.click_create_new_list_button()
            # 剛建立的列表先用暫時 ID（Optimistic_List_...）顯示，伺服器回應後會換成正式 ID 並重新渲染
            # 如果在重新渲染前就去開卡片輸入框，輸入框會被重置收起來，所以要等列表變成正式 ID 再往下
            self.board_operator_operator.wait_list_saved(list_name)
        with allure.step('檢查看板上有這個列表，而且已存到伺服器'):
            # 列表已換成正式 ID，代表已存到伺服器
            assert self.board_operator_operator.is_list_saved(list_name), f"看板上找不到已儲存的列表：{list_name}"
