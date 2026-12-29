from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 看板總覽頁（首頁，網址 /u/使用者/boards）
# 只操作本頁的元素：點了看板方塊之後進入看板內頁，接下來的操作交給 BoardDetailOperator（由 Service 串接）
class BoardsLocator:
    # 首頁（/u/使用者/boards）上的看板方塊：<a href="/b/..." title="看板名稱">
    # 首頁不同區塊（例如最近瀏覽、工作區）會有同一個看板的方塊，會找到多個，所以取第 1 個
    # {board_name} 是預留的位置，使用時用 dump(board_name=...) 帶入看板名稱
    board_tile = CoreLocator(name='board_tile({board_name})', xpath='(//a[@title="{board_name}" and starts-with(@href, "/b/")])[1]')

    # ===== 看板：刪除後的首頁檢查（先註解） =====
    # 看板刪除流程的定位容易壞先註解（見 BoardDetailLocator 的說明），刪除後才用得到的首頁檢查也一併註解
    # # 首頁上任一個看板方塊：用來確認首頁的看板清單已經載入，再去判斷某個看板「不在」清單裡
    # any_board_tile = CoreLocator(name='any_board_tile', xpath='(//a[@title and starts-with(@href, "/b/")])[1]')


class BoardsOperator(CorePage[PlaywrightDriver]):
    def open_home_page(self, home_url):
        self._driver.goto(home_url)

    def wait_boards_page_url(self):
        # 首頁網址是 /u/使用者/boards，等網址變了才算到了首頁
        self._driver.expect_url_in_page(r".*/u/.*/boards.*")

    def click_board_tile(self, board_name):
        self._driver.find_element(BoardsLocator.board_tile.dump(board_name=board_name)).click()

    # ===== 看板：刪除後的首頁檢查（先註解） =====
    # def wait_home_boards_loaded(self):
    #     # 等首頁至少出現一個看板方塊，代表看板清單已經載入（工作區固定有 anna_auto_test 這類既有看板）
    #     self._driver.find_element(BoardsLocator.any_board_tile)
    #
    # def is_board_tile_visible(self, board_name):
    #     # 首頁上是否有這個看板的方塊（不等待：要判斷「不在」時，等待只會白白等到逾時）
    #     return self._driver.find_element(BoardsLocator.board_tile.dump(board_name=board_name), wait_until_element=False).is_visible()
