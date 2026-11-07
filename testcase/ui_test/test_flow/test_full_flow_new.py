import pytest
import allure

from utilities.yaml_reader import YamlReader


ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')

# ===== 共用資料：case1 與 case4 都用這份（新增列表 → 新增卡片 → 新增描述） =====
# 列表名稱、卡片名稱、卡片描述都從 yaml 的 ui_full_flow_cases 讀取
full_flow_case = ui_yaml_data.get('ui_full_flow_cases')

def create_full_flow_params():
    return [pytest.param(c["list_name"], c["card_name"], c["card_desc"]) for c in full_flow_case]

# case1 拆成多步後，每一步只取自己需要的欄位
def create_list_and_card_params():
    return [pytest.param(c["list_name"], c["card_name"]) for c in full_flow_case]

def add_card_desc_params():
    return [pytest.param(c["card_name"], c["card_desc"]) for c in full_flow_case]


# ===== case1：全部用 UI 的 E2E 流程，拆成多個依序執行的 testcase =====
# 跟 case4 對照用：case4 用 API 建看板和列表、用 API 檢查結果；case1 每一步都走畫面，只有 teardown 用 API 刪看板
# 拆分策略：
#   step1 test_login_and_create_board → step2 test_create_list_and_card → step3 test_add_card_desc
#   - 每一步是一個獨立的 testcase，報告上可以清楚看出是哪一步失敗
#   - pytest 依照程式碼由上到下的順序執行，所以步驟順序就是這個 class 裡方法的順序
#   - 三步共用同一個看板：ui_board_name 是 scope="class"，整個 class 跑完才用 API 刪除看板（teardown）
#   - 瀏覽器（get_driver）是 session 共用，step1 建完看板後畫面就停在看板頁，step2、step3 接著操作
# 注意：後面的步驟依賴前面的步驟，不能單獨執行；前一步失敗，後面的步驟也會跟著失敗
@allure.story("full flow by UI")
class TestTrelloE2E:
    # ===== step1：登入 → 建立看板 =====
    def test_login_and_create_board(self, login_service, get_driver, get_board_service, ui_board_name):
        # 登入：login_service fixture 用 UI 登入（整個 session 只登入一次）

        # UI 建立看板：上方「建立」→「建立看板」→ 輸入看板名稱 →「建立」，建立後會自動進入看板頁面
        get_board_service.create_board(board_name=ui_board_name)
        # UI 檢查看板：確認目前在看板頁（網址 /b/...），而且上方顯示的看板名稱就是剛才輸入的名稱
        get_board_service.verify_board_created(board_name=ui_board_name)
        get_driver.screenshot(path="screen_shot/board_created_by_UI.png")

    # ===== step2：在 step1 的看板上建立列表 → 建立卡片 =====
    @pytest.mark.parametrize("list_name, card_name", create_list_and_card_params())
    def test_create_list_and_card(self, get_driver, get_list_service, get_card_service, list_name, card_name):
        # UI 建立列表：create_list 內會等列表換成正式 ID，等於用畫面確認列表已存到伺服器
        get_list_service.create_list(list_name=list_name)
        # UI 檢查列表：確認看板上有這個列表，而且已存到伺服器（列表已換成正式 ID）
        get_list_service.verify_list_on_board(list_name=list_name)
        get_driver.screenshot(path="screen_shot/list_created_by_UI.png")

        # UI 建立卡片：create_card_in_list 內會等卡片換成正式 ID，等於用畫面確認卡片已存到伺服器
        get_card_service.create_card_in_list(list_name=list_name, card_name=card_name)
        # UI 檢查卡片：確認卡片在指定的列表裡，而且已存到伺服器（卡片已換成正式 ID）
        get_card_service.verify_card_in_list(list_name=list_name, card_name=card_name)
        get_driver.screenshot(path="screen_shot/card_created_by_UI.png")

    # ===== step3：幫 step2 的卡片新增描述 =====
    @pytest.mark.parametrize("card_name, card_desc", add_card_desc_params())
    def test_add_card_desc(self, get_driver, get_card_service, card_name, card_desc):
        # UI 新增描述：點開卡片 → 輸入描述 → 儲存 → Esc 關閉卡片
        get_card_service.add_card_desc(card_name=card_name, card_desc=card_desc)
        # UI 檢查描述：重新打開卡片，確認畫面上顯示的描述就是剛才輸入的內容
        get_card_service.verify_card_desc(card_name=card_name, card_desc=card_desc)
        get_driver.screenshot(path="screen_shot/card_desc_added_by_UI.png")


