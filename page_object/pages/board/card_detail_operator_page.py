from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 卡片詳情視窗（在看板內頁點開卡片後，網址 /c/...）：標題、描述、標籤、日期、待辦清單、刪除、關閉
# 只操作本頁的元素：點開卡片在 BoardDetailOperator.click_card，關閉後回到看板內頁的操作交給 BoardDetailOperator（由 Service 串接）
class CardDetailLocator:
    # ===== 描述 =====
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


class CardDetailOperator(CorePage[PlaywrightDriver]):
    # ===== 描述 =====
    def click_description(self):
        self._driver.find_element(CardDetailLocator.add_description_button).click()

    def input_description(self,description):
        self._driver.find_element(CardDetailLocator.input_description).fill(description)

    def save_button(self):
        self._driver.find_element(CardDetailLocator.save_button).click()

    def get_description_text(self):
        # 讀取卡片視窗裡顯示的描述文字（find_element 會先等描述區塊出現）
        return self._driver.find_element(CardDetailLocator.description_content).get_text_content()

    # ===== 卡片視窗：讀取、修改名稱、刪除 =====
    def get_card_back_title_text(self):
        # 讀取卡片視窗上方的卡片名稱
        # <h2 id="card-back-name"> 是給螢幕閱讀器用的隱藏元素（畫面上看到的是標題輸入框），等「出現」會一直等不到
        # 所以先等標題輸入框出現（代表卡片視窗已載入），再關掉預設等待讀 h2 的文字（隱藏元素也讀得到文字）
        self._driver.find_element(CardDetailLocator.card_back_title_input)
        return self._driver.find_element(CardDetailLocator.card_back_title, wait_until_element=False).get_text_content()

    def input_card_back_title(self, new_card_name):
        # 點標題進入編輯 → 輸入新名稱 → 按 Enter 儲存
        title = self._driver.find_element(CardDetailLocator.card_back_title_input)
        title.click()
        title.fill(new_card_name)
        title.press("Enter")

    def click_card_back_actions(self):
        self._driver.find_element(CardDetailLocator.card_back_actions_button).click()

    def click_card_back_archive(self):
        self._driver.find_element(CardDetailLocator.card_back_archive_button).click()

    def click_card_back_delete(self):
        self._driver.find_element(CardDetailLocator.card_back_delete_button).click()

    def click_popover_confirm(self):
        self._driver.find_element(CardDetailLocator.popover_confirm_button).click()

    # ===== 卡片視窗：「新增」→ 新增至卡片選單 =====
    def click_card_back_add_to_card(self):
        self._driver.find_element(CardDetailLocator.card_back_add_to_card_button).click()

    def click_card_back_labels(self, timeout=None):
        self._driver.find_element(CardDetailLocator.card_back_labels_button, timeout=timeout).click()

    def click_card_back_due_date(self, timeout=None):
        self._driver.find_element(CardDetailLocator.card_back_due_date_button, timeout=timeout).click()

    def click_card_back_checklist(self, timeout=None):
        self._driver.find_element(CardDetailLocator.card_back_checklist_button, timeout=timeout).click()

    # ===== 標籤 =====
    def click_label_checkbox(self, color):
        self._driver.find_element(CardDetailLocator.label_checkbox(color)).click()

    def close_label_popover(self, color):
        # 標籤彈窗是從「新增至卡片」選單點進去的：按 Esc 會關掉標籤彈窗，但可能回到「新增至卡片」選單
        # 1. 按 Esc，等剛才點的標籤選項消失，確認標籤彈窗關了
        self._driver.press_key("Escape")
        self._driver.find_element(CardDetailLocator.label_checkbox(color), wait_until_element=False).wait_hidden()
        # 2. 如果回到了「新增至卡片」選單，再按一次 Esc 關掉它；不然下一次 Esc 只會關選單，卡片視窗關不掉
        menu_item = self._driver.find_element(CardDetailLocator.card_back_labels_button, wait_until_element=False)
        if menu_item.is_visible():
            self._driver.press_key("Escape")
            menu_item.wait_hidden()

    def is_card_back_label_visible(self, color):
        # 卡片視窗的標籤區塊裡是否有這個顏色的標籤（find_element 預設會等元素 visible，等不到就回傳 False）
        try:
            self._driver.find_element(CardDetailLocator.card_back_label(color))
            return True
        except Exception:
            return False

    # ===== 日期 =====
    def input_due_date(self, due_date):
        # 不按 Enter：在日期欄位按 Enter 會直接送出表單，時間就來不及設定
        self._driver.find_element(CardDetailLocator.due_date_field).fill(due_date)

    def input_due_time(self, due_time):
        # 時間是下拉選單，輸入「12:00」後會篩選出「中午12:00」，按 Enter 選取
        time_field = self._driver.find_element(CardDetailLocator.due_time_field)
        time_field.click()
        time_field.fill(due_time)
        time_field.press("Enter")

    def click_save_date(self):
        self._driver.find_element(CardDetailLocator.save_date_button).click()
        # 儲存後日期彈窗會自動關閉，等「儲存」按鈕消失再往下
        self._driver.find_element(CardDetailLocator.save_date_button, wait_until_element=False).wait_hidden()

    def get_due_date_badge_text(self):
        # 讀取卡片視窗上顯示的期限，例如「11月14日 下午12:00」
        return self._driver.find_element(CardDetailLocator.due_date_badge).get_text_content()

    # ===== 關閉卡片 =====
    def close_card_btn(self):
        self._driver.find_element(CardDetailLocator.close_card_btn).click()

    def close_card_by_esc(self):
        # 關閉按鈕沒有 data-testid，只有 aria-label（繁體「關閉對話」/ 簡體「关闭对话框」），會有多國語問題
        # 改用 Esc 鍵關閉卡片視窗，不依賴任何介面文字
        # 剛按完儲存時描述編輯器還沒收起來，這時按 Esc 只會作用在編輯器上，卡片不會關
        # 所以先等「儲存」按鈕消失（編輯器已收起）再按 Esc
        # find_element 預設會等元素「出現」，這裡要等「消失」，所以關掉預設等待、改用 wait_hidden
        self._driver.find_element(CardDetailLocator.save_button, wait_until_element=False).wait_hidden()
        self._driver.press_key("Escape")
        # 卡片開著時網址是 /c/...，關閉後會回到看板 /b/...，用網址確認真的關掉了
        # 這裡只是確認「關閉」這個動作完成，不在看板內頁做任何操作
        self._driver.expect_url_in_page(r".*/b/.*")
