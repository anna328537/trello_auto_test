from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


class BoardOperatorPageLocator:
    # ===== UI 建立看板 =====
    # 用上方導覽列的「建立」按鈕（每個頁面都有），不用看板列表頁的「建立新看板」方塊（只有在看板列表頁才有）
    header_create_menu_button = CoreLocator(name='header_create', xpath='//*[@data-testid="header-create-menu-button"]')
    create_board_button = CoreLocator(name='create_board', xpath='//*[@data-testid="create-board-button"]')
    input_board_name = CoreLocator(name='board_name', xpath='//*[@data-testid="create-board-title-input"]')
    create_board_submit_button = CoreLocator(name='create_board_submit', xpath='//*[@data-testid="create-board-submit-button"]')

    # 看板載入完成後，上方會顯示看板名稱
    @staticmethod
    def board_name_display(board_name: str) -> CoreLocator:
        return CoreLocator(name=f'board_name_display({board_name})',
                           xpath=f'//*[@data-testid="board-name-display" and normalize-space(.)="{board_name}"]')

    # 上方顯示的看板名稱（不限定名稱，用來讀取文字做檢查）
    board_name_header = CoreLocator(name='board_name_header', xpath='//*[@data-testid="board-name-display"]')

    # ===== 列表 / 卡片 =====
    create_new_list_button = CoreLocator(name='list',xpath='//*[@data-testid="list-composer-button"]')
    # 既有列表的標題也用 list-name-textarea（在 list-header 底下），會一次找到多個元素；
    # 「新增列表」的輸入框在 <form> 裡，用 form 限定範圍才會唯一
    input_list_name = CoreLocator(name='list_name',xpath='//form//*[@data-testid="list-name-textarea"]')
    create_list = CoreLocator(name='create_list',xpath='//*[@data-testid="list-composer-add-list-button"]')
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
                           xpath=BoardOperatorPageLocator._list_scope(list_name)
                                 + '//*[@data-testid="trello-card"][not(starts-with(@data-card-id, "Optimistic_"))]'
                                 f'[.//*[@data-testid="card-name" and normalize-space(.)="{card_name}"]]')

    @staticmethod
    def add_new_card_button_title_in_list(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'add_card_title({list_name})',
                           xpath=BoardOperatorPageLocator._list_scope(list_name) + '//*[@data-testid="list-add-card-button"]')

    @staticmethod
    def input_card_name_in_list(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'card_name({list_name})',
                           xpath=BoardOperatorPageLocator._list_scope(list_name) + '//*[@data-testid="list-card-composer-textarea"]')

    @staticmethod
    def add_new_card_button_in_list(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'add_card({list_name})',
                           xpath=BoardOperatorPageLocator._list_scope(list_name) + '//*[@data-testid="list-card-composer-add-card-button"]')
    @staticmethod
    def card(card_name: str) -> CoreLocator:
        return  CoreLocator(name=card_name, xpath=f'//*[@data-testid="card-name" and contains(text(), "{card_name}")]')
    add_description_button = CoreLocator(name='description', xpath='//*[@data-testid="description-button"]')
    input_description = CoreLocator(name='description', xpath='//*[@id="ak-editor-textarea"]/p')
    save_button = CoreLocator(name='save',xpath='//*[@data-testid="description-save-button"]')
    # 描述儲存後，卡片視窗裡顯示描述內容的區塊
    description_content = CoreLocator(name='description_content', xpath='//*[@data-testid="description-content-area"]')
    close_card_btn = CoreLocator(name='close', xpath='//*[@id="overlay-contents"]//button[@aria-label="关闭对话框"]')

