import allure

from page_object.pages.board.board_detail_operator_page import BoardDetailOperator
from page_object.pages.components import CreateBoardPopoverOperator
from service.ui_service.components_service import ComponentsService


# 看板相關的 UI 操作
# 命名規則：動作_對象_..._and_verify（見 ComponentsService 上方說明）
class BoardService(ComponentsService):
    def __init__(self, driver, home_url):
        super().__init__(driver)
        # 首頁網址（config.ini 的 home_url），由 get_board_service fixture 傳進來
        self.home_url = home_url
        # 看板總覽頁（self.boards_operator）、上方導覽列（self.header_operator）已在 ComponentsService 建立
        self.create_board_popover_operator = CreateBoardPopoverOperator(driver)
        self.board_detail_operator = BoardDetailOperator(driver)

    @allure.step('UI 建立看板 {board_name}')
    def create_board_and_verify(self, board_name):
        # 上方「建立」→「建立看板」→ 輸入看板名稱 →「建立」
        self.header_operator.click_header_create_button()
        self.create_board_popover_operator.click_create_board_button()
        self.create_board_popover_operator.input_board_name(board_name)
        self.create_board_popover_operator.click_create_board_submit_button()
        # 建立成功會自動進入新看板，網址會變成 /b/...
        self.board_detail_operator.wait_board_page_url()
        # 網址變了但畫面可能還沒載入，這時就去新增列表會找不到輸入框
        # 所以等看板名稱出現、新增列表的輸入框自動打開，確認看板載入完成再往下
        self.board_detail_operator.wait_board_loaded(board_name)
        # 檢查目前在看板頁，而且上方顯示的看板名稱一致
        self._verify_board_opened(board_name)

    @allure.step('UI 從首頁進入看板 {board_name}')
    def open_board_from_home_and_verify(self, board_name):
        # 從首頁點看板方塊進入看板（不靠搜尋列，讓其他測試不會因為搜尋功能壞掉而跟著失敗）
        # 前往首頁 → 點看板方塊「{board_name}」
        self._go_to_home()
        self.boards_operator.click_board_tile(board_name)
        self.board_detail_operator.wait_board_page_url()
        # 檢查目前在這個看板頁（上方顯示的看板名稱一致）
        self._verify_board_opened(board_name)

    @allure.step('UI 用網址打開看板 {board_name}')
    def open_board_by_url_and_verify(self, board_url, board_name):
        # 直接用網址打開看板：給「用 API 建好看板」的前置條件用（API 回傳的 model 裡有看板網址）
        # 不經過首頁、不點看板方塊，比較快；要測「從首頁點進看板」請用 open_board_from_home_and_verify
        # 用網址直接打開看板「{board_name}」
        self.board_detail_operator.open_board_page(board_url)
        # 檢查目前在這個看板頁（上方顯示的看板名稱一致）
        self._verify_board_opened(board_name)

    @allure.step('UI 從搜尋結果進入看板 {board_name}')
    def open_board_from_search_and_verify(self, board_name):
        # 點搜尋結果的看板進入看板頁；要先用 search_board_and_verify 搜尋，下拉選單才會有結果
        # 放在 BoardService（不放 ComponentsService）：結果是「進入看板」，檢查要用看板頁的看板名稱
        # 點搜尋結果「{board_name}」
        self.search_operator.click_search_result(board_name)
        self.board_detail_operator.wait_board_page_url()
        # 檢查進入的是搜尋的這個看板（上方顯示的看板名稱一致）
        self._verify_board_opened(board_name)

    # ===== Update：修改看板名稱 =====
    @allure.step('UI 把看板 {board_name} 改名為 {new_board_name}')
    def update_board_name_and_verify(self, board_name, new_board_name):
        # 點上方看板名稱「{board_name}」→ 輸入「{new_board_name}」→ Enter 儲存
        self.board_detail_operator.input_board_title(new_board_name)
        # 檢查上方顯示的看板名稱已換成新名稱
        self._verify_board_opened(new_board_name)

    # ===== Delete、Re-Read（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解
    #   「…」顯示選單、「關閉看板」兩個按鈕的定位已在 BoardDetailLocator 註解，刪除流程走不下去，所以一併註解
    #   目前測試結束後由 board_crud_names fixture 的 teardown 用 API 刪除看板
    # # ===== Delete：刪除看板 =====
    # def delete_board_and_verify(self, board_name):
    #     # Trello 要先「關閉看板」，關閉後選單裡才會出現「永久刪除看板」（跟卡片要先封存才能刪除一樣）
    #     # 右上角「…」→「關閉看板」→ 確認「關閉」
    #     self.board_detail_operator.click_board_menu()
    #     self.board_detail_operator.click_board_menu_close_board()
    #     self.board_detail_operator.click_close_board_confirm()
    #     # 右上角「…」→「永久刪除看板」→ 確認「刪除」
    #     self.board_detail_operator.click_board_menu()
    #     self.board_detail_operator.click_delete_board()
    #     self.board_detail_operator.click_delete_board_confirm()
    #     # 檢查刪除後自動回到首頁，首頁上沒有看板「{board_name}」
    #     # 刪除成功後 Trello 會自動導回首頁 /u/使用者/boards
    #     self._verify_home_page()
    #     self._verify_board_not_on_home(board_name)
    #
    # # ===== Re-Read：重新讀一次首頁 =====
    # def reload_home_and_verify_board_deleted(self, board_name):
    #     # 跟 delete_board_and_verify 的檢查不同：重新前往首頁會重新向伺服器讀取看板清單，
    #     # 可以確認看板是真的從伺服器刪掉，而不只是畫面上暫時不見
    #     # 重新前往首頁，等看板清單載入
    #     self._go_to_home()
    #     # 檢查首頁上找不到看板「{board_name}」
    #     self._verify_board_not_on_home(board_name)
    #
    # def _verify_board_not_on_home(self, board_name):
    #     # 先等首頁的看板清單載入，否則清單還沒出來時「找不到」會誤判成已刪除
    #     self.boards_operator.wait_home_boards_loaded()
    #     assert not self.boards_operator.is_board_tile_visible(board_name), f"首頁上還找得到已刪除的看板：{board_name}"

    def _go_to_home(self):
        # 打開首頁網址，登入狀態下會自動導向 /u/使用者/boards
        self.boards_operator.open_home_page(self.home_url)
        self.boards_operator.wait_boards_page_url()

    def _verify_board_opened(self, board_name):
        # 用 UI 確認目前在看板頁（網址 /b/...），而且上方顯示的看板名稱就是預期的名稱
        self.board_detail_operator.wait_board_page_url()
        # 先等看板名稱載入（剛進看板頁時名稱還是空的），再讀實際文字比對
        self.board_detail_operator.wait_board_name_shown(board_name)
        actual_name = self.board_detail_operator.get_board_name_text()
        assert actual_name == board_name, f"看板名稱不符：預期 {board_name}，實際 {actual_name}"
