from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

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

    # 首頁（/u/使用者/boards）上的看板方塊：<a href="/b/..." title="看板名稱">
    # 首頁不同區塊（例如最近瀏覽、工作區）會有同一個看板的方塊，會找到多個，所以取第 1 個
    @staticmethod
    def board_tile(board_name: str) -> CoreLocator:
        return CoreLocator(name=f'board_tile({board_name})',
                           xpath=f'(//a[@title="{board_name}" and starts-with(@href, "/b/")])[1]')

    # 上方顯示的看板名稱（不限定名稱，用來讀取文字做檢查）
    board_name_header = CoreLocator(name='board_name_header', xpath='//*[@data-testid="board-name-display"]')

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

    # ===== 卡片視窗（點開卡片後）：讀取、修改名稱、刪除 =====
    # 卡片視窗上方的卡片名稱（隱藏元素，給螢幕閱讀器用，只用來讀文字）
    card_back_title = CoreLocator(name='card_back_title', xpath='//*[@id="card-back-name"]')
    # 點卡片名稱後可以直接編輯的輸入框，輸入新名稱後按 Enter 儲存
    card_back_title_input = CoreLocator(name='card_back_title_input', xpath='//*[@data-testid="card-back-title-input"]')
    # 刪除卡片：「動作」→「封存」→「刪除」→ 確認「刪除」（Trello 規定要先封存才能刪除）
    card_back_actions_button = CoreLocator(name='card_back_actions', xpath='//*[@data-testid="card-back-actions-button"]')
    card_back_archive_button = CoreLocator(name='card_back_archive', xpath='//*[@data-testid="card-back-archive-button"]')
    card_back_delete_button = CoreLocator(name='card_back_delete', xpath='//*[@data-testid="card-back-delete-card-button"]')
    popover_confirm_button = CoreLocator(name='popover_confirm', xpath='//*[@data-testid="popover-confirm-button"]')

    # ===== 卡片視窗：標題下方的「新增」→ 新增至卡片選單（標籤、日期、待辦清單…） =====
    # 「新增」按鈕沒有 data-testid，只能用 aria-label（繁體「新增至卡片」，會隨介面語言改變）
    # 卡片視窗上方的固定標題列也有一個「新增」，但它是 aria-hidden 的隱藏按鈕，所以用 aria-label 才不會抓到它
    card_back_add_to_card_button = CoreLocator(name='card_back_add_to_card',
                                               xpath='//*[@role="dialog"]//button[@aria-label="新增至卡片"]')
    # 選單裡的選項都有 data-testid，不受語言影響
    card_back_labels_button = CoreLocator(name='card_back_labels', xpath='//*[@data-testid="card-back-labels-button"]')
    card_back_due_date_button = CoreLocator(name='card_back_due_date', xpath='//*[@data-testid="card-back-due-date-button"]')
    # 待辦清單：這裡「故意」寫錯 data-testid（正確的是 card-back-checklist-button），讓測試定位失敗
    # 用來練習 allure 報告怎麼呈現失敗的測試（@allure.severity），要讓它通過時改回正確的 data-testid 即可
    card_back_checklist_button = CoreLocator(name='card_back_checklist',
                                             xpath='//*[@data-testid="card-back-checklist-button-wrong"]')

    # ===== 標籤 =====
    # 標籤彈窗裡每個顏色是一個 checkbox，用 data-color（green、yellow、orange、red、purple、blue）選顏色，不受語言影響
    @staticmethod
    def label_checkbox(color: str) -> CoreLocator:
        return CoreLocator(name=f'label_checkbox({color})',
                           xpath=f'//label[@data-testid="clickable-checkbox"][.//span[@data-testid="card-label" and @data-color="{color}"]]')

    # 加上標籤後，卡片視窗會出現標籤區塊，裡面有該顏色的標籤
    @staticmethod
    def card_back_label(color: str) -> CoreLocator:
        return CoreLocator(name=f'card_back_label({color})',
                           xpath=f'//*[@data-testid="card-back-labels-container"]//*[@data-testid="card-label" and @data-color="{color}"]')

    # ===== 日期 =====
    # 「期限」的日期欄位，格式 YYYY/M/D
    due_date_field = CoreLocator(name='due_date_field', xpath='//*[@data-testid="due-date-field"]')
    # 「期限」的時間欄位：沒有 data-testid，aria-label「時間」又會隨語言改變
    # 所以用結構定位：期限日期欄位後面的第一個下拉輸入框（combobox）
    due_time_field = CoreLocator(name='due_time_field',
                                 xpath='//input[@data-testid="due-date-field"]/following::input[@role="combobox"][1]')
    save_date_button = CoreLocator(name='save_date', xpath='//*[@data-testid="save-date-button"]')
    # 儲存後卡片視窗會顯示期限，例如「11月14日 下午12:00」
    due_date_badge = CoreLocator(name='due_date_badge', xpath='//*[@data-testid="due-date-badge-with-date-range-picker"]')

    # ===== 看板：修改名稱 =====
    # 點上方的看板名稱後，會變成這個輸入框
    board_name_input = CoreLocator(name='board_name_input', xpath='//*[@data-testid="board-name-input"]')

    # ===== 看板：刪除（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解
    #   - 「…」顯示選單、「關閉看板」兩個按鈕沒有 data-testid，文字 / aria-label 又會隨介面語言改變
    #   - 改用相對位置定位的話，Trello 改版調整按鈕順序就會點錯按鈕
    # 刪除流程要先點這兩個按鈕才走得下去，所以後面用不到的確認、永久刪除、首頁檢查也一併註解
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
    # # 首頁上任一個看板方塊：用來確認首頁的看板清單已經載入，再去判斷某個看板「不在」清單裡
    # any_board_tile = CoreLocator(name='any_board_tile', xpath='(//a[@title and starts-with(@href, "/b/")])[1]')

    # ===== 列表：讀取、修改名稱 =====
    # 列表標題 <h2 data-testid="list-name">：點它才會進入編輯（textarea 被 h2 蓋住，直接點 textarea 點不到）
    @staticmethod
    def list_title(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'list_title({list_name})',
                           xpath=BoardOperatorPageLocator._list_scope(list_name) + '//*[@data-testid="list-name"]')

    # 列表標題的編輯框：aria-label 就是目前的列表名稱
    @staticmethod
    def list_title_textarea(list_name: str) -> CoreLocator:
        return CoreLocator(name=f'list_title_textarea({list_name})',
                           xpath=BoardOperatorPageLocator._list_scope(list_name) + '//*[@data-testid="list-name-textarea"]')

    # ===== 列表：封存（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解
    #   - 「確定嗎？系統將封存此列表」的「封存列表」確認按鈕沒有 data-testid，文字又會隨介面語言改變
    #   - 改用「彈窗裡唯一沒有 aria-label 的按鈕」定位的話，Trello 改版在彈窗加按鈕就會點錯
    # 封存流程最後一定要按這個確認按鈕，所以前面的「…」列表動作、「封存這個列表」也一併註解
    # # 列表右上角「…」列表動作
    # @staticmethod
    # def list_edit_menu_button(list_name: str) -> CoreLocator:
    #     return CoreLocator(name=f'list_edit_menu({list_name})',
    #                        xpath=BoardOperatorPageLocator._list_scope(list_name) + '//*[@data-testid="list-edit-menu-button"]')
    #
    # list_archive_button = CoreLocator(name='list_archive', xpath='//*[@data-testid="list-actions-archive-list-button"]')
    # # 「封存列表」確認按鈕：同一個彈窗裡另外兩個按鈕（返回、關閉）都有 aria-label，所以用「沒有 aria-label 的按鈕」定位
    # list_archive_confirm_button = CoreLocator(name='list_archive_confirm',
    #                                           xpath='//*[@data-testid="list-actions-popover"]//button[not(@aria-label)]')