class BoardOperatorPageOperator(CorePage[PlaywrightDriver]):
    def click_header_create_button(self):
        self._driver.find_element(BoardOperatorPageLocator.header_create_menu_button).click()

    def click_create_board_button(self):
        self._driver.find_element(BoardOperatorPageLocator.create_board_button).click()

    def input_board_name(self, board_name):
        self._driver.find_element(BoardOperatorPageLocator.input_board_name).fill(board_name)

    def click_create_board_submit_button(self):
        self._driver.find_element(BoardOperatorPageLocator.create_board_submit_button).click()

    def wait_board_loaded(self, board_name):
        # find_element 預設會等元素出現（visible）
        # 1. 上方顯示看板名稱：代表進入的是剛建立的這個看板
        self._driver.find_element(BoardOperatorPageLocator.board_name_display(board_name))
        # 2. 新看板沒有列表，載入完成後會自動打開「新增列表」輸入框；看板名稱會比輸入框早出現，所以兩個都要等
        self._driver.find_element(BoardOperatorPageLocator.input_list_name)

    def click_add_list_button(self):
        self._driver.find_element(BoardOperatorPageLocator.create_new_list_button).click()

    def input_list_name(self, list_name):
        self._driver.find_element(BoardOperatorPageLocator.input_list_name).fill(list_name)

    def click_create_new_list_button(self):
        self._driver.find_element(BoardOperatorPageLocator.create_list).click()

    def add_new_card(self):
        self._driver.find_element(BoardOperatorPageLocator.add_new_card_button).click()

    def add_new_card_title(self):
        self._driver.find_element(BoardOperatorPageLocator.add_new_card_button_title).click()

    def input_card_name(self, card_name):
        self._driver.find_element(BoardOperatorPageLocator.input_card_name).fill(card_name)

    def wait_list_saved(self, list_name):
        # find_element 預設會等元素出現（visible），出現就代表列表已換成正式 ID
        self._driver.find_element(BoardOperatorPageLocator.saved_list(list_name))

    def wait_card_saved(self, list_name, card_name):
        # find_element 預設會等元素出現（visible），出現就代表卡片已換成正式 ID
        self._driver.find_element(BoardOperatorPageLocator.saved_card(list_name, card_name))

    # ===== 給 verify 用：讀取畫面狀態，不做判斷（assert 寫在 Service 層） =====
    def get_board_name_text(self):
        # 讀取上方顯示的看板名稱
        return self._driver.find_element(BoardOperatorPageLocator.board_name_header).get_text_content()

    def is_list_saved(self, list_name):
        # 畫面上是否有這個列表，而且已換成正式 ID（已存到伺服器）
        return self._driver.find_element(BoardOperatorPageLocator.saved_list(list_name), wait_until_element=False).is_visible()

    def is_card_saved(self, list_name, card_name):
        # 指定列表裡是否有這張卡片，而且已換成正式 ID（已存到伺服器）
        return self._driver.find_element(BoardOperatorPageLocator.saved_card(list_name, card_name), wait_until_element=False).is_visible()

    def add_new_card_title_in_list(self, list_name):
        self._driver.find_element(BoardOperatorPageLocator.add_new_card_button_title_in_list(list_name)).click()

    def input_card_name_in_list(self, list_name, card_name, timeout=None):
        self._driver.find_element(BoardOperatorPageLocator.input_card_name_in_list(list_name), timeout=timeout).fill(card_name)

    def add_new_card_in_list(self, list_name, timeout=None):
        self._driver.find_element(BoardOperatorPageLocator.add_new_card_button_in_list(list_name), timeout=timeout).click()

    def click_card(self, card_name):
        self._driver.find_element(BoardOperatorPageLocator.card(card_name=card_name)).click()

    def click_description(self):
        self._driver.find_element(BoardOperatorPageLocator.add_description_button).click()

    def input_description(self,description):
        self._driver.find_element(BoardOperatorPageLocator.input_description).fill(description)

    def save_button(self):
        self._driver.find_element(BoardOperatorPageLocator.save_button).click()

    def get_description_text(self):
        # 讀取卡片視窗裡顯示的描述文字（find_element 會先等描述區塊出現）
        return self._driver.find_element(BoardOperatorPageLocator.description_content).get_text_content()

    def close_card_btn(self):
        self._driver.find_element(BoardOperatorPageLocator.close_card_btn).click()

    def close_card_by_esc(self):
        # 關閉按鈕沒有 data-testid，只有 aria-label（繁體「關閉對話」/ 簡體「关闭对话框」），會有多國語問題
        # 改用 Esc 鍵關閉卡片視窗，不依賴任何介面文字
        # 剛按完儲存時描述編輯器還沒收起來，這時按 Esc 只會作用在編輯器上，卡片不會關
        # 所以先等「儲存」按鈕消失（編輯器已收起）再按 Esc
        # find_element 預設會等元素「出現」，這裡要等「消失」，所以關掉預設等待、改用 wait_hidden
        self._driver.find_element(BoardOperatorPageLocator.save_button, wait_until_element=False).wait_hidden()
        self._driver.press_key("Escape")
        # 卡片開著時網址是 /c/...，關閉後會回到看板 /b/...，用網址確認真的關掉了
        self._driver.expect_url_in_page(r".*/b/.*")