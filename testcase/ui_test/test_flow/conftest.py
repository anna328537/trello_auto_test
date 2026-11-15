import pytest

from utilities.yaml_reader import YamlReader

# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')

# ===== 共用資料：case1 與 case4 都用這份（新增列表 → 新增卡片 → 新增描述） =====
# 列表名稱、卡片名稱、卡片描述都從 yaml 的 ui_full_flow_cases 讀取
full_flow_case = ui_yaml_data.get('ui_full_flow_cases')

# build_full_flow_params 只有 case4 用到，case4 目前註解掉，所以一起註解
# def build_full_flow_params():
#     return [pytest.param(c["list_name"], c["card_name"], c["card_desc"]) for c in full_flow_case]


# case1 拆成多步後，每一步只取自己需要的欄位
def build_list_and_card_params():
    return [pytest.param(c["list_name"], c["card_name"]) for c in full_flow_case]


def build_card_desc_params():
    return [pytest.param(c["card_name"], c["card_desc"]) for c in full_flow_case]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    "test_create_list_and_card": ("list_name, card_name", build_list_and_card_params()),
    "test_add_card_desc": ("card_name, card_desc", build_card_desc_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])
