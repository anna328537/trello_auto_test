from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 看板內頁（網址 /b/...）：看板名稱、列表、列表上的卡片
# 只操作本頁的元素：點開卡片之後的卡片詳情視窗交給 CardDetailOperator（由 Service 串接）
# 針對特定列表的操作，參數都帶 list_name，用列表名稱限定在哪一個列表裡
class BoardDetailLocator:
    # ===== 看板名稱 =====
    # 看板載入完成後，上方會顯示看板名稱
    @staticmethod
    def board_name_display(board_name: str) -> CoreLocator:
        return CoreLocator(name=f'board_name_display({board_name})',
                           xpath=f'//*[@data-testid="board-name-display" and normalize-space(.)="{board_name}"]')

    # 上方顯示的看板名稱（不限定名稱，用來讀取文字做檢查）
    board_name_header = CoreLocator(name='board_name_header', xpath='//*[@data-testid="board-name-display"]')

    # ===== 看板：修改名稱 =====
    # 點上方的看板名稱後，會變成這個輸入框
    board_name_input = CoreLocator(name='board_name_input', xpath='//*[@data-testid="board-name-input"]')

    # ===== 看板：刪除（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解
    #   - 「…」顯示選單、「關閉看板」兩個按鈕沒有 data-testid，文字 / aria-label 又會隨介面語言改變
    #   - 改用相對位置定位的話，Trello 改版調整按鈕順序就會點錯按鈕
    # 刪除流程要先點這兩個按鈕才走得下去，所以後面用不到的確認、永久刪除、首頁檢查（在 BoardsLocator）也一併註解
    # # 看板右上角「…」顯示選單：「分享」按鈕後面第一個有 aria-expanded 的按鈕
    # board_menu_button = CoreLocator(name='board_menu_button',
    #                                 xpath='//*[@data-testid="board-share-button"]/following::button[@aria-expanded][1]')
    # # 選單裡的「關閉看板」：「檢舉不當使用」按鈕前面的那一個按鈕
    # board_menu_close_board_button = CoreLocator(name='board_menu_close_board',
    #                                             xpath='//*[@data-testid="board-menu-report-abuse-button"]/preceding::button[1]')
    # close_board_confirm_button = CoreLocator(name='close_board_confirm', xpath='//*[@data-testid="popover-close-board-confirm"]')
    # # 看板關閉後，選單裡才會出現「永久刪除看板」
    # delete_board_button = CoreLocator(name='delete_board', xpath='//*[@data-testid="close-board-delete-board-button"]')
    # delete_board_confirm_button = CoreLocator(name='delete_board_confirm',
    #                                           xpath='//*[@data-testid="close-board-delete-board-confirm-button"]')

    # ===== 列表 / 卡片 =====
    create_new_list_button = CoreLocator(name='list',xpath='//*[@data-testid="list-composer-button"]')
    # 既有列表的標題也用 list-name-textarea（在 list-header 底下），會一次找到多個元素；
    # 「新增列表」的輸入框在 <form> 裡，用 form 限定範圍才會唯一
    input_list_name = CoreLocator(name='list_name',xpath='//form//*[@data-testid="list-name-textarea"]')
    create_list = CoreLocator(name='create_list',xpath='//*[@data-testid="list-composer-add-list-button"]')
    # 「新增列表」輸入框旁邊的 X（取消列表編輯）
    list_composer_cancel_button = CoreLocator(name='list_composer_cancel',xpath='//*[@data-testid="list-composer-cancel-button"]')
    add_new_card_button = CoreLocator(name='add_card', xpath='//*[@data-testid="list-card-composer-add-card-button"]')
    # 這個對應外面那層的"新增卡片"按鈕
    add_new_card_button_title = CoreLocator(name='add_card_title', xpath='//*[@data-testid="list-add-card-button"]')
    input_card_name = CoreLocator(name='card_name', xpath='//*[@data-testid="list-card-composer-textarea"]')

    # 看板上每個列表都有自己的「新增卡片」按鈕，所以要用列表名稱限定在哪一個列表裡
    # 列表標題的 textarea aria-label 就是列表名稱（使用者自訂的資料，不受介面語言影響）
    @staticmethod
    def _list_scope(list_name: str) -> str:
        return f'//*[@data-testid="list"][.//*[@data-testid="list-name-textarea" and @aria-label="{list_name}"]]'

    # 已經存到伺服器的列表：data-list-id 不是暫時的 Optimistic_ 開頭
    @staticmethod
    def saved_list(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'saved_list({list_name})',
                           xpath='//*[@data-testid="list-wrapper"][not(starts-with(@data-list-id, "Optimistic_"))]'
                                 f'[.//*[@data-testid="list-name-textarea" and @aria-label="{list_name}"]]')

    # 已經存到伺服器的卡片：data-card-id 不是暫時的 Optimistic_ 開頭
    @staticmethod
    def saved_card(list_name: str, card_name: str) -> CoreLocator:
        return CoreLocator(name=f'saved_card({card_name})',
                           xpath=BoardDetailLocator._list_scope(list_name)
                                 + '//*[@data-testid="trello-card"][not(starts-with(@data-card-id, "Optimistic_"))]'
                                 f'[.//*[@data-testid="card-name" and normalize-space(.)="{card_name}"]]')

    @staticmethod
    def add_new_card_button_title_in_list(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'add_card_title({list_name})',
                           xpath=BoardDetailLocator._list_scope(list_name) + '//*[@data-testid="list-add-card-button"]')

    @staticmethod
    def input_card_name_in_list(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'card_name({list_name})',
                           xpath=BoardDetailLocator._list_scope(list_name) + '//*[@data-testid="list-card-composer-textarea"]')

    @staticmethod
    def add_new_card_button_in_list(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'add_card({list_name})',
                           xpath=BoardDetailLocator._list_scope(list_name) + '//*[@data-testid="list-card-composer-add-card-button"]')

    # 列表上的卡片（點它會打開卡片詳情視窗）
    @staticmethod
    def card(card_name: str) -> CoreLocator:
        return  CoreLocator(name=card_name, xpath=f'//*[@data-testid="card-name" and contains(text(), "{card_name}")]')

    # ===== 列表：讀取、修改名稱 =====
    # 列表標題 <h2 data-testid="list-name">：點它才會進入編輯（textarea 被 h2 蓋住，直接點 textarea 點不到）
    @staticmethod
    def list_title(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'list_title({list_name})',
                           xpath=BoardDetailLocator._list_scope(list_name) + '//*[@data-testid="list-name"]')

    # 列表標題的編輯框：aria-label 就是目前的列表名稱
    @staticmethod
    def list_title_textarea(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'list_title_textarea({list_name})',
                           xpath=BoardDetailLocator._list_scope(list_name) + '//*[@data-testid="list-name-textarea"]')

    # ===== 列表：封存（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解
    #   - 「確定嗎？系統將封存此列表」的「封存列表」確認按鈕沒有 data-testid，文字又會隨介面語言改變
    #   - 改用「彈窗裡唯一沒有 aria-label 的按鈕」定位的話，Trello 改版在彈窗加按鈕就會點錯
    # 封存流程最後一定要按這個確認按鈕，所以前面的「…」列表動作、「封存這個列表」也一併註解
    # # 列表右上角「…」列表動作
    # @staticmethod
    # def list_edit_menu_button(list_name: str) -> CoreLocator:
    #     return CoreLocator(name=f'list_edit_menu({list_name})',
    #                        xpath=BoardDetailLocator._list_scope(list_name) + '//*[@data-testid="list-edit-menu-button"]')
    #
    # list_archive_button = CoreLocator(name='list_archive', xpath='//*[@data-testid="list-actions-archive-list-button"]')
    # # 「封存列表」確認按鈕：同一個彈窗裡另外兩個按鈕（返回、關閉）都有 aria-label，所以用「沒有 aria-label 的按鈕」定位
    # list_archive_confirm_button = CoreLocator(name='list_archive_confirm',
    #                                           xpath='//*[@data-testid="list-actions-popover"]//button[not(@aria-label)]')


