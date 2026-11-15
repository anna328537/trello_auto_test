import pytest

from utilities.yaml_reader import YamlReader

# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
api_yaml_data = YamlReader('utilities/test_data/trello/api_test_case.yaml')


def build_board_crud_params():
    return [
        pytest.param(c["board_name"], c["new_board_name"])
        for c in api_yaml_data.get('api_board_crud_cases')
    ]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    "test_board_full_crud_flow": ("board_name, new_board_name", build_board_crud_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])


@pytest.fixture(scope='function')
def api_board_crud_names(api_board_service, unique_suffix, board_name, new_board_name):
    # board_name、new_board_name 來自測試的 parametrize（api_test_case.yaml 的 api_board_crud_cases）
    # 名稱後面加上唯一後綴（unique_suffix 在上一層 api_test/trello/conftest.py），teardown 依名稱刪除時不會刪到別的看板
    unique_board_name = f"{board_name}_{unique_suffix}"
    unique_new_board_name = f"{new_board_name}_{unique_suffix}"

    yield unique_board_name, unique_new_board_name

    # ===== teardown =====：保險用的清理
    # 正常情況下測試的 Delete 步驟已經刪掉看板，這裡找不到就不會刪；
    # 測試在 Delete 之前失敗時，才會由這裡把留下來的看板刪掉（改名前、改名後的名稱都要找）
    for name in (unique_board_name, unique_new_board_name):
        api_board_service.delete_board_by_name_and_verify(board_name=name)
