import allure

from utilities.allure_helper import attach_screenshot

# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入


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
    def test_search_board(self, logged_in, get_driver, get_components_service, get_board_service, board_name):
        get_components_service.search_board_and_verify(board_name=board_name)
        attach_screenshot(get_driver, "screen_shot/search_result.png", "搜尋結果")

        get_board_service.open_board_from_search_and_verify(board_name=board_name)
        attach_screenshot(get_driver, "screen_shot/search_board_opened.png", "進入的看板")


# ===== Trello 圖示：從看板頁點搜尋列左側的 Trello 圖示，是否能回到首頁 =====
# 跟搜尋列的測試互相獨立：進入看板是從首頁點看板方塊，不靠搜尋列（搜尋壞掉不會讓這個測試跟著失敗）
@allure.feature("Trello UI Test")
@allure.story("trello logo back to home")
class TestTrelloLogo:
    @allure.title("點 Trello 圖示回到首頁")
    @allure.description("透過 從看板頁點搜尋列左側的 Trello 圖示，確認會回到首頁")
    @allure.severity(allure.severity_level.NORMAL)
    def test_click_logo_back_to_home(self, logged_in, get_driver, get_components_service, get_board_service, board_name):
        get_board_service.open_board_from_home_and_verify(board_name=board_name)

        get_components_service.back_to_home_by_logo_and_verify()
        attach_screenshot(get_driver, "screen_shot/logo_back_to_home.png", "回到首頁")
