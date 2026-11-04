import time

import pytest

from utilities.yaml_reader import YamlReader


ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')
create_case = ui_yaml_data.get('create_card_cases')

def create_ui_params():

    param_list = []
    for c in create_case:
        param_list.append(pytest.param(c["name"], c["desc"]))
    print(param_list)
    return  param_list

# 列表名稱、卡片名稱、卡片描述都從 yaml 讀取
full_flow_case = ui_yaml_data.get('ui_full_flow_cases')

def create_full_flow_params():
    return [pytest.param(c["list_name"], c["card_name"], c["card_desc"]) for c in full_flow_case]

@pytest.mark.parametrize("list_name, card_name, card_desc", create_full_flow_params())
def test_login_to_create_card(login_service, get_driver, trello_service, get_list_service, get_card_service, create_board,
                              list_name, card_name, card_desc):

    # 登入由 login_service fixture 處理（整個 session 只登入一次）
    # 看板由 create_board fixture 用 API 建立（setup），測試結束後自動刪除（teardown）
    board = create_board

    # 前往看板網址
    open_board(get_driver, board)
    get_driver.screenshot(path="screen_shot/board_created.png")

    # UI 點「新增其他列表」並輸入列表名稱
    get_list_service.create_list(list_name=list_name)
    # 用 API 確認看板上真的多了這個列表
    time.sleep(1)
    lists = trello_service.operation.get_lists_on_a_board(board.board_id).json()
    assert list_name in [l["name"] for l in lists]
    get_driver.screenshot(path="screen_shot/list_created.png")

    # UI 在剛建立的列表裡新增卡片
    get_card_service.create_card_in_list(list_name=list_name, card_name=card_name)
    # 用 API 確認卡片真的建立在這個列表裡
    time.sleep(1)
    list_id = next(l["id"] for l in lists if l["name"] == list_name)
    cards = trello_service.operation.get_card_on_a_list(list_id=list_id)
    assert card_name in [c.name for c in cards]
    get_driver.screenshot(path="screen_shot/card_created.png")

    # UI 點開卡片新增描述
    get_card_service.add_card_desc(card_name=card_name, card_desc=card_desc)
    # 用 API 確認卡片描述真的存進去了
    time.sleep(1)
    card_id = next(c.card_id for c in cards if c.name == card_name)
    assert trello_service.operation.get_card(card_id=card_id).json()["desc"] == card_desc
    get_driver.screenshot(path="screen_shot/card_desc_added.png")


# ===== 共用：用 API 檢查列表裡的卡片 =====
def get_card_names_in_list(trello_service, board_id, list_name):
    lists = trello_service.operation.get_lists_on_a_board(board_id).json()
    list_id = next(l["id"] for l in lists if l["name"] == list_name)
    return [c.name for c in trello_service.operation.get_card_on_a_list(list_id=list_id)]

def open_board(get_driver, board):
    # API 建立的看板不會自動開啟，直接前往看板網址
    get_driver.goto(board.url)
    get_driver.expect_url_in_page(r".*/b/.*")


# ===== case2：同一個列表新增 10 張卡片 =====
multiple_cards_case = ui_yaml_data.get('ui_multiple_cards_cases')

@pytest.mark.parametrize("list_name, card_names",
                         [pytest.param(c["list_name"], c["card_names"]) for c in multiple_cards_case])
def test_create_multiple_cards(login_service, get_driver, trello_service, get_list_service, get_card_service,
                               create_board, list_name, card_names):
    board = create_board
    open_board(get_driver, board)

    get_list_service.create_list(list_name=list_name)
    # yaml 裡有幾張就建幾張
    for card_name in card_names:
        get_card_service.create_card_in_list(list_name=list_name, card_name=card_name)

    # 用 API 確認：卡片數量、名稱、順序都跟 yaml 一樣
    time.sleep(1)
    assert get_card_names_in_list(trello_service, board.board_id, list_name) == card_names
    get_driver.screenshot(path="screen_shot/multiple_cards_created.png")


# ===== case4：一個看板有兩個列表，一個列表 3 張卡片、另一個列表 2 張卡片 =====
lists_with_cards_case = ui_yaml_data.get('ui_lists_with_cards_cases')

@pytest.mark.parametrize("lists", [pytest.param(c["lists"]) for c in lists_with_cards_case])
def test_create_lists_with_cards(login_service, get_driver, trello_service, get_list_service, get_card_service,
                                 create_board, lists):
    board = create_board
    open_board(get_driver, board)

    # 先把所有列表建好
    for l in lists:
        get_list_service.create_list(list_name=l["list_name"])
    # 外層 for 跑列表、內層 for 跑該列表的卡片
    for l in lists:
        for card_name in l["card_names"]:
            get_card_service.create_card_in_list(list_name=l["list_name"], card_name=card_name)

    # 用 API 確認：每個列表裡的卡片都跟 yaml 一樣（例如 國語 3 張、數學 2 張）
    time.sleep(1)
    for l in lists:
        assert get_card_names_in_list(trello_service, board.board_id, l["list_name"]) == l["card_names"]
    get_driver.screenshot(path="screen_shot/lists_with_cards_created.png")

