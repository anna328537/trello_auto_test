import pytest
import allure

from utilities.allure_helper import attach_screenshot
from utilities.yaml_reader import YamlReader


ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')

# 列表 CRUD：原本名稱、改名後名稱從 yaml 的 ui_list_crud_cases 讀取
list_crud_case = ui_yaml_data.get('ui_list_crud_cases')


# ===== 列表（List）：用 UI 走一輪完整 CRUD =====
# 目前只跑 Create → Read → Update：Delete（封存）、Re-Read 的確認按鈕沒有 data-testid，
#   改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解（見 BoardOperatorPageLocator 的說明）
# 前置條件：ui_temp_board fixture 用 API 建一個暫時看板、用網址打開（畫面會停在這個看板頁），測試結束後用 API 刪除看板（列表跟著一起刪除）
# 這個測試不依賴其他測試，可以單獨執行
@allure.feature("Trello UI Test")
@allure.story("列表 CRUD")
class TestTrelloList:
    @allure.title('完整 CRUD 流程')
    @allure.description('走一輪 Create → Read → Update（Delete（封存）、Re-Read 定位容易壞，先註解）')
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.parametrize("list_name, new_list_name",
                             [pytest.param(c["list_name"], c["new_list_name"]) for c in list_crud_case])
    def test_list_full_crud_flow(self, get_driver, ui_temp_board, get_list_service, list_name, new_list_name):
        with allure.step('完整 CRUD 流程'):
            with allure.step('Create'):
                get_list_service.create_list_and_verify(list_name=list_name)
                attach_screenshot(get_driver, "screen_shot/list_crud_create.png", "Create 後的看板")

            with allure.step('Read'):
                get_list_service.get_list_name_and_verify(list_name=list_name)

            with allure.step('Update'):
                get_list_service.update_list_name_and_verify(list_name=list_name, new_list_name=new_list_name)
                attach_screenshot(get_driver, "screen_shot/list_crud_update.png", "Update 後的看板")

            # Delete（封存）、Re-Read：沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解
            # with allure.step('Delete（封存）'):
            #     get_list_service.archive_list_and_verify(list_name=new_list_name)
            #     attach_screenshot(get_driver, "screen_shot/list_crud_delete.png", "Delete 後的看板")
            #
            # with allure.step('Re-Read'):
            #     # 重新整理看板頁，向伺服器重新讀一次，確認列表是真的封存了
            #     get_list_service.reload_board_and_verify_list_archived(list_name=new_list_name)
