import pytest

from utilities.yaml_reader import YamlReader

# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')


# TestTrelloCard：完整 CRUD 的測試資料
def build_card_crud_params():
    return [pytest.param(c["list_name"], c["card_name"], c["new_card_name"])
            for c in ui_yaml_data.get('ui_card_crud_cases')]


# 標籤、日期、待辦清單的測試資料
def build_card_label_params():
    return [pytest.param(c["list_name"], c["card_name"], c["label_color"])
            for c in ui_yaml_data.get('ui_card_label_cases')]


def build_card_due_date_params():
    return [pytest.param(c["list_name"], c["card_name"], c["days_later"], c["due_time"])
            for c in ui_yaml_data.get('ui_card_due_date_cases')]


def build_card_checklist_params():
    return [pytest.param(c["list_name"], c["card_name"])
            for c in ui_yaml_data.get('ui_card_checklist_cases')]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    "test_card_full_crud_flow": ("list_name, card_name, new_card_name", build_card_crud_params()),
    "test_add_card_label": ("list_name, card_name, label_color", build_card_label_params()),
    "test_add_card_due_date": ("list_name, card_name, days_later, due_time", build_card_due_date_params()),
    "test_add_card_checklist": ("list_name, card_name", build_card_checklist_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])


# ===== 前置作業：用 API 建列表 =====
# 給卡片 CRUD 測試用：主測是卡片，放卡片的列表只是前置作業，所以用 API 建
# list_name 來自 PARAMS（yaml）
@pytest.fixture
def ui_temp_list(ui_temp_board, get_board_service, api_list_service, list_name):
    # ===== setup =====
    # ui_temp_board：已經用 API 建好暫時看板並打開
    board = ui_temp_board
    list_id = api_list_service.create_list_and_verify(board_id=board.board_id, list_name=list_name).list_id
    # 看板頁是在 API 建列表之前打開的，畫面上還看不到它：用網址重新打開看板
    get_board_service.open_board_by_url_and_verify(board_url=board.url, board_name=board.name)

    yield list_id

    # ===== teardown =====：不用另外刪，ui_temp_board 刪看板時，裡面的列表會一起消失


# ===== 前置作業：用 API 建列表和卡片 =====
# 給標籤、日期、待辦清單的測試用：這些測試的主測是「在卡片上新增東西」，列表和卡片只是前置作業，所以用 API 建
# list_name、card_name 來自 PARAMS（yaml）
@pytest.fixture
def ui_temp_card(ui_temp_board, get_board_service, api_list_service, api_card_service, list_name, card_name):
    # ===== setup =====
    # ui_temp_board：已經用 API 建好暫時看板並打開
    board = ui_temp_board
    list_id = api_list_service.create_list_and_verify(board_id=board.board_id, list_name=list_name).list_id
    card_id = api_card_service.create_card_and_verify(list_id=list_id, card_name=card_name)
    # 看板頁是在 API 建列表、卡片之前打開的，畫面上還看不到它們：用網址重新打開看板
    get_board_service.open_board_by_url_and_verify(board_url=board.url, board_name=board.name)

    yield card_id

    # ===== teardown =====：不用另外刪，ui_temp_board 刪看板時，裡面的列表和卡片會一起消失
