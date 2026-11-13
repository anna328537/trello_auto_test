import pytest
# fixture 不需要 import，pytest 會自動從 conftest.py 注入
from utilities.yaml_reader import YamlReader
import allure

api_yaml_data = YamlReader('utilities/test_data/trello/api_test_case.yaml')
# 測 更新
# update_case = api_yaml_data.get('api_card_update_cases')
# 測試完整crud
crud_case = api_yaml_data.get('api_card_crud_cases')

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
# def test_case_update(api_card_service, get_list_id, origin_name, update_name):
#     card_id = api_card_service.create_card_and_verify(get_list_id, origin_name)
#     api_card_service.update_card_and_verify(update_name, card_id)



# @pytest.mark.parametrize("create_name, update_name", build_crud_params())
# def test_create_card(api_card_service, get_list_id, create_name, update_name):
#     # ===== setup =====Create
#     card_id = api_card_service.create_card_and_verify(get_list_id, create_name)
#     return card_id

# 測試完整crud
@allure.feature("Trello API Test")
@allure.story("卡片 CRUD")
@allure.title('完整 CRUD 流程')
@allure.description('透過 API 走一輪 Create → Read → Update → Delete（Create、Delete 由 create_card_id fixture 的 setup / teardown 負責）')
# severity BLOCKER：卡片的建立、讀取、更新、刪除是最基本的功能，壞掉的話其他卡片相關功能都無法使用（跟 UI 的 test_card_full_crud_flow 一致）
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.parametrize("create_name, update_name", build_crud_params())
def test_card_full_crud_flow(api_card_service, get_list_id, create_name, update_name, clear_up, create_card_id):
    # 1. Create & 4. Delete：由 create_card_id fixture 負責，步驟記錄在 allure 報告的 Set up / Tear down 區塊
    card_id = create_card_id
    with allure.step('完整 CRUD 流程'):
        with allure.step(f'Read：讀取卡片（card_id={card_id}），檢查回應成功'):
            api_card_service.get_card_and_verify(card_id)

        with allure.step(f'Update：把卡片名稱從「{create_name}」改成「{update_name}」，檢查回應成功'):
            api_card_service.update_card_and_verify(update_name, card_id)



