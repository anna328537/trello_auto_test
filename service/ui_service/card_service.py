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
