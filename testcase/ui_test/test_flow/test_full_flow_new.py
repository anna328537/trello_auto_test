import pytest

from utilities.yaml_reader import YamlReader


ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')

# ===== 共用資料：case1 與 case4 都用這份（新增列表 → 新增卡片 → 新增描述） =====
# 列表名稱、卡片名稱、卡片描述都從 yaml 的 ui_full_flow_cases 讀取
full_flow_case = ui_yaml_data.get('ui_full_flow_cases')

def create_full_flow_params():
    return [pytest.param(c["list_name"], c["card_name"], c["card_desc"]) for c in full_flow_case]


# ===== case1：全部用 UI（登入 → 建立看板 → 建立列表 → 建立卡片 → 新增描述） =====
# 跟 case4 對照用：case4 用 API 建看板、用 API 檢查結果；case1 每一步都走畫面，不打任何 API
# 看板名稱由 ui_board_name fixture 產生，測試結束後由它用 API 刪除看板（teardown）
# 課程作業等待我補：allure 尚未 import（檔案開頭要加 import allure），且尚未安裝 allure-pytest 套件，
# 目前整個檔案在收集測試時就會出現 NameError: name 'allure' is not defined
@allure.story("full flow")
class TestFullFlowNew:
    # 課程作業等待我補：放進 class 後，方法的第一個參數要是 self，目前少了 self
    @pytest.mark.parametrize("list_name, card_name, card_desc", create_full_flow_params())
    def test_login_to_create_card_by_UI(login_service, get_driver, get_board_service, get_list_service, get_card_service,
                                        ui_board_name, list_name, card_name, card_desc):
        # 登入：login_service fixture 用 UI 登入（整個 session 只登入一次）

        # UI 建立看板：上方「建立」→「建立看板」→ 輸入看板名稱 →「建立」，建立後會自動進入看板頁面
        get_board_service.create_board(board_name=ui_board_name)
        get_driver.screenshot(path="screen_shot/board_created_by_UI.png")

        # UI 建立列表：create_list 內會等列表換成正式 ID，等於用畫面確認列表已存到伺服器
        get_list_service.create_list(list_name=list_name)
        get_driver.screenshot(path="screen_shot/list_created_by_UI.png")

        # UI 建立卡片：create_card_in_list 內會等卡片換成正式 ID，等於用畫面確認卡片已存到伺服器
        get_card_service.create_card_in_list(list_name=list_name, card_name=card_name)
        get_driver.screenshot(path="screen_shot/card_created_by_UI.png")

        # UI 新增描述：點開卡片 → 輸入描述 → 儲存 → Esc 關閉卡片
        get_card_service.add_card_desc(card_name=card_name, card_desc=card_desc)
        get_driver.screenshot(path="screen_shot/card_desc_added_by_UI.png")


    # ===== 共用：打開看板（case2～case4 都會用到） =====
    # 課程作業等待我補：放進 class 後，方法的第一個參數要是 self，目前少了 self
    def open_board(get_driver, board):
        # API 建立的看板不會自動開啟，直接前往看板網址
        get_driver.goto(board.url)
        get_driver.expect_url_in_page(r".*/b/.*")


    # ===== case2：同一個列表新增多張卡片（張數由 yaml 決定） =====
    # 列表名稱和卡片名稱從 yaml 的 ui_multiple_cards_cases 讀取
    multiple_cards_case = ui_yaml_data.get('ui_multiple_cards_cases')

    # 課程作業等待我補：放進 class 後，方法的第一個參數要是 self，目前少了 self
    @pytest.mark.parametrize("list_name, card_names",
                             [pytest.param(c["list_name"], c["card_names"]) for c in multiple_cards_case])
    def test_create_multiple_cards(login_service, get_driver, trello_service, get_list_service, get_card_service,
                                   create_board, list_name, card_names):
        board = create_board
        # 課程作業等待我補：open_board 已移進 class，要改成用 self.open_board(...) 呼叫
        open_board(get_driver, board)

        get_list_service.create_list(list_name=list_name)
        # yaml 裡有幾張就建幾張
        for card_name in card_names:
            get_card_service.create_card_in_list(list_name=list_name, card_name=card_name)

        # 用 API 確認：卡片數量、名稱、順序都跟 yaml 一樣
        trello_service.verify_cards_in_list(board_id=board.board_id, list_name=list_name, card_names=card_names)
        get_driver.screenshot(path="screen_shot/multiple_cards_created.png")


    # ===== case3：一個看板有兩個列表，一個列表 3 張卡片、另一個列表 2 張卡片 =====
    # 每個列表和它的卡片從 yaml 的 ui_lists_with_cards_cases 讀取
    lists_with_cards_case = ui_yaml_data.get('ui_lists_with_cards_cases')

    # 課程作業等待我補：放進 class 後，方法的第一個參數要是 self，目前少了 self
    @pytest.mark.parametrize("lists", [pytest.param(c["lists"]) for c in lists_with_cards_case])
    def test_create_lists_with_cards(login_service, get_driver, trello_service, get_list_service, get_card_service,
                                     create_board, lists):
        board = create_board
        # 課程作業等待我補：open_board 已移進 class，要改成用 self.open_board(...) 呼叫
        open_board(get_driver, board)

        # 先把所有列表建好
        for list_data in lists:
            get_list_service.create_list(list_name=list_data["list_name"])
        # 外層 for 跑列表、內層 for 跑該列表的卡片
        for list_data in lists:
            for card_name in list_data["card_names"]:
                get_card_service.create_card_in_list(list_name=list_data["list_name"], card_name=card_name)

        # 用 API 確認：每個列表裡的卡片都跟 yaml 一樣（例如 國語 3 張、數學 2 張）
        for list_data in lists:
            trello_service.verify_cards_in_list(board_id=board.board_id, list_name=list_data["list_name"], card_names=list_data["card_names"])
        get_driver.screenshot(path="screen_shot/lists_with_cards_created.png")


    # ===== case4：用 API 建看板，再用 UI 跑完整流程（新增列表 → 新增卡片 → 新增描述），用 API 檢查結果 =====
    # 課程作業等待我補：放進 class 後，方法的第一個參數要是 self，目前少了 self
    @pytest.mark.parametrize("list_name, card_name, card_desc", create_full_flow_params())
    def test_login_to_create_card(login_service, get_driver, trello_service, get_list_service, get_card_service, create_board,
                                  list_name, card_name, card_desc):

        # 登入由 login_service fixture 處理（整個 session 只登入一次）
        # 看板由 create_board fixture 用 API 建立（setup），測試結束後自動刪除（teardown）
        board = create_board

        # 前往看板網址
        # 課程作業等待我補：open_board 已移進 class，要改成用 self.open_board(...) 呼叫
        open_board(get_driver, board)
        get_driver.screenshot(path="screen_shot/board_created.png")

        # UI 點「新增其他列表」並輸入列表名稱
        get_list_service.create_list(list_name=list_name)
        # 用 API 確認看板上真的多了這個列表
        trello_service.verify_list_on_board(board_id=board.board_id, list_name=list_name)
        get_driver.screenshot(path="screen_shot/list_created.png")

        # UI 在剛建立的列表裡新增卡片
        get_card_service.create_card_in_list(list_name=list_name, card_name=card_name)
        # 用 API 確認卡片真的建立在這個列表裡
        trello_service.verify_cards_in_list(board_id=board.board_id, list_name=list_name, card_names=[card_name])
        get_driver.screenshot(path="screen_shot/card_created.png")

        # UI 點開卡片新增描述
        get_card_service.add_card_desc(card_name=card_name, card_desc=card_desc)
        # 用 API 確認卡片描述真的存進去了
        trello_service.verify_card_desc(board_id=board.board_id, list_name=list_name, card_name=card_name, card_desc=card_desc)
        get_driver.screenshot(path="screen_shot/card_desc_added.png")
