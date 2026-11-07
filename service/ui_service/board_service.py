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

    def verify_board_created(self, board_name):
        # 用 UI 確認看板建立成功：目前在看板頁（網址 /b/...），而且上方顯示的看板名稱就是剛才輸入的名稱
        self.driver.expect_url_in_page(r".*/b/.*")
        actual_name = self.board_operator_operator.get_board_name_text()
        assert actual_name == board_name, f"看板名稱不符：預期 {board_name}，實際 {actual_name}"
