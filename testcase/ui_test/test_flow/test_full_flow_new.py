import allure

from utilities.allure_helper import attach_screenshot

# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入


# ===== case1：全部用 UI 的 E2E 流程，拆成多個依序執行的 testcase =====
# 拆分策略：
#   step1 test_login_and_create_board → step2 test_create_list_and_card → step3 test_add_card_desc
#   - 每一步是一個獨立的 testcase，報告上可以清楚看出是哪一步失敗
#   - pytest 依照程式碼由上到下的順序執行，所以步驟順序就是這個 class 裡方法的順序
#   - 三步共用同一個看板：ui_board_name 是 scope="class"，整個 class 跑完才用 API 刪除看板（teardown）
#   - get_driver 是 function：每一步都是新的分頁（已套用登入狀態、從首頁開始），不會停在上一步的畫面
#     所以 step2、step3 一開始要自己從首頁點看板方塊進入 step1 建的看板（依看板名稱找）
# 注意：後面的步驟依賴前面的步驟建好的資料（看板、列表、卡片），不能單獨執行；前一步失敗，後面的步驟也會跟著失敗
@allure.feature("Trello UI Test")
@allure.story("test login To Create Card full flow")
class TestTrelloE2E:
    # ===== step1：登入 → 建立看板 =====
    @allure.title("Full Flow Step1：登入並建立 Trello Board")
    @allure.description("Trello 登入 -> 建看板 -> 建列表 -> 建卡片 -> 建卡片描述（整個 Full Flow 流程驗證）的第 1 步：登入後用 UI 建立看板")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_login_and_create_board(self, logged_in, get_driver, get_board_service, ui_board_name):
        # 登入：logged_in_storage_state 在整次執行開始時用 UI 登入一次並存下登入狀態；
        # logged_in 確認這一步的新分頁已經是登入狀態、在首頁，所以不用再先回首頁
        get_board_service.create_board_and_verify(board_name=ui_board_name)
        attach_screenshot(get_driver, "screen_shot/board_created_by_UI.png", "建立後的看板")

    # ===== step2：在 step1 的看板上建立列表 → 建立卡片 =====
    @allure.title("Full Flow Step2：建立 Trello List 和 Card")
    @allure.description("Trello 登入 -> 建看板 -> 建列表 -> 建卡片 -> 建卡片描述（整個 Full Flow 流程驗證）的第 2 步：在 Step1 的看板上建立列表和卡片")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_list_and_card(self, logged_in, get_driver, get_board_service, get_list_service, get_card_service,
                                  ui_board_name, list_name, card_name):
        # 新分頁從首頁開始，從首頁點看板方塊進入
        get_board_service.open_board_from_home_and_verify(board_name=ui_board_name)

        get_list_service.create_list_and_verify(list_name=list_name)
        attach_screenshot(get_driver, "screen_shot/list_created_by_UI.png", "建立後的列表")

        get_card_service.create_card_in_list_and_verify(list_name=list_name, card_name=card_name)
        attach_screenshot(get_driver, "screen_shot/card_created_by_UI.png", "建立後的卡片")

    # ===== step3：幫 step2 的卡片新增描述 =====
    @allure.title("Full Flow Step3：新增 Trello Card 描述")
    @allure.description("Trello 登入 -> 建看板 -> 建列表 -> 建卡片 -> 建卡片描述（整個 Full Flow 流程驗證）的第 3 步：幫 Step2 的卡片新增描述")
    @allure.severity(allure.severity_level.NORMAL)
    def test_add_card_desc(self, logged_in, get_driver, get_board_service, get_card_service,
                           ui_board_name, card_name, card_desc):
        # 新分頁從首頁開始，從首頁點看板方塊進入
        get_board_service.open_board_from_home_and_verify(board_name=ui_board_name)

        get_card_service.add_card_desc_and_verify(card_name=card_name, card_desc=card_desc)
        attach_screenshot(get_driver, "screen_shot/card_desc_added_by_UI.png", "新增描述後的畫面")
