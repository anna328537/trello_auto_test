import pytest
import allure

from utilities.allure_helper import attach_screenshot
from utilities.yaml_reader import YamlReader


ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')

# 列表名稱從 yaml 的 ui_list_cases 讀取
list_case = ui_yaml_data.get('ui_list_cases')


# ===== 列表（List）：用 UI 在看板上建立列表 =====
# 前置條件：create_board_by_ui fixture 用 UI 建一個暫時看板（畫面會停在這個看板頁），測試結束後用 API 刪除
# 這個測試只測「建立列表」，不依賴其他測試，可以單獨執行
# allure：class 上放 feature、story（分組用）；title、description、severity 放在每個測試上
@allure.feature("Trello UI Test")
@allure.story("create list by UI")
class TestListUI:
    @allure.title("建立-列表 Create-List")
    @allure.description("透過 點擊建立 List")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("list_name", [pytest.param(c["list_name"]) for c in list_case])
    def test_create_list(self, get_driver, create_board_by_ui, get_list_service, list_name):
        with allure.step(f'建立列表「{list_name}」'):
            with allure.step('點「新增列表」→ 輸入列表名稱 →「新增列表」，等列表存到伺服器'):
                get_list_service.create_list(list_name=list_name)
            with allure.step('檢查看板上有這個列表，而且已存到伺服器'):
                get_list_service.verify_list_on_board(list_name=list_name)
                attach_screenshot(get_driver, "screen_shot/list_ui_created.png", "建立後的列表")
