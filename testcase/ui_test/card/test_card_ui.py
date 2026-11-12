from datetime import date, timedelta

import pytest
import allure

from utilities.allure_helper import attach_screenshot
from utilities.yaml_reader import YamlReader


ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')

# TestTrelloCard：建立並刪除、更新名稱、完整 CRUD 的測試資料
card_create_case = ui_yaml_data.get('ui_card_create_cases')
card_update_case = ui_yaml_data.get('ui_card_update_cases')
card_crud_case = ui_yaml_data.get('ui_card_crud_cases')
# 標籤、日期、待辦清單的測試資料
card_label_case = ui_yaml_data.get('ui_card_label_cases')
card_due_date_case = ui_yaml_data.get('ui_card_due_date_cases')
card_checklist_case = ui_yaml_data.get('ui_card_checklist_cases')


# ===== 卡片（Card）基本操作：建立、刪除、更新、完整 CRUD，全部用 UI =====
# 前置條件：ui_temp_board fixture 用 UI 建一個暫時看板（每個測試各自一個），測試結束後用 API 刪除
# 老師的範例參數是 trello_service、list_id（API 的寫法）；這裡是 UI 測試，所以改用 UI 的 fixture：
#   ui_temp_board 建看板、get_list_service 建列表（取代 list_id）、get_card_service 操作卡片（取代 trello_service）
# 每個測試都不依賴其他測試，可以單獨執行
# allure.step：測試裡每個動作和檢查都包成一個步驟，報告上可以看到完整執行過程，失敗時也能直接看到是哪一步出錯
#   外層步驟寫在測試裡，是主要流程（例如「建立 Card」）
#   內層的「操作」「檢查」子步驟寫在 Service 的 xxx_and_verify 方法裡，報告上會自動接在外層步驟底下
@allure.feature("Trello UI Test")
@allure.story("卡片 CRUD")
class TestTrelloCard:
    @allure.title('建立並刪除 Trello Card')
    @allure.description('驗證 Card 能被建立、並能被刪除')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("list_name, card_name",
                             [pytest.param(c["list_name"], c["card_name"]) for c in card_create_case])
    def test_create_card(self, get_driver, ui_temp_board, get_list_service, get_card_service, list_name, card_name):
        with allure.step(f'前置條件：建立列表「{list_name}」'):
            # 放卡片用的列表
            get_list_service.create_list_and_verify(list_name=list_name)

        with allure.step('建立 Card'):
            get_card_service.create_card_in_list_and_verify(list_name=list_name, card_name=card_name)
            attach_screenshot(get_driver, "screen_shot/card_created_then_delete.png", "建立後的列表")

        with allure.step('刪除 Card'):
            get_card_service.delete_card_and_verify(list_name=list_name, card_name=card_name)
            attach_screenshot(get_driver, "screen_shot/card_deleted.png", "刪除後的列表")

    @allure.title('更新 Trello Card 名稱')
    @allure.description('驗證 Card 名稱能被更新，更新後舊名稱不見，最後刪除 Card')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("list_name, card_name, new_card_name",
                             [pytest.param(c["list_name"], c["card_name"], c["new_card_name"]) for c in card_update_case])
    def test_update_card(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                         list_name, card_name, new_card_name):
        with allure.step(f'前置條件：建立列表「{list_name}」'):
            get_list_service.create_list_and_verify(list_name=list_name)

        with allure.step('建立原始 Card'):
            get_card_service.create_card_in_list_and_verify(list_name=list_name, card_name=card_name)

        with allure.step(f'更新 Card 名稱為「{new_card_name}」'):
            get_card_service.update_card_name_and_verify(list_name=list_name, card_name=card_name, new_card_name=new_card_name)
            attach_screenshot(get_driver, "screen_shot/card_name_updated.png", "更新名稱後的列表")

        with allure.step('刪除 Card'):
            get_card_service.delete_card_and_verify(list_name=list_name, card_name=new_card_name)

    # 原本的 test_card_crud_flow 搬到這裡（曾改名 test_full_crud_flow），並在最後加上 Re-Read 步驟；現在改名成 test_card_full_crud_flow，跟看板、列表的 CRUD 測試名稱區分
    @allure.title('完整 CRUD 流程')
    @allure.description('走一輪 Create → Read → Update → Delete → Re-Read')
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.parametrize("list_name, card_name, new_card_name",
                             [pytest.param(c["list_name"], c["card_name"], c["new_card_name"]) for c in card_crud_case])
    def test_card_full_crud_flow(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                            list_name, card_name, new_card_name):
        with allure.step('完整 CRUD 流程'):
            with allure.step(f'前置條件：建立列表「{list_name}」'):
                get_list_service.create_list_and_verify(list_name=list_name)

            with allure.step('Create'):
                get_card_service.create_card_in_list_and_verify(list_name=list_name, card_name=card_name)
                attach_screenshot(get_driver, "screen_shot/card_crud_create.png", "Create 後的列表")

            with allure.step('Read'):
                get_card_service.open_card_and_verify_detail(card_name=card_name)

            with allure.step('Update'):
                get_card_service.update_card_name_and_verify(list_name=list_name, card_name=card_name, new_card_name=new_card_name)
                attach_screenshot(get_driver, "screen_shot/card_crud_update.png", "Update 後的列表")

            with allure.step('Delete'):
                get_card_service.delete_card_and_verify(list_name=list_name, card_name=new_card_name)
                attach_screenshot(get_driver, "screen_shot/card_crud_delete.png", "Delete 後的列表")

            with allure.step('Re-Read'):
                # 重新整理看板頁，向伺服器重新讀一次，確認卡片是真的刪掉了
                get_card_service.reload_board_and_verify_card_deleted(list_name=list_name, card_name=new_card_name)


