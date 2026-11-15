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
