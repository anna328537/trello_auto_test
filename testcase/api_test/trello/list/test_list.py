import allure
import pytest
# fixture 不需要 import，pytest 會自動從 conftest.py 注入
from utilities.yaml_reader import YamlReader

api_yaml_data = YamlReader('utilities/test_data/trello/api_test_case.yaml')
crud_case = api_yaml_data.get('api_list_crud_cases')


def build_crud_params():
    return [
        pytest.param(c["list_name"], c["new_list_name"])
        for c in crud_case
    ]


@allure.feature("Trello API Test")
@allure.story("列表 CRUD")
@allure.title('完整 CRUD 流程')
@allure.description('透過 API 走一輪 Create → Read → Update → Delete（Trello 的列表不能真的刪除，Delete = 封存），'
                    '封存後再讀一次確認 closed=True、看板上已找不到它')
# severity BLOCKER：列表是卡片的前提，列表的建立、讀取、更新、封存壞掉的話卡片相關功能都無法使用（跟 UI 的 test_list_full_crud_flow 一致）
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.parametrize("list_name, new_list_name", build_crud_params())
def test_list_full_crud_flow(api_list_service, api_temp_board, list_name, new_list_name):
    # api_temp_board：用 API 建立的暫時看板，測完由它的 teardown 刪除
    board_id = api_temp_board.board_id

    with allure.step('完整 CRUD 流程'):
        with allure.step(f'Create：在看板建立列表「{list_name}」，檢查名稱、所屬看板一致'):
            list_id = api_list_service.create_list_and_verify(board_id=board_id, list_name=list_name).list_id

        with allure.step(f'Read：讀取列表（list_id={list_id}），檢查名稱、所屬看板一致、沒有被封存'):
            api_list_service.get_list_and_verify(list_id=list_id, list_name=list_name, board_id=board_id)

        with allure.step(f'Update：把列表名稱從「{list_name}」改成「{new_list_name}」，再讀一次確認已存到伺服器'):
            api_list_service.update_list_name_and_verify(list_id=list_id, new_list_name=new_list_name,
                                                         board_id=board_id)

        with allure.step(f'Delete：封存列表（list_id={list_id}），再讀一次確認 closed=True、看板上已找不到它'):
            api_list_service.archive_list_and_verify(list_id=list_id, board_id=board_id)