# ===== case2～case3：API 建看板 → UI 操作 → API 檢查 =====
# 放進 class 後，每個方法的第一個參數都要是 self；class 內的方法要用 self.方法名稱(...) 呼叫
@allure.story("full flow")
class TestFullFlow:
    # ===== 共用：打開看板（case2、case3 會用到） =====
    def open_board(self, get_driver, board):
        # API 建立的看板不會自動開啟，直接前往看板網址
        get_driver.goto(board.url)
        get_driver.expect_url_in_page(r".*/b/.*")


    # ===== case2：同一個列表新增多張卡片（張數由 yaml 決定） =====
    # 列表名稱和卡片名稱從 yaml 的 ui_multiple_cards_cases 讀取
    multiple_cards_case = ui_yaml_data.get('ui_multiple_cards_cases')

    @pytest.mark.parametrize("list_name, card_names",
                             [pytest.param(c["list_name"], c["card_names"]) for c in multiple_cards_case])
    def test_create_multiple_cards(self, login_service, get_driver, api_card_service, get_list_service, get_card_service,
                                   create_board, list_name, card_names):
        board = create_board
        self.open_board(get_driver, board)

        get_list_service.create_list(list_name=list_name)
        # yaml 裡有幾張就建幾張
        for card_name in card_names:
            get_card_service.create_card_in_list(list_name=list_name, card_name=card_name)

        # 用 API 確認：卡片數量、名稱、順序都跟 yaml 一樣
        api_card_service.verify_cards_in_list(board_id=board.board_id, list_name=list_name, card_names=card_names)
        get_driver.screenshot(path="screen_shot/multiple_cards_created.png")


    # ===== case3：一個看板有兩個列表，一個列表 3 張卡片、另一個列表 2 張卡片 =====
    # 每個列表和它的卡片從 yaml 的 ui_lists_with_cards_cases 讀取
    lists_with_cards_case = ui_yaml_data.get('ui_lists_with_cards_cases')

    @pytest.mark.parametrize("lists", [pytest.param(c["lists"]) for c in lists_with_cards_case])
    def test_create_lists_with_cards(self, login_service, get_driver, api_card_service, get_list_service, get_card_service,
                                     create_board, lists):
        board = create_board
        self.open_board(get_driver, board)

        # 先把所有列表建好
        for list_data in lists:
            get_list_service.create_list(list_name=list_data["list_name"])
        # 外層 for 跑列表、內層 for 跑該列表的卡片
        for list_data in lists:
            for card_name in list_data["card_names"]:
                get_card_service.create_card_in_list(list_name=list_data["list_name"], card_name=card_name)

        # 用 API 確認：每個列表裡的卡片都跟 yaml 一樣（例如 國語 3 張、數學 2 張）
        for list_data in lists:
            api_card_service.verify_cards_in_list(board_id=board.board_id, list_name=list_data["list_name"], card_names=list_data["card_names"])
        get_driver.screenshot(path="screen_shot/lists_with_cards_created.png")


# ===== case4：API 建看板、API 建列表，再用 UI 新增卡片 → 新增描述，最後用 API 檢查結果 =====
# 獨立成一個 class：前置準備（看板、列表）都用 API，UI 只測卡片相關的操作
@allure.story("create card on API prepared board")
class TestCreateCardOnApiBoard:
    @pytest.mark.parametrize("list_name, card_name, card_desc", create_full_flow_params())
    def test_login_to_create_card(self, login_service, get_driver, api_card_service, api_list_service, get_card_service,
                                  create_board, list_name, card_name, card_desc):

        # 登入由 login_service fixture 處理（整個 session 只登入一次）
        # 看板由 create_board fixture 用 API 建立（setup），測試結束後自動刪除（teardown）
        board = create_board

        # API 建立列表：create_list_and_verify 內會確認列表名稱、所屬看板都正確
        api_list_service.create_list_and_verify(board_id=board.board_id, list_name=list_name)

        # 列表建好後才打開看板，畫面載入時就會直接顯示這個列表
        get_driver.goto(board.url)
        get_driver.expect_url_in_page(r".*/b/.*")
        get_driver.screenshot(path="screen_shot/list_created.png")

        # UI 在剛建立的列表裡新增卡片
        get_card_service.create_card_in_list(list_name=list_name, card_name=card_name)
        # 用 API 確認卡片真的建立在這個列表裡
        api_card_service.verify_cards_in_list(board_id=board.board_id, list_name=list_name, card_names=[card_name])
        get_driver.screenshot(path="screen_shot/card_created.png")

        # UI 點開卡片新增描述
        get_card_service.add_card_desc(card_name=card_name, card_desc=card_desc)
        # 用 API 確認卡片描述真的存進去了
        api_card_service.verify_card_desc(board_id=board.board_id, list_name=list_name, card_name=card_name, card_desc=card_desc)
        get_driver.screenshot(path="screen_shot/card_desc_added.png")
