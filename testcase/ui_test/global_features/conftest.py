import pytest

from utilities.yaml_reader import YamlReader

# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')


# 要搜尋的看板名稱從 yaml 的 ui_search_cases 讀取
def build_search_params():
    return [pytest.param(c["board_name"]) for c in ui_yaml_data.get('ui_search_cases')]


# 要進入的看板名稱從 yaml 的 ui_logo_cases 讀取
def build_logo_params():
    return [pytest.param(c["board_name"]) for c in ui_yaml_data.get('ui_logo_cases')]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    "test_search_board": ("board_name", build_search_params()),
    "test_click_logo_back_to_home": ("board_name", build_logo_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])
