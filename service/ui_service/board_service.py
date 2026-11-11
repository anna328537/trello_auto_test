from page_object.pages.board.board_operator_page import BoardOperatorPageOperator
from service.ui_service.components_service import ComponentsService


# 看板相關的 UI 操作
class BoardService(ComponentsService):
    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver
        self.board_operator_operator = BoardOperatorPageOperator(driver)

    def create_board(self, board_name):
        # 上方導覽列「建立」→「建立看板」→ 輸入看板名稱 →「建立」
        self.board_operator_operator.click_header_create_button()
        self.board_operator_operator.click_create_board_button()
        self.board_operator_operator.input_board_name(board_name)
        self.board_operator_operator.click_create_board_submit_button()
        # 建立成功會自動進入新看板，網址會變成 /b/...
        self.driver.expect_url_in_page(r".*/b/.*")
        # 網址變了但畫面可能還沒載入，這時就去新增列表會找不到輸入框
        # 所以等看板名稱出現、新增列表的輸入框自動打開，確認看板載入完成再往下
        self.board_operator_operator.wait_board_loaded(board_name)

    def go_to_home(self):
        # 瀏覽器是 session 共用，目前畫面停在哪裡取決於上一個測試（例如停在已經被刪除的看板頁）
        # 所以需要乾淨起點的測試先回首頁：前往 trello.com，登入後會自動導向首頁 /u/使用者/boards
        self.driver.goto("https://trello.com/")
        self.driver.expect_url_in_page(r".*/u/.*/boards.*")

    def open_board_from_home(self, board_name):
        # 從首頁點看板方塊進入看板（不靠搜尋列，讓其他測試不會因為搜尋功能壞掉而跟著失敗）
        self.go_to_home()
        self.board_operator_operator.click_board_tile(board_name)
        self.driver.expect_url_in_page(r".*/b/.*")

    def verify_board_created(self, board_name):
        # 用 UI 確認看板建立成功：目前在看板頁（網址 /b/...），而且上方顯示的看板名稱就是剛才輸入的名稱
        self.driver.expect_url_in_page(r".*/b/.*")
        actual_name = self.board_operator_operator.get_board_name_text()
        assert actual_name == board_name, f"看板名稱不符：預期 {board_name}，實際 {actual_name}"
