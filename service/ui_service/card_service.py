import allure

from common.logger import logger
from page_object.pages.board.board_operator_page import BoardOperatorPageOperator, BoardOperatorPageLocator
from service.ui_service.components_service import ComponentsService


# 卡片相關的 UI 操作
# 命名規則：動作_對象_..._and_verify（見 ComponentsService 上方說明）
class CardService(ComponentsService):
    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver
        self.board_operator_operator = BoardOperatorPageOperator(driver)

    # 因須知道是哪個list要create crad 所以改由下方function 實作 def create_card_in_list_and_verify
    # def create_card(self, card_name = None):
    #     if card_name is None:
    #         card_name = "test_card"
    #     # 這個對應外面那層的"新增卡片"按鈕
    #     self.board_operator_operator.add_new_card_title()
    #     self.board_operator_operator.input_card_name(card_name)
    #     # 這個對應裡面那層的"新增卡片"按鈕
    #     self.board_operator_operator.add_new_card()

    # ===== Create：在指定列表新增卡片 =====
    @allure.step('UI 在列表 {list_name} 建立 Card {card_name}')
    def create_card_in_list_and_verify(self, list_name, card_name="test_card", attempts=2):
        with allure.step(f'在列表「{list_name}」新增 Card「{card_name}」，等 Card 存到伺服器'):
            # 彈窗可能在任何時候跳出來，處理器點「關閉」時點在輸入框外，Trello 會把卡片輸入框收起來
            # 所以輸入框被收掉時，重新打開再做一次（最多 attempts 次）
            for attempt in range(1, attempts + 1):
                try:
                    # 連續新增卡片時，送出後輸入框會保持打開、外層「新增卡片」按鈕會被隱藏
                    # 所以跟新增列表一樣：輸入框沒開才去點外層按鈕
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
        with allure.step('檢查 Card 在列表裡，而且已存到伺服器'):
            assert self.board_operator_operator.is_card_saved(list_name, card_name), \
                f"列表 {list_name} 裡找不到已儲存的卡片：{card_name}"

    # ===== Read：點開卡片讀取內容 =====
    @allure.step('UI 打開 Card {card_name}，確認視窗上的名稱')
    def open_card_and_verify_detail(self, card_name):
        with allure.step(f'點開 Card「{card_name}」→ 讀取 Card 視窗上的名稱 → 關閉 Card'):
            self.board_operator_operator.click_card(card_name)
            actual_name = self.board_operator_operator.get_card_back_title_text()
            # 先關卡片再 assert：就算檢查失敗，也不會讓卡片視窗一直開著影響後面的步驟
            self.board_operator_operator.close_card_by_esc()
        with allure.step('檢查 Card 視窗上的名稱就是這張 Card'):
            assert actual_name == card_name, f"卡片視窗的名稱不符：預期 {card_name}，實際 {actual_name}"

    # ===== Update：修改卡片名稱 =====
    @allure.step('UI 把 Card {card_name} 改名為 {new_card_name}')
    def update_card_name_and_verify(self, list_name, card_name, new_card_name):
        with allure.step(f'點開 Card「{card_name}」→ 點標題輸入「{new_card_name}」→ Enter 儲存 → 關閉 Card'):
            self.board_operator_operator.click_card(card_name)
            self.board_operator_operator.input_card_back_title(new_card_name)
            self.board_operator_operator.close_card_by_esc()
            # 等列表上的卡片換成新名稱再往下（畫面上顯示新名稱，代表已存到伺服器）
            self.board_operator_operator.wait_card_saved(list_name, new_card_name)
        with allure.step('檢查列表上已換成新名稱，而且舊名稱的 Card 不見了'):
            assert self.board_operator_operator.is_card_saved(list_name, new_card_name), \
                f"列表 {list_name} 裡找不到改名後的卡片：{new_card_name}"
            assert not self.board_operator_operator.is_card_saved(list_name, card_name), \
                f"列表 {list_name} 裡還有改名前的卡片：{card_name}"

    # ===== Delete：刪除卡片 =====
    @allure.step('UI 刪除 Card {card_name}')
    def delete_card_and_verify(self, list_name, card_name):
        with allure.step(f'點開 Card「{card_name}」→「動作」→「封存」→「刪除」→ 確認'):
            # Trello 要先封存才能刪除
            self.board_operator_operator.click_card(card_name)
            self.board_operator_operator.click_card_back_actions()
            self.board_operator_operator.click_card_back_archive()
            self.board_operator_operator.click_card_back_delete()
            self.board_operator_operator.click_popover_confirm()
            # 刪除後卡片視窗會關閉、回到看板頁（網址 /b/...），再等卡片從列表上消失
            self.driver.expect_url_in_page(r".*/b/.*")
            self.board_operator_operator.wait_card_removed(list_name, card_name)
        with allure.step('檢查列表上已經沒有這張 Card'):
            self._verify_card_not_in_list(list_name, card_name)

    # ===== Re-Read：重新整理後再讀一次 =====
    @allure.step('UI 重新整理看板，確認 Card {card_name} 已刪除')
    def reload_board_and_verify_card_deleted(self, list_name, card_name):
        # 跟 delete_card_and_verify 的檢查不同：重新整理會重新向伺服器讀取看板資料，
        # 可以確認卡片是真的從伺服器刪掉，而不只是畫面上暫時不見
        with allure.step('重新整理看板頁，等列表重新載入'):
            self.driver.refresh()
            self.driver.expect_url_in_page(r".*/b/.*")
            self.board_operator_operator.wait_list_saved(list_name)
        with allure.step(f'檢查列表「{list_name}」裡找不到 Card「{card_name}」'):
            self._verify_card_not_in_list(list_name, card_name)

    def _verify_card_not_in_list(self, list_name, card_name):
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
    @allure.step('UI 幫 Card {card_name} 新增 {color} 標籤')
    def add_card_label_and_verify(self, card_name, color):
        with allure.step(f'點開 Card「{card_name}」→「新增」→「標籤」→ 點 {color} → 關閉彈窗和 Card'):
            self.board_operator_operator.click_card(card_name)
            self._open_add_to_card_item(self.board_operator_operator.click_card_back_labels)
            self.board_operator_operator.click_label_checkbox(color)
            self.board_operator_operator.close_label_popover(color)
            self.board_operator_operator.close_card_by_esc()
        with allure.step(f'重新打開 Card，檢查標籤區塊裡有 {color} 標籤'):
            self.board_operator_operator.click_card(card_name)
            has_label = self.board_operator_operator.is_card_back_label_visible(color)
            # 先關卡片再 assert：就算檢查失敗，也不會讓卡片視窗一直開著
            self.board_operator_operator.close_card_by_esc()
            assert has_label, f"卡片 {card_name} 找不到 {color} 標籤"

    # ===== 日期 =====
    @allure.step('UI 幫 Card {card_name} 設定期限 {due_date} {due_time}')
    def add_card_due_date_and_verify(self, card_name, due_date, due_time, expected_texts):
        # expected_texts 是期限文字裡應該要有的片段（例如 ["11月14日", "12:00"]），由測試依日期算出來
        with allure.step(f'點開 Card「{card_name}」→「新增」→「日期」→ 輸入 {due_date} {due_time} →「儲存」→ 關閉 Card'):
            self.board_operator_operator.click_card(card_name)
            self._open_add_to_card_item(self.board_operator_operator.click_card_back_due_date)
            self.board_operator_operator.input_due_date(due_date)
            self.board_operator_operator.input_due_time(due_time)
            self.board_operator_operator.click_save_date()
            self.board_operator_operator.close_card_by_esc()
        with allure.step(f'重新打開 Card，檢查期限顯示 {"、".join(expected_texts)}'):
            # 讀取卡片上顯示的期限文字（例如「11月14日 下午12:00」）
            self.board_operator_operator.click_card(card_name)
            badge_text = self.board_operator_operator.get_due_date_badge_text()
            self.board_operator_operator.close_card_by_esc()
            for text in expected_texts:
                assert text in badge_text, f"卡片 {card_name} 的期限不符：應包含 {text}，實際顯示 {badge_text}"

    # ===== 待辦清單 =====
    # 沒有 _and_verify：待辦清單的定位故意寫錯（見 BoardOperatorPageLocator.card_back_checklist_button），
    # 這個方法一定會在點選項時失敗，走不到檢查；如果之後改成正確定位，再補上檢查並改名成 add_card_checklist_and_verify
    @allure.step('UI 幫 Card {card_name} 新增待辦清單')
    def add_card_checklist(self, card_name):
        with allure.step(f'點開 Card「{card_name}」→「新增」→「待辦清單」'):
            self.board_operator_operator.click_card(card_name)
            self._open_add_to_card_item(self.board_operator_operator.click_card_back_checklist)

    # ===== 描述 =====
    @allure.step('UI 幫 Card {card_name} 新增描述')
    def add_card_desc_and_verify(self, card_name, card_desc):
        with allure.step(f'點開 Card「{card_name}」→ 點描述 → 輸入描述 →「儲存」→ 關閉 Card'):
            self.board_operator_operator.click_card(card_name)
            self.board_operator_operator.click_description()
            self.board_operator_operator.input_description(card_desc)
            self.board_operator_operator.save_button()
            self.board_operator_operator.close_card_by_esc()
        with allure.step('重新打開 Card，檢查顯示的描述就是剛才輸入的內容'):
            # 重新打開才能確認是「已儲存」的內容，不是編輯器裡還沒送出的文字
            self.board_operator_operator.click_card(card_name)
            actual_desc = (self.board_operator_operator.get_description_text() or "").strip()
            # 先關卡片再 assert：就算檢查失敗，也不會讓卡片視窗一直開著影響下一個測試
            self.board_operator_operator.close_card_by_esc()
            assert actual_desc == card_desc, f"卡片 {card_name} 的描述不符：預期 {card_desc}，實際 {actual_desc}"
