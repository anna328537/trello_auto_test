import pytest

from utilities.yaml_reader import YamlReader

# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')


# 列表 CRUD：原本名稱、改名後名稱從 yaml 的 ui_list_crud_cases 讀取
def build_list_crud_params():
    return [pytest.param(c["list_name"], c["new_list_name"]) for c in ui_yaml_data.get('ui_list_crud_cases')]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    "test_list_full_crud_flow": ("list_name, new_list_name", build_list_crud_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])
