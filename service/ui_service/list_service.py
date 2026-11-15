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

    @allure.step('UI 建立列表 {list_name}')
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
            # 關掉還開著的「新增列表」輸入框，避免下一步點列表標題時焦點跑進它、Enter 送到它而多建一個列表
            self.board_operator_operator.close_list_composer()
        with allure.step('檢查看板上有這個列表，而且已存到伺服器'):
            # 列表已換成正式 ID，代表已存到伺服器
            assert self.board_operator_operator.is_list_saved(list_name), f"看板上找不到已儲存的列表：{list_name}"

    # ===== Read：讀取列表標題 =====
    @allure.step('UI 讀取列表 {list_name} 的標題')
    def get_list_name_and_verify(self, list_name):
        with allure.step(f'讀取列表「{list_name}」的標題文字'):
            actual_name = self.board_operator_operator.get_list_title_text(list_name)
        with allure.step('檢查列表標題就是這個列表的名稱'):
            assert actual_name == list_name, f"列表標題不符：預期 {list_name}，實際 {actual_name}"

    # ===== Update：修改列表名稱 =====
    @allure.step('UI 把列表 {list_name} 改名為 {new_list_name}')
    def update_list_name_and_verify(self, list_name, new_list_name):
        with allure.step(f'點列表標題「{list_name}」→ 輸入「{new_list_name}」→ Enter 儲存'):
            self.board_operator_operator.input_list_title(list_name, new_list_name)
            # 等新名稱的列表出現（已存到伺服器）、舊名稱的列表消失，再往下檢查
            self.board_operator_operator.wait_list_saved(new_list_name)
            self.board_operator_operator.wait_list_name_gone(list_name)
        with allure.step('檢查看板上已換成新名稱，而且舊名稱的列表不見了'):
            assert self.board_operator_operator.is_list_saved(new_list_name), f"看板上找不到改名後的列表：{new_list_name}"
            assert not self.board_operator_operator.is_list_saved(list_name), f"看板上還有改名前的列表：{list_name}"

    # ===== Delete（封存）、Re-Read（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解
    #   「封存列表」確認按鈕的定位已在 BoardOperatorPageLocator 註解，封存流程走不下去，所以一併註解
    #   Trello 的列表沒有「刪除」，只能「封存」（封存後就不會顯示在看板上），所以動作命名用 archive
    # # ===== Delete：封存列表 =====
    # def archive_list_and_verify(self, list_name):
    #     with allure.step(f'列表「{list_name}」右上角「…」→「封存這個列表」→ 確認「封存列表」'):
    #         self.board_operator_operator.click_list_edit_menu(list_name)
    #         self.board_operator_operator.click_list_archive()
    #         self.board_operator_operator.click_list_archive_confirm()
    #         self.board_operator_operator.wait_list_removed(list_name)
    #     with allure.step('檢查看板上已經沒有這個列表'):
    #         self._verify_list_not_on_board(list_name)
    #
    # # ===== Re-Read：重新整理後再讀一次 =====
    # def reload_board_and_verify_list_archived(self, list_name):
    #     # 跟 archive_list_and_verify 的檢查不同：重新整理會重新向伺服器讀取看板資料，
    #     # 可以確認列表是真的在伺服器上封存了，而不只是畫面上暫時不見
    #     with allure.step('重新整理看板頁，等看板重新載入'):
    #         self.driver.refresh()
    #         self.driver.expect_url_in_page(r".*/b/.*")
    #         # 「新增一個列表」按鈕永遠在所有列表的最右邊，等它出現代表列表都已經載入完
    #         # （重新整理後的空看板不會自動打開輸入框，只會顯示這個按鈕）
    #         self.driver.find_element(BoardOperatorPageLocator.create_new_list_button)
    #     with allure.step(f'檢查看板上找不到列表「{list_name}」'):
    #         self._verify_list_not_on_board(list_name)
    #
    # def _verify_list_not_on_board(self, list_name):
    #     assert not self.board_operator_operator.is_list_saved(list_name), f"看板上還找得到已封存的列表：{list_name}"
