import pytest

from utilities.yaml_reader import YamlReader

# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
api_yaml_data = YamlReader('utilities/test_data/trello/api_test_case.yaml')


def build_list_crud_params():
    return [
        pytest.param(c["list_name"], c["new_list_name"])
        for c in api_yaml_data.get('api_list_crud_cases')
    ]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    "test_list_full_crud_flow": ("list_name, new_list_name", build_list_crud_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])


@pytest.fixture(scope='function')
def api_temp_board(api_board_service, unique_suffix):
    # 列表一定要建在看板上：用 API 建一個暫時看板給這個測試用，測完刪掉
    # default_lists=False：不要 Trello 自動建立的「待辦/進行中/完成」三個列表，看板上只會有測試自己建的列表
    # ===== setup =====
    board = api_board_service.create_board_and_verify(board_name=f"test_board_API 列表測試_{unique_suffix}",
                                                      default_lists=False)

    yield board

    # ===== teardown =====：刪掉看板，裡面的列表（包含封存的）會一起消失，不會留下測試資料
    api_board_service.delete_board_and_verify(board_id=board.board_id)
