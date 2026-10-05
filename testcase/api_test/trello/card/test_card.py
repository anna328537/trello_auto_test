import pytest
from testcase.api_test.trello.conftest import trello_service
from utilities.yaml_reader import YamlReader

yaml_data = YamlReader('utilities/test_data/trello/card_case.yaml')
# 測 更新
# update_case = yaml_data.get('update_card_cases')
# 測試完整crud
crud_case = yaml_data.get('crud_flow_cases')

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
def build_crud_params():
    return [
        pytest.param(c["create_name"], c["update_name"])
        for c in crud_case
    ]

# 測 更新
# @pytest.mark.parametrize("origin_name, update_name", build_update_params())
# def test_case_update(trello_service, get_list_id, origin_name, update_name):
#     card_id = trello_service.create_card_and_verify(get_list_id, origin_name)
#     trello_service.update_card_and_verify(update_name, card_id)

# 這裡要詢問不會寫，知道要把Create.Delete放在這個function但要怎麼?? build_crud_params好像要用這個但不知道怎麼用
# @pytest.fixture.parametrize("create_name, update_name", build_crud_params())
# def create_card(trello_service, get_list_id):
#     # ===== setup =====Create
#     card_id = trello_service.create_card_and_verify(get_list_id, create_name)
#     yield card_id
#     # ===== teardown =====Delete
#     trello_service.delete_card_and_verify(card_id)




# 測試完整crud
# @pytest.mark.parametrize("create_name, update_name", build_crud_params())
# def test_card_full_lifecycle(trello_service, get_list_id, create_name, update_name, clear_up):
#     # 1. Create
#     card_id = trello_service.create_card_and_verify(get_list_id, create_name)
#     # 2. Read
#     trello_service.get_card_and_verify(card_id)
#
#     # 3. Update
#     trello_service.update_card_and_verify(update_name, card_id)
# #
#     # 4. Delete
#     trello_service.delete_card_and_verify(card_id)


