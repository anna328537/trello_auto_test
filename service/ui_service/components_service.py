import allure

from page_object.pages.board.boards_operator_page import BoardsOperator
from page_object.pages.components import ComponentsOperator, SearchOperator, HeaderOperator, SidebarOperator, TicketOperator


# 命名規則（講義 Service 設計規則）：以業務動詞命名，動作和驗證合併成一個方法 → 動作_對象_..._and_verify
#   - 做完動作一定會檢查結果，測試不會只做動作卻忘了驗證
#   - allure 步驟統一寫在 Service 層，testcase 裡不寫：
#       方法上用 @allure.step 裝飾器當「業務步驟」（名稱可帶參數，例如 'UI 建立看板 {board_name}'，allure 會把字串參數自動加上單引號），不論哪個測試呼叫，報告上的名稱都一樣
#       一個方法 = 一件業務動作 = 報告上一個步驟，方法裡不再用 with allure.step 拆子步驟；「操作」和「檢查」兩段用註解標示
#   - 只給內部用的檢查方法用底線開頭（例如 _verify_home_page），testcase 不直接呼叫
class ComponentsService:
    def __init__(self, driver):
        self.driver = driver
        self.operator = ComponentsOperator(driver)
        # 最上方的搜尋列（每個頁面都有）
        self.search_operator = SearchOperator(driver)
        # 上方導覽列（例如搜尋列左側的 Trello 圖示）
        self.header_operator = HeaderOperator(driver)
        # 預留：每個頁面都有的共用區塊（side bar、ticket），之後要用時再在 Operator 加上操作
        self.sidebar_operator = SidebarOperator(driver)
        self.ticket_operator = TicketOperator(driver)
        # 看板總覽頁（首頁）：確認回到首頁時用來等首頁網址
        self.boards_operator = BoardsOperator(driver)

    def close_jira_popup(self):
        self.operator.click_jira_popup_close_btn()

    def dismiss_feature_spotlight_once(self, timeout=10000):
        # 給「登入一次」用：「功能介紹」彈窗在頁面載入約 4 秒後一定會跳出來，關掉後的狀態會記在瀏覽器裡（storage_state）
        # 所以登入後先在這裡等它出現、把它關掉，再存 storage_state，之後每個測試的新分頁就不會再跳出來，
        # 不會在測試中途打斷操作（例如點列表標題、打開卡片時被它搶走點擊）
        # 等 timeout 毫秒都沒出現（例如 Trello 拿掉這個彈窗）就直接略過，不讓測試失敗
        # 等「功能介紹」彈窗出現並關掉，讓之後的分頁不會再跳出來
        if self.operator.wait_feature_spotlight_visible(timeout=timeout):
            self.operator.click_feature_spotlight_close_btn()
            self.operator.wait_feature_spotlight_hidden()

    def register_popup_handler(self):
        self.operator.register_popup_handler()

    # ===== 搜尋列 =====
    @allure.step('UI 搜尋看板 {board_name}')
    def search_board_and_verify(self, board_name):
        # 點上方搜尋列 → 輸入「{board_name}」
        # 輸入後下拉選單會自動顯示搜尋結果
        self.search_operator.click_search_input()
        self.search_operator.input_search_keyword(board_name)
        # 檢查搜尋結果下拉選單裡有這個看板
        assert self.search_operator.is_search_result_visible(board_name), f"搜尋結果裡找不到看板：{board_name}"

    # ===== 上方導覽列 =====
    @allure.step('UI 點 Trello 圖示回到首頁')
    def back_to_home_by_logo_and_verify(self):
        # 點搜尋列左側的 Trello 圖示
        self.header_operator.click_trello_logo()
        # 檢查網址是 /u/使用者/boards，而且首頁左側欄有出現
        self._verify_home_page()

    def _verify_home_page(self):
        # 用 UI 確認在首頁：網址是 /u/使用者/boards，而且首頁的左側欄有出現
        self.boards_operator.wait_boards_page_url()
        assert self.header_operator.is_home_page_visible(), "目前不在首頁（找不到首頁左側欄）"
