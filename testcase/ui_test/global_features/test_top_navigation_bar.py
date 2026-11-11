import pytest
import allure

from utilities.allure_helper import attach_screenshot
from utilities.yaml_reader import YamlReader


ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')

# 要搜尋的看板名稱從 yaml 的 ui_search_cases 讀取
search_case = ui_yaml_data.get('ui_search_cases')
# 要進入的看板名稱從 yaml 的 ui_logo_cases 讀取
logo_case = ui_yaml_data.get('ui_logo_cases')


# ===== 上方導覽列（Top Navigation Bar）：每個頁面最上方都有的區塊 =====
# 這個檔案放導覽列上各功能的測試，跟 Page 層 global_features.py 的 SearchLocator、HeaderLocator 對應
# - 每個功能一個 class，彼此獨立：各自準備前置條件（登入、進入看板），不依賴另一個 class 的結果
#   所以一個失敗不會影響另一個，也可以單獨執行，例如 pytest testcase/ui_test/global_features/test_top_navigation_bar.py::TestTrelloLogo
# - 兩個 class 跟 ui_test 其他測試一樣標 @allure.feature("Trello UI Test")，再用 @allure.story 分開顯示各自的結果
#   （例如 search bar 通過、trello logo 失敗）
# - title、description、severity 放在每個測試上
# 注意：用的是事先建好的固定看板（例如 anna_auto_test），測試不會建立或刪除它；看板不存在測試就會失敗


# ===== 搜尋列：是否能正常搜尋到看板 =====
@allure.feature("Trello UI Test")
@allure.story("Search bar")
class TestSearchBar:
    @allure.title("搜尋列搜尋 Trello Board")
    @allure.description("透過 上方搜尋列輸入看板名稱，確認搜尋結果有這個看板，並能點進看板")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("board_name", [pytest.param(c["board_name"]) for c in search_case])
    def test_search_board(self, logged_in, get_driver, get_components_service, get_board_service, board_name):
        with allure.step(f'搜尋看板「{board_name}」'):
            with allure.step(f'點上方搜尋列 → 輸入「{board_name}」'):
                get_components_service.search_board(board_name=board_name)
            with allure.step('檢查搜尋結果下拉選單裡有這個看板'):
                get_components_service.verify_search_result(board_name=board_name)
                attach_screenshot(get_driver, "screen_shot/search_result.png", "搜尋結果")

        with allure.step('從搜尋結果進入看板'):
            with allure.step(f'點搜尋結果「{board_name}」'):
                get_components_service.open_search_result(board_name=board_name)
            with allure.step('檢查進入的是搜尋的這個看板（上方顯示的看板名稱一致）'):
                get_board_service.verify_board_created(board_name=board_name)
                attach_screenshot(get_driver, "screen_shot/search_board_opened.png", "進入的看板")


# ===== Trello 圖示：從看板頁點搜尋列左側的 Trello 圖示，是否能回到首頁 =====
# 跟搜尋列的測試互相獨立：進入看板是從首頁點看板方塊，不靠搜尋列（搜尋壞掉不會讓這個測試跟著失敗）
@allure.feature("Trello UI Test")
@allure.story("trello logo back to home")
class TestTrelloLogo:
    @allure.title("點 Trello 圖示回到首頁")
    @allure.description("透過 從看板頁點搜尋列左側的 Trello 圖示，確認會回到首頁")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("board_name", [pytest.param(c["board_name"]) for c in logo_case])
    def test_click_logo_back_to_home(self, logged_in, get_driver, get_components_service, get_board_service, board_name):
        with allure.step(f'前置條件：進入看板「{board_name}」'):
            with allure.step(f'前往首頁 → 點看板方塊「{board_name}」'):
                get_board_service.open_board_from_home(board_name=board_name)
            with allure.step('檢查目前在這個看板頁（上方顯示的看板名稱一致）'):
                get_board_service.verify_board_created(board_name=board_name)

        with allure.step('點 Trello 圖示回到首頁'):
            with allure.step('點搜尋列左側的 Trello 圖示'):
                get_components_service.back_to_home_by_logo()
            with allure.step('檢查網址是 /u/使用者/boards，而且首頁左側欄有出現'):
                get_components_service.verify_home_page()
                attach_screenshot(get_driver, "screen_shot/logo_back_to_home.png", "回到首頁")
