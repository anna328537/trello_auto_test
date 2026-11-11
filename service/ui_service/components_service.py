from page_object.pages.components import ComponentsOperator, SearchOperator, HeaderOperator, SidebarOperator, TicketOperator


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

    def close_jira_popup(self):
        self.operator.click_jira_popup_close_btn()

    def register_popup_handler(self):
        self.operator.register_popup_handler()

    # ===== 搜尋列 =====
    def search_board(self, board_name):
        # 點搜尋列 → 打開搜尋框 → 輸入看板名稱（輸入後下拉選單會自動顯示搜尋結果）
        self.search_operator.click_search_input()
        self.search_operator.input_search_keyword(board_name)

    def verify_search_result(self, board_name):
        # 用 UI 確認搜尋結果裡有這個看板
        assert self.search_operator.is_search_result_visible(board_name), f"搜尋結果裡找不到看板：{board_name}"

    def open_search_result(self, board_name):
        # 點搜尋結果的看板，會進入該看板頁面（網址 /b/...）
        self.search_operator.click_search_result(board_name)
        self.driver.expect_url_in_page(r".*/b/.*")

    # ===== 上方導覽列 =====
    def back_to_home_by_logo(self):
        # 點搜尋列左側的 Trello 圖示回到首頁
        self.header_operator.click_trello_logo()

    def verify_home_page(self):
        # 用 UI 確認回到首頁：網址是 /u/使用者/boards，而且首頁的左側欄有出現
        self.driver.expect_url_in_page(r".*/u/.*/boards.*")
        assert self.header_operator.is_home_page_visible(), "點擊 Trello 圖示後沒有回到首頁（找不到首頁左側欄）"
