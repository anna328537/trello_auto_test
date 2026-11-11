from common.logger import logger
from page_object.pages.board.board_operator_page import BoardOperatorPageOperator, BoardOperatorPageLocator
from service.ui_service.components_service import ComponentsService


# 卡片相關的 UI 操作
class CardService(ComponentsService):
    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver
        self.board_operator_operator = BoardOperatorPageOperator(driver)

    # 因須知道是哪個list要create crad 所以改由下方function 實作 def create_card_in_list
    # def create_card(self, card_name = None):
    #     if card_name is None:
    #         card_name = "test_card"
    #     # 這個對應外面那層的"新增卡片"按鈕
    #     self.board_operator_operator.add_new_card_title()
    #     self.board_operator_operator.input_card_name(card_name)
    #     # 這個對應裡面那層的"新增卡片"按鈕
    #     self.board_operator_operator.add_new_card()

    def create_card_in_list(self, list_name, card_name="test_card", attempts=2):
        # 彈窗可能在任何時候跳出來，處理器點「關閉」時點在輸入框外，Trello 會把卡片輸入框收起來
        # 所以輸入框被收掉時，重新打開再做一次（最多 attempts 次）
        for attempt in range(1, attempts + 1):
            try:
                # 連續新增卡片時，送出後輸入框會保持打開、外層「新增卡片」按鈕會被隱藏
                # 所以跟 create_list 一樣：輸入框沒開才去點外層按鈕
                field = self.driver.find_element(BoardOperatorPageLocator.input_card_name_in_list(list_name), wait_until_element=False)
                if not field.is_visible():
                    # 外層：指定列表底下的「新增卡片」
                    self.board_operator_operator.add_new_card_title_in_list(list_name)
                # 輸入框若被收掉，5 秒內就會判定失敗、進入重試，不用等預設的 15 秒
                self.board_operator_operator.input_card_name_in_list(list_name, card_name, timeout=5000)
                # 內層：輸入框下方的「新增卡片」送出按鈕
                self.board_operator_operator.add_new_card_in_list(list_name, timeout=5000)
                break
            except Exception:
                if attempt == attempts:
                    raise
                logger.info('[Service] 卡片輸入框被收起來了，重新建立卡片 %s（第 %d 次）', card_name, attempt + 1)
        # 跟列表一樣：剛送出的卡片先用暫時 ID（Optimistic_Card_...），伺服器存好才換成正式 ID
        # 太快建下一張，伺服器同時收到好幾個請求，卡片順序會亂掉；所以等這張存好再往下
        # （放在重試迴圈外：卡片已經送出了，這一步失敗不能重送，否則會多建一張）
        self.board_operator_operator.wait_card_saved(list_name, card_name)

    def verify_card_in_list(self, list_name, card_name):
        # 用 UI 確認卡片在指定的列表裡，而且已存到伺服器（卡片已換成正式 ID）
        assert self.board_operator_operator.is_card_saved(list_name, card_name), \
            f"列表 {list_name} 裡找不到已儲存的卡片：{card_name}"

    # ===== Read：點開卡片讀取內容 =====
    def verify_card_detail(self, card_name):
        # 用 UI 確認點開卡片後，卡片視窗上方顯示的名稱就是這張卡片
        self.board_operator_operator.click_card(card_name)
        actual_name = self.board_operator_operator.get_card_back_title_text()
        # 先關卡片再 assert：就算檢查失敗，也不會讓卡片視窗一直開著影響後面的步驟
        self.board_operator_operator.close_card_by_esc()
        assert actual_name == card_name, f"卡片視窗的名稱不符：預期 {card_name}，實際 {actual_name}"

    # ===== Update：修改卡片名稱 =====
    def update_card_name(self, list_name, card_name, new_card_name):
        # 點開卡片 → 點標題輸入新名稱 → Enter 儲存 → Esc 關閉卡片
        self.board_operator_operator.click_card(card_name)
        self.board_operator_operator.input_card_back_title(new_card_name)
        self.board_operator_operator.close_card_by_esc()
        # 等列表上的卡片換成新名稱再往下（畫面上顯示新名稱，代表已存到伺服器）
        self.board_operator_operator.wait_card_saved(list_name, new_card_name)

    def verify_card_updated(self, list_name, card_name, new_card_name):
        # 用 UI 確認列表上的卡片已改成新名稱，而且舊名稱的卡片不見了
        assert self.board_operator_operator.is_card_saved(list_name, new_card_name), \
            f"列表 {list_name} 裡找不到改名後的卡片：{new_card_name}"
        assert not self.board_operator_operator.is_card_saved(list_name, card_name), \
            f"列表 {list_name} 裡還有改名前的卡片：{card_name}"

    # ===== Delete：刪除卡片 =====
    def delete_card(self, list_name, card_name):
        # 點開卡片 →「動作」→「封存」→「刪除」→ 確認「刪除」（Trello 要先封存才能刪除）
        self.board_operator_operator.click_card(card_name)
        self.board_operator_operator.click_card_back_actions()
        self.board_operator_operator.click_card_back_archive()
        self.board_operator_operator.click_card_back_delete()
        self.board_operator_operator.click_popover_confirm()
        # 刪除後卡片視窗會關閉、回到看板頁（網址 /b/...），再等卡片從列表上消失
        self.driver.expect_url_in_page(r".*/b/.*")
        self.board_operator_operator.wait_card_removed(list_name, card_name)

    def verify_card_deleted(self, list_name, card_name):
        # 用 UI 確認列表上已經沒有這張卡片
        assert not self.board_operator_operator.is_card_saved(list_name, card_name), \
            f"列表 {list_name} 裡還找得到已刪除的卡片：{card_name}"

    # ===== 卡片視窗：「新增」→ 新增至卡片選單 =====
    def _open_add_to_card_item(self, click_item, attempts=2):
        # 點「新增」打開選單，再點選單裡的選項（click_item 是 Operator 的點擊方法，例如 click_card_back_labels）
        # 選單打開時可能剛好跳出功能介紹彈窗，處理器關彈窗時會把選單一起關掉，所以選項找不到時重新打開選單再試一次
        for attempt in range(1, attempts + 1):
            self.board_operator_operator.click_card_back_add_to_card()
            try:
                # 選項找不到時 5 秒內就判定失敗、進入重試，不用等預設的 15 秒
                click_item(timeout=5000)
                return
            except Exception:
                if attempt == attempts:
                    raise
                logger.info('[Service] 新增至卡片選單被關掉了，重新打開（第 %d 次）', attempt + 1)

    # ===== 標籤 =====
    def add_card_label(self, card_name, color):
        # 點開卡片 →「新增」→「標籤」→ 點指定顏色 → Esc 關標籤彈窗 → Esc 關卡片
        self.board_operator_operator.click_card(card_name)
        self._open_add_to_card_item(self.board_operator_operator.click_card_back_labels)
        self.board_operator_operator.click_label_checkbox(color)
        self.board_operator_operator.close_label_popover(color)
        self.board_operator_operator.close_card_by_esc()

    def verify_card_label(self, card_name, color):
        # 用 UI 確認標籤有存進去：重新打開卡片，看標籤區塊裡有沒有這個顏色的標籤
        self.board_operator_operator.click_card(card_name)
        has_label = self.board_operator_operator.is_card_back_label_visible(color)
        # 先關卡片再 assert：就算檢查失敗，也不會讓卡片視窗一直開著
        self.board_operator_operator.close_card_by_esc()
        assert has_label, f"卡片 {card_name} 找不到 {color} 標籤"

    # ===== 日期 =====
    def add_card_due_date(self, card_name, due_date, due_time):
        # 點開卡片 →「新增」→「日期」→ 輸入期限日期、時間 →「儲存」→ Esc 關卡片
        self.board_operator_operator.click_card(card_name)
        self._open_add_to_card_item(self.board_operator_operator.click_card_back_due_date)
        self.board_operator_operator.input_due_date(due_date)
        self.board_operator_operator.input_due_time(due_time)
        self.board_operator_operator.click_save_date()
        self.board_operator_operator.close_card_by_esc()

    def verify_card_due_date(self, card_name, expected_texts):
        # 用 UI 確認期限有存進去：重新打開卡片，讀取卡片上顯示的期限文字（例如「11月14日 下午12:00」）
        # expected_texts 是期限文字裡應該要有的片段（例如 ["11月14日", "12:00"]），由測試依日期算出來
        self.board_operator_operator.click_card(card_name)
        badge_text = self.board_operator_operator.get_due_date_badge_text()
        self.board_operator_operator.close_card_by_esc()
        for text in expected_texts:
            assert text in badge_text, f"卡片 {card_name} 的期限不符：應包含 {text}，實際顯示 {badge_text}"

    # ===== 待辦清單 =====
    def add_card_checklist(self, card_name):
        # 點開卡片 →「新增」→「待辦清單」
        # 注意：待辦清單的定位故意寫錯（見 BoardOperatorPageLocator.card_back_checklist_button），這一步會失敗
        self.board_operator_operator.click_card(card_name)
        self._open_add_to_card_item(self.board_operator_operator.click_card_back_checklist)

    def add_card_desc(self, card_name, card_desc):
        self.board_operator_operator.click_card(card_name)
        self.board_operator_operator.click_description()
        self.board_operator_operator.input_description(card_desc)
        self.board_operator_operator.save_button()
        self.board_operator_operator.close_card_by_esc()

    def verify_card_desc(self, card_name, card_desc):
        # 用 UI 確認描述有存進去：卡片關掉後重新打開，看描述區塊顯示的文字是不是剛才輸入的
        # （重新打開才能確認是「已儲存」的內容，不是編輯器裡還沒送出的文字）
        self.board_operator_operator.click_card(card_name)
        actual_desc = (self.board_operator_operator.get_description_text() or "").strip()
        # 先關卡片再 assert：就算檢查失敗，也不會讓卡片視窗一直開著影響下一個測試
        self.board_operator_operator.close_card_by_esc()
        assert actual_desc == card_desc, f"卡片 {card_name} 的描述不符：預期 {card_desc}，實際 {actual_desc}"