class BoardOperatorPageOperator(CorePage[PlaywrightDriver]):
    def click_header_create_button(self):
        self._driver.find_element(BoardOperatorPageLocator.header_create_menu_button).click()

    def click_create_board_button(self):
        self._driver.find_element(BoardOperatorPageLocator.create_board_button).click()

    def input_board_name(self, board_name):
        self._driver.find_element(BoardOperatorPageLocator.input_board_name).fill(board_name)

    def click_create_board_submit_button(self):
        self._driver.find_element(BoardOperatorPageLocator.create_board_submit_button).click()

    def click_board_tile(self, board_name):
        self._driver.find_element(BoardOperatorPageLocator.board_tile(board_name)).click()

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

    def close_list_composer(self):
        # 建立列表後「新增列表」輸入框會繼續開著，接著點列表標題時焦點會跑進這個輸入框，
        # 輸入的新名稱 + Enter 就變成「再新增一個列表」，原本的列表沒有改名
        # 輸入框裡還會跳出「從 Jira 新增列表」提示（關閉 / 試用）蓋住畫面：按 Esc 沒用、用 click 點 X 也會被擋住
        # 所以用 dispatch_click 直接對 X 送出點擊事件，再等輸入框消失
        self._driver.find_element(BoardOperatorPageLocator.list_composer_cancel_button).dispatch_click()
        self._driver.find_element(BoardOperatorPageLocator.input_list_name, wait_until_element=False).wait_hidden()

    def add_new_card(self):
        self._driver.find_element(BoardOperatorPageLocator.add_new_card_button).click()

    def add_new_card_title(self):
        self._driver.find_element(BoardOperatorPageLocator.add_new_card_button_title).click()

    def input_card_name(self, card_name):
        self._driver.find_element(BoardOperatorPageLocator.input_card_name).fill(card_name)

    def wait_list_saved(self, list_name):
        # find_element 預設會等元素出現（visible），出現就代表列表已換成正式 ID
        self._driver.find_element(BoardOperatorPageLocator.saved_list(list_name))

    def wait_list_name_gone(self, list_name):
        # 等畫面上不再有這個名稱的列表（例如改名後等舊名稱消失）
        # 改名送出後畫面會先顯示新名稱，伺服器回應後再重新渲染，中間可能短暫還看得到舊名稱，所以要等，不能立刻檢查
        self._driver.find_element(BoardOperatorPageLocator.saved_list(list_name), wait_until_element=False).wait_hidden()

    def wait_card_saved(self, list_name, card_name):
        # find_element 預設會等元素出現（visible），出現就代表卡片已換成正式 ID
        self._driver.find_element(BoardOperatorPageLocator.saved_card(list_name, card_name))

    # ===== 給 verify 用：讀取畫面狀態，不做判斷（assert 寫在 Service 層） =====
    def wait_board_name_shown(self, board_name):
        # 等上方顯示的看板名稱變成 board_name，最多等預設 timeout；等不到不拋錯（由 Service 讀實際文字後 assert，錯誤訊息比較清楚）
        # 剛進看板頁時名稱區塊已經出現但文字還是空的，不等的話會讀到空字串
        try:
            self._driver.find_element(BoardOperatorPageLocator.board_name_display(board_name))
        except PlaywrightTimeoutError:
            pass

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

    # ===== 卡片視窗：讀取、修改名稱、刪除 =====
    def get_card_back_title_text(self):
        # 讀取卡片視窗上方的卡片名稱
        # <h2 id="card-back-name"> 是給螢幕閱讀器用的隱藏元素（畫面上看到的是標題輸入框），等「出現」會一直等不到
        # 所以先等標題輸入框出現（代表卡片視窗已載入），再關掉預設等待讀 h2 的文字（隱藏元素也讀得到文字）
        self._driver.find_element(BoardOperatorPageLocator.card_back_title_input)
        return self._driver.find_element(BoardOperatorPageLocator.card_back_title, wait_until_element=False).get_text_content()

    def input_card_back_title(self, new_card_name):
        # 點標題進入編輯 → 輸入新名稱 → 按 Enter 儲存
        title = self._driver.find_element(BoardOperatorPageLocator.card_back_title_input)
        title.click()
        title.fill(new_card_name)
        title.press("Enter")

    def click_card_back_actions(self):
        self._driver.find_element(BoardOperatorPageLocator.card_back_actions_button).click()

    def click_card_back_archive(self):
        self._driver.find_element(BoardOperatorPageLocator.card_back_archive_button).click()

    def click_card_back_delete(self):
        self._driver.find_element(BoardOperatorPageLocator.card_back_delete_button).click()

    def click_popover_confirm(self):
        self._driver.find_element(BoardOperatorPageLocator.popover_confirm_button).click()

    # ===== 卡片視窗：「新增」→ 新增至卡片選單 =====
    def click_card_back_add_to_card(self):
        self._driver.find_element(BoardOperatorPageLocator.card_back_add_to_card_button).click()

    def click_card_back_labels(self, timeout=None):
        self._driver.find_element(BoardOperatorPageLocator.card_back_labels_button, timeout=timeout).click()

    def click_card_back_due_date(self, timeout=None):
        self._driver.find_element(BoardOperatorPageLocator.card_back_due_date_button, timeout=timeout).click()

    def click_card_back_checklist(self, timeout=None):
        self._driver.find_element(BoardOperatorPageLocator.card_back_checklist_button, timeout=timeout).click()

    # ===== 標籤 =====
    def click_label_checkbox(self, color):
        self._driver.find_element(BoardOperatorPageLocator.label_checkbox(color)).click()

    def close_label_popover(self, color):
        # 標籤彈窗是從「新增至卡片」選單點進去的：按 Esc 會關掉標籤彈窗，但可能回到「新增至卡片」選單
        # 1. 按 Esc，等剛才點的標籤選項消失，確認標籤彈窗關了
        self._driver.press_key("Escape")
        self._driver.find_element(BoardOperatorPageLocator.label_checkbox(color), wait_until_element=False).wait_hidden()
        # 2. 如果回到了「新增至卡片」選單，再按一次 Esc 關掉它；不然下一次 Esc 只會關選單，卡片視窗關不掉
        menu_item = self._driver.find_element(BoardOperatorPageLocator.card_back_labels_button, wait_until_element=False)
        if menu_item.is_visible():
            self._driver.press_key("Escape")
            menu_item.wait_hidden()

    def is_card_back_label_visible(self, color):
        # 卡片視窗的標籤區塊裡是否有這個顏色的標籤（find_element 預設會等元素 visible，等不到就回傳 False）
        try:
            self._driver.find_element(BoardOperatorPageLocator.card_back_label(color))
            return True
        except Exception:
            return False

    # ===== 日期 =====
    def input_due_date(self, due_date):
        # 不按 Enter：在日期欄位按 Enter 會直接送出表單，時間就來不及設定
        self._driver.find_element(BoardOperatorPageLocator.due_date_field).fill(due_date)

    def input_due_time(self, due_time):
        # 時間是下拉選單，輸入「12:00」後會篩選出「中午12:00」，按 Enter 選取
        time_field = self._driver.find_element(BoardOperatorPageLocator.due_time_field)
        time_field.click()
        time_field.fill(due_time)
        time_field.press("Enter")

    def click_save_date(self):
        self._driver.find_element(BoardOperatorPageLocator.save_date_button).click()
        # 儲存後日期彈窗會自動關閉，等「儲存」按鈕消失再往下
        self._driver.find_element(BoardOperatorPageLocator.save_date_button, wait_until_element=False).wait_hidden()

    def get_due_date_badge_text(self):
        # 讀取卡片視窗上顯示的期限，例如「11月14日 下午12:00」
        return self._driver.find_element(BoardOperatorPageLocator.due_date_badge).get_text_content()

    def wait_card_removed(self, list_name, card_name):
        # 等卡片從列表上消失（find_element 預設是等「出現」，這裡要等「消失」，所以關掉預設等待、改用 wait_hidden）
        self._driver.find_element(BoardOperatorPageLocator.saved_card(list_name, card_name), wait_until_element=False).wait_hidden()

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

    # ===== 看板：修改名稱 =====
    def input_board_title(self, new_board_name):
        # 點上方看板名稱 → 變成輸入框 → 輸入新名稱 → Enter 儲存
        self._driver.find_element(BoardOperatorPageLocator.board_name_header).click()
        self._driver.find_element(BoardOperatorPageLocator.board_name_input).fill(new_board_name)
        self._driver.press_key("Enter")
        # 等上方顯示新名稱，代表已儲存
        self._driver.find_element(BoardOperatorPageLocator.board_name_display(new_board_name))

    # ===== 看板：刪除（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解（見 BoardOperatorPageLocator 的說明）
    # def click_board_menu(self):
    #     self._driver.find_element(BoardOperatorPageLocator.board_menu_button).click()
    #
    # def click_board_menu_close_board(self):
    #     self._driver.find_element(BoardOperatorPageLocator.board_menu_close_board_button).click()
    #
    # def click_close_board_confirm(self):
    #     self._driver.find_element(BoardOperatorPageLocator.close_board_confirm_button).click()
    #     # 確認後彈窗會關閉，等「關閉」確認按鈕消失再往下（看板已關閉）
    #     self._driver.find_element(BoardOperatorPageLocator.close_board_confirm_button, wait_until_element=False).wait_hidden()
    #
    # def click_delete_board(self):
    #     self._driver.find_element(BoardOperatorPageLocator.delete_board_button).click()
    #
    # def click_delete_board_confirm(self):
    #     self._driver.find_element(BoardOperatorPageLocator.delete_board_confirm_button).click()
    #
    # def wait_home_boards_loaded(self):
    #     # 等首頁至少出現一個看板方塊，代表看板清單已經載入（工作區固定有 anna_auto_test 這類既有看板）
    #     self._driver.find_element(BoardOperatorPageLocator.any_board_tile)
    #
    # def is_board_tile_visible(self, board_name):
    #     # 首頁上是否有這個看板的方塊（不等待：要判斷「不在」時，等待只會白白等到逾時）
    #     return self._driver.find_element(BoardOperatorPageLocator.board_tile(board_name), wait_until_element=False).is_visible()

    # ===== 列表：讀取、修改名稱 =====
    def get_list_title_text(self, list_name):
        # 讀取列表標題顯示的文字
        return self._driver.find_element(BoardOperatorPageLocator.list_title(list_name)).get_text_content()

    def input_list_title(self, list_name, new_list_name):
        # 點列表標題 → 變成編輯框 → 輸入新名稱 → Enter 儲存
        self._driver.find_element(BoardOperatorPageLocator.list_title(list_name)).click()
        self._driver.find_element(BoardOperatorPageLocator.list_title_textarea(list_name)).fill(new_list_name)
        # 輸入後編輯框的 aria-label 會變成新名稱，原本的定位就找不到了，所以 Enter 用鍵盤按，不從元素按
        self._driver.press_key("Enter")

    # ===== 列表：封存（先註解） =====
    # 沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解（見 BoardOperatorPageLocator 的說明）
    # def click_list_edit_menu(self, list_name):
    #     self._driver.find_element(BoardOperatorPageLocator.list_edit_menu_button(list_name)).click()
    #
    # def click_list_archive(self):
    #     self._driver.find_element(BoardOperatorPageLocator.list_archive_button).click()
    #
    # def click_list_archive_confirm(self):
    #     self._driver.find_element(BoardOperatorPageLocator.list_archive_confirm_button).click()
    #
    # def wait_list_removed(self, list_name):
    #     # 等列表從看板上消失（find_element 預設是等「出現」，這裡要等「消失」，所以關掉預設等待、改用 wait_hidden）
    #     self._driver.find_element(BoardOperatorPageLocator.saved_list(list_name), wait_until_element=False).wait_hidden()