import pytest

from utilities.yaml_reader import YamlReader

# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
api_yaml_data = YamlReader('utilities/test_data/trello/api_test_case.yaml')
# 測 更新
# update_case = api_yaml_data.get('api_card_update_cases')

# 測 更新
# def build_update_params():
#     # cases = create_case()
#     return [
#         pytest.param(c["origin_name"], c["update_name"])
#         for c in update_case
#     ]

# 測試完整crud
# def build_crud_params():
#
#     param_list = []
#     for c in crud_case:
#         param_list.append(pytest.param(c["create_name"], c["update_name"]))
#     print(param_list)
#     return  param_list
    # 下方是進階簡化寫法
def build_card_crud_params():
    return [
        pytest.param(c["create_name"], c["update_name"])
        for c in api_yaml_data.get('api_card_crud_cases')
    ]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    "test_card_full_crud_flow": ("create_name, update_name", build_card_crud_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])


@pytest.fixture(scope='session')
def get_list_id(get_config):
    return get_config.get('trello', 'list_id')


@pytest.fixture(scope='session')
def get_board_id(get_config):
    return get_config.get('trello','board_id')

@pytest.fixture(scope='function')
def create_card_id(api_card_service, get_list_id, create_name):
    # ===== setup =====
    card_id = api_card_service.create_card_and_verify(get_list_id, create_name)

    yield card_id

    # ===== teardown =====
    api_card_service.delete_card_and_verify(card_id=card_id)

#問一下clear_up這邊用function跟session差別在哪邊, 這邊沒有RETURN 東西, 用哪一個有甚麼差
@pytest.fixture(scope='session')
def clear_up(get_list_id,api_card_service):
    api_card_service.cleanup_all_test_cards(list_id=get_list_id)

