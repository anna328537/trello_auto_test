from datetime import date, timedelta

import allure

from utilities.allure_helper import attach_screenshot

# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入


# ===== 卡片（Card）基本操作：完整 CRUD，全部用 UI =====
# 前置條件：ui_temp_board fixture 用 API 建一個暫時看板、用網址打開（每個測試各自一個），測試結束後用 API 刪除
# 每個測試都不依賴其他測試，可以單獨執行
@allure.feature("Trello UI Test")
@allure.story("卡片 CRUD")
class TestTrelloCard:
    # 原本的 test_card_crud_flow 搬到這裡（曾改名 test_full_crud_flow），並在最後加上 Re-Read 步驟；現在改名成 test_card_full_crud_flow，跟看板、列表的 CRUD 測試名稱區分
    @allure.title('完整 CRUD 流程')
    @allure.description('走一輪 Create → Read → Update → Delete → Re-Read')
    @allure.severity(allure.severity_level.BLOCKER)
    def test_card_full_crud_flow(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                            list_name, card_name, new_card_name):
        # 前置條件：放卡片用的列表
        get_list_service.create_list_and_verify(list_name=list_name)

        # Create
        get_card_service.create_card_in_list_and_verify(list_name=list_name, card_name=card_name)
        attach_screenshot(get_driver, "screen_shot/card_crud_create.png", "Create 後的列表")

        # Read
        get_card_service.open_card_and_verify_detail(card_name=card_name)

        # Update
        get_card_service.update_card_name_and_verify(list_name=list_name, card_name=card_name, new_card_name=new_card_name)
        attach_screenshot(get_driver, "screen_shot/card_crud_update.png", "Update 後的列表")

        # Delete
        get_card_service.delete_card_and_verify(list_name=list_name, card_name=new_card_name)
        attach_screenshot(get_driver, "screen_shot/card_crud_delete.png", "Delete 後的列表")

        # Re-Read：重新整理看板頁，向伺服器重新讀一次，確認卡片是真的刪掉了
        get_card_service.reload_board_and_verify_card_deleted(list_name=list_name, card_name=new_card_name)


# ===== 卡片視窗「新增」→ 新增至卡片：標籤、日期、待辦清單，全部用 UI =====
# 前置條件：ui_temp_board 用 API 建暫時看板、用網址打開（測完用 API 刪除），再用 UI 建列表和卡片
# 每個測試都不依賴其他測試，可以單獨執行
@allure.feature("Trello UI Test")
@allure.story("在 Card 內新增 標籤、日期、待辦清單")
class TestCardUI:
    # ===== 共用前置條件：UI 建立列表和卡片 =====
    # 標籤、日期、待辦清單三個測試都要先有一張卡片
    def create_list_and_card(self, get_list_service, get_card_service, list_name, card_name):
        get_list_service.create_list_and_verify(list_name=list_name)
        get_card_service.create_card_in_list_and_verify(list_name=list_name, card_name=card_name)

    # ===== 標籤：點開卡片「新增」→「標籤」→ 加上藍色標籤 =====
    @allure.title('Trello Card 新增標籤')
    @allure.description('透過 卡片視窗「新增」→「標籤」幫 Card 加上指定顏色的標籤（預設藍色）')
    @allure.severity(allure.severity_level.NORMAL)
    def test_add_card_label(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                            list_name, card_name, label_color):
        self.create_list_and_card(get_list_service, get_card_service, list_name, card_name)

        get_card_service.add_card_label_and_verify(card_name=card_name, color=label_color)
        attach_screenshot(get_driver, "screen_shot/card_label_added.png", "加上標籤後的列表")

    # ===== 日期：點開卡片「新增」→「日期」→ 期限設為 3 天後中午 12 點 =====
    @allure.title('Trello Card 設定期限')
    @allure.description('透過 卡片視窗「新增」→「日期」把 Card 期限設為 N 天後的指定時間（預設 3 天後中午 12 點）')
    @allure.severity(allure.severity_level.NORMAL)
    def test_add_card_due_date(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                               list_name, card_name, days_later, due_time):
        self.create_list_and_card(get_list_service, get_card_service, list_name, card_name)

        # 期限日期：今天往後 days_later 天；日期欄位的格式是 YYYY/M/D
        due = date.today() + timedelta(days=days_later)
        due_date = f"{due.year}/{due.month}/{due.day}"
        # 期限文字會隨介面語言改變（目前是繁體中文，例如「11月14日 下午12:00」），換語言時這裡的「月、日」也要跟著改
        expected_texts = [f"{due.month}月{due.day}日", due_time]

        get_card_service.add_card_due_date_and_verify(card_name=card_name, due_date=due_date, due_time=due_time,
                                                      expected_texts=expected_texts)
        attach_screenshot(get_driver, "screen_shot/card_due_date_added.png", "設定期限後的列表")

    # ===== 待辦清單：點開卡片「新增」→「待辦清單」（故意定位失敗） =====
    # 待辦清單按鈕的定位故意寫錯（見 BoardOperatorPageLocator.card_back_checklist_button），這個測試會失敗
    @allure.title('Trello Card 新增待辦清單（故意定位失敗）')
    @allure.description('透過 卡片視窗「新增」→「待辦清單」；定位故意寫錯，用來看 allure 報告怎麼呈現失敗的測試')
    @allure.severity(allure.severity_level.NORMAL)
    def test_add_card_checklist(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                                list_name, card_name):
        self.create_list_and_card(get_list_service, get_card_service, list_name, card_name)

        # 這一步會因為定位錯誤而失敗，報告上會標在這個步驟
        get_card_service.add_card_checklist(card_name=card_name)
        attach_screenshot(get_driver, "screen_shot/card_checklist_added.png", "新增待辦清單後的畫面")