# ===== 卡片視窗「新增」→ 新增至卡片：標籤、日期、待辦清單，全部用 UI =====
# 前置條件：ui_temp_board 用 UI 建暫時看板（測完用 API 刪除），再用 UI 建列表和卡片
# 每個測試都不依賴其他測試，可以單獨執行
# allure：class 上放 feature、story（分組用）；title、description、severity 放在每個測試上
@allure.feature("Trello UI Test")
@allure.story("在 Card 內新增 標籤、日期、待辦清單")
class TestCardUI:
    # ===== 共用前置條件：UI 建立列表和卡片 =====
    # 標籤、日期、待辦清單三個測試都要先有一張卡片
    # 包成 allure.step，三個測試的報告都會記錄這段前置條件
    def create_list_and_card(self, get_list_service, get_card_service, list_name, card_name):
        with allure.step(f'前置條件：建立列表「{list_name}」和 Card「{card_name}」'):
            get_list_service.create_list_and_verify(list_name=list_name)
            get_card_service.create_card_in_list_and_verify(list_name=list_name, card_name=card_name)

    # ===== 標籤：點開卡片「新增」→「標籤」→ 加上藍色標籤 =====
    @allure.title('Trello Card 新增標籤')
    @allure.description('透過 卡片視窗「新增」→「標籤」幫 Card 加上指定顏色的標籤（預設藍色）')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("list_name, card_name, label_color",
                             [pytest.param(c["list_name"], c["card_name"], c["label_color"]) for c in card_label_case])
    def test_add_card_label(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                            list_name, card_name, label_color):
        self.create_list_and_card(get_list_service, get_card_service, list_name, card_name)

        with allure.step(f'新增 {label_color} 標籤'):
            get_card_service.add_card_label_and_verify(card_name=card_name, color=label_color)
            attach_screenshot(get_driver, "screen_shot/card_label_added.png", "加上標籤後的列表")

    # ===== 日期：點開卡片「新增」→「日期」→ 期限設為 3 天後中午 12 點 =====
    @allure.title('Trello Card 設定期限')
    @allure.description('透過 卡片視窗「新增」→「日期」把 Card 期限設為 N 天後的指定時間（預設 3 天後中午 12 點）')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("list_name, card_name, days_later, due_time",
                             [pytest.param(c["list_name"], c["card_name"], c["days_later"], c["due_time"]) for c in card_due_date_case])
    def test_add_card_due_date(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                               list_name, card_name, days_later, due_time):
        self.create_list_and_card(get_list_service, get_card_service, list_name, card_name)

        # 期限日期：今天往後 days_later 天；日期欄位的格式是 YYYY/M/D
        due = date.today() + timedelta(days=days_later)
        due_date = f"{due.year}/{due.month}/{due.day}"
        # 期限文字會隨介面語言改變（目前是繁體中文，例如「11月14日 下午12:00」），換語言時這裡的「月、日」也要跟著改
        expected_texts = [f"{due.month}月{due.day}日", due_time]

        with allure.step(f'設定期限為 {days_later} 天後（{due_date}）{due_time}'):
            get_card_service.add_card_due_date_and_verify(card_name=card_name, due_date=due_date, due_time=due_time,
                                                          expected_texts=expected_texts)
            attach_screenshot(get_driver, "screen_shot/card_due_date_added.png", "設定期限後的列表")

    # ===== 待辦清單：點開卡片「新增」→「待辦清單」（故意定位失敗） =====
    # 待辦清單按鈕的定位故意寫錯（見 BoardOperatorPageLocator.card_back_checklist_button），這個測試會失敗
    # 用來看 allure 報告怎麼呈現失敗的測試；@allure.severity 標記測試的重要程度，報告可以依嚴重程度篩選
    @allure.title('Trello Card 新增待辦清單（故意定位失敗）')
    @allure.description('透過 卡片視窗「新增」→「待辦清單」；定位故意寫錯，用來看 allure 報告怎麼呈現失敗的測試')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("list_name, card_name",
                             [pytest.param(c["list_name"], c["card_name"]) for c in card_checklist_case])
    def test_add_card_checklist(self, get_driver, ui_temp_board, get_list_service, get_card_service,
                                list_name, card_name):
        self.create_list_and_card(get_list_service, get_card_service, list_name, card_name)

        with allure.step('新增待辦清單'):
            # 這一步會因為定位錯誤而失敗，報告上會標在這個步驟
            get_card_service.add_card_checklist(card_name=card_name)
            attach_screenshot(get_driver, "screen_shot/card_checklist_added.png", "新增待辦清單後的畫面")