class BoardDetailOperator(CorePage[PlaywrightDriver]):
    # ===== 看板 =====
    def wait_board_page_url(self):
        # 進入看板後網址會變成 /b/...，等網址變了才算進到看板內頁
        self._driver.expect_url_in_page(r".*/b/.*")

    def wait_board_loaded(self, board_name):
        # find_element 預設會等元素出現（visible）
        # 1. 上方顯示看板名稱：代表進入的是剛建立的這個看板
        self._driver.find_element(BoardDetailLocator.board_name_display(board_name))
        # 2. 新看板沒有列表，載入完成後會自動打開「新增列表」輸入框；看板名稱會比輸入框早出現，所以兩個都要等
        self._driver.find_element(BoardDetailLocator.input_list_name)

    # ===== 列表 / 卡片 =====
    def click_add_list_button(self):
        self._driver.find_element(BoardDetailLocator.create_new_list_button).click()

    def input_list_name(self, list_name):
        self._driver.find_element(BoardDetailLocator.input_list_name).fill(list_name)

    def click_create_new_list_button(self):
        self._driver.find_element(BoardDetailLocator.create_list).click()

    def close_list_composer(self):
        # 建立列表後「新增列表」輸入框會繼續開著，接著點列表標題時焦點會跑進這個輸入框，
        # 輸入的新名稱 + Enter 就變成「再新增一個列表」，原本的列表沒有改名
        # 輸入框裡還會跳出「從 Jira 新增列表」提示（關閉 / 試用）蓋住畫面：按 Esc 沒用、用 click 點 X 也會被擋住
        # 所以用 dispatch_click 直接對 X 送出點擊事件，再等輸入框消失
        self._driver.find_element(BoardDetailLocator.list_composer_cancel_button).dispatch_click()
        self._driver.find_element(BoardDetailLocator.input_list_name, wait_until_element=False).wait_hidden()

    def add_new_card(self):
        self._driver.find_element(BoardDetailLocator.add_new_card_button).click()

    def add_new_card_title(self):
        self._driver.find_element(BoardDetailLocator.add_new_card_button_title).click()

    def input_card_name(self, card_name):
        self._driver.find_element(BoardDetailLocator.input_card_name).fill(card_name)

    def wait_list_saved(self, list_name):
        # find_element 預設會等元素出現（visible），出現就代表列表已換成正式 ID
        self._driver.find_element(BoardDetailLocator.saved_list(list_name))

    def wait_list_name_gone(self, list_name):
        # 等畫面上不再有這個名稱的列表（例如改名後等舊名稱消失）
        # 改名送出後畫面會先顯示新名稱，伺服器回應後再重新渲染，中間可能短暫還看得到舊名稱，所以要等，不能立刻檢查
        self._driver.find_element(BoardDetailLocator.saved_list(list_name), wait_until_element=False).wait_hidden()

    def wait_card_saved(self, list_name, card_name):
        # find_element 預設會等元素出現（visible），出現就代表卡片已換成正式 ID
        self._driver.find_element(BoardDetailLocator.saved_card(list_name, card_name))

    # ===== 給 verify 用：讀取畫面狀態，不做判斷（assert 寫在 Service 層） =====
    def wait_board_name_shown(self, board_name):
        # 等上方顯示的看板名稱變成 board_name，最多等預設 timeout；等不到不拋錯（由 Service 讀實際文字後 assert，錯誤訊息比較清楚）
        # 剛進看板頁時名稱區塊已經出現但文字還是空的，不等的話會讀到空字串
        try:
            self._driver.find_element(BoardDetailLocator.board_name_display(board_name))
        except PlaywrightTimeoutError:
            pass

    def get_board_name_text(self):
        # 讀取上方顯示的看板名稱
        return self._driver.find_element(BoardDetailLocator.board_name_header).get_text_content()

    def is_list_saved(self, list_name):
        # 畫面上是否有這個列表，而且已換成正式 ID（已存到伺服器）
        return self._driver.find_element(BoardDetailLocator.saved_list(list_name), wait_until_element=False).is_visible()

    def is_card_saved(self, list_name, card_name):
        # 指定列表裡是否有這張卡片，而且已換成正式 ID（已存到伺服器）
        return self._driver.find_element(BoardDetailLocator.saved_card(list_name, card_name), wait_until_element=False).is_visible()

    def is_list_composer_open(self):
        # 「新增列表」輸入框是否已經打開（不等待，直接看現在的狀態）
        # 新看板載入完、或剛建完一個列表時，輸入框會自動打開 / 保持打開，這時不用再點「新增列表」
        return self._driver.find_element(BoardDetailLocator.input_list_name, wait_until_element=False).is_visible()

    def is_card_composer_open_in_list(self, list_name):
        # 指定列表的「新增卡片」輸入框是否已經打開（不等待，直接看現在的狀態）
        # 連續新增卡片時，送出後輸入框會保持打開、外層「新增卡片」按鈕會被隱藏，這時不用再點外層按鈕
        return self._driver.find_element(BoardDetailLocator.input_card_name_in_list(list_name), wait_until_element=False).is_visible()

    def add_new_card_title_in_list(self, list_name):
        self._driver.find_element(BoardDetailLocator.add_new_card_button_title_in_list(list_name)).click()

    def input_card_name_in_list(self, list_name, card_name, timeout=None):
        self._driver.find_element(BoardDetailLocator.input_card_name_in_list(list_name), timeout=timeout).fill(card_name)

    def add_new_card_in_list(self, list_name, timeout=None):
        self._driver.find_element(BoardDetailLocator.add_new_card_button_in_list(list_name), timeout=timeout).click()

    def click_card(self, card_name):
        # 點列表上的卡片，會打開卡片詳情視窗（之後的操作在 CardDetailOperator）
        self._driver.find_element(BoardDetailLocator.card(card_name=card_name)).click()

    def wait_card_removed(self, list_name, card_name):
        # 等卡片從列表上消失（find_element 預設是等「出現」，這裡要等「消失」，所以關掉預設等待、改用 wait_hidden）
        self._driver.find_element(BoardDetailLocator.saved_card(list_name, card_name), wait_until_element=False).wait_hidden()

    # ===== 看板：修改名稱 =====
    def input_board_title(self, new_board_name):
        # 點上方看板名稱 → 變成輸入框 → 輸入新名稱 → Enter 儲存
        self._driver.find_element(BoardDetailLocator.board_name_header).click()
        self._driver.find_element(BoardDetailLocator.board_name_input).fill(new_board_name)
        self._driver.press_key("Enter")
        # 等上方顯示新名稱，代表已儲存
        self._driver.find_element(BoardDetailLocator.board_name_display(new_board_name))

    # ===== 看板：刪除（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解（見 BoardDetailLocator 的說明）
    # def click_board_menu(self):
    #     self._driver.find_element(BoardDetailLocator.board_menu_button).click()
    #
    # def click_board_menu_close_board(self):
    #     self._driver.find_element(BoardDetailLocator.board_menu_close_board_button).click()
    #
    # def click_close_board_confirm(self):
    #     self._driver.find_element(BoardDetailLocator.close_board_confirm_button).click()
    #     # 確認後彈窗會關閉，等「關閉」確認按鈕消失再往下（看板已關閉）
    #     self._driver.find_element(BoardDetailLocator.close_board_confirm_button, wait_until_element=False).wait_hidden()
    #
    # def click_delete_board(self):
    #     self._driver.find_element(BoardDetailLocator.delete_board_button).click()
    #
    # def click_delete_board_confirm(self):
    #     self._driver.find_element(BoardDetailLocator.delete_board_confirm_button).click()

    # ===== 列表：讀取、修改名稱 =====
    def get_list_title_text(self, list_name):
        # 讀取列表標題顯示的文字
        return self._driver.find_element(BoardDetailLocator.list_title(list_name)).get_text_content()

    def input_list_title(self, list_name, new_list_name):
        # 點列表標題 → 變成編輯框 → 輸入新名稱 → Enter 儲存
        self._driver.find_element(BoardDetailLocator.list_title(list_name)).click()
        self._driver.find_element(BoardDetailLocator.list_title_textarea(list_name)).fill(new_list_name)
        # 輸入後編輯框的 aria-label 會變成新名稱，原本的定位就找不到了，所以 Enter 用鍵盤按，不從元素按
        self._driver.press_key("Enter")

    # ===== 列表：封存（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解（見 BoardDetailLocator 的說明）
    # def click_list_edit_menu(self, list_name):
    #     self._driver.find_element(BoardDetailLocator.list_edit_menu_button(list_name)).click()
    #
    # def click_list_archive(self):
    #     self._driver.find_element(BoardDetailLocator.list_archive_button).click()
    #
    # def click_list_archive_confirm(self):
    #     self._driver.find_element(BoardDetailLocator.list_archive_confirm_button).click()
    #
    # def wait_list_removed(self, list_name):
    #     # 等列表從看板上消失（find_element 預設是等「出現」，這裡要等「消失」，所以關掉預設等待、改用 wait_hidden）
    #     self._driver.find_element(BoardDetailLocator.saved_list(list_name), wait_until_element=False).wait_hidden()
