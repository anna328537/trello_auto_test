import allure
import pytest
# fixture 不需要 import，pytest 會自動從 conftest.py 注入
from utilities.yaml_reader import YamlReader

api_yaml_data = YamlReader('utilities/test_data/trello/api_test_case.yaml')
crud_case = api_yaml_data.get('api_board_crud_cases')


def build_crud_params():
    return [
        pytest.param(c["board_name"], c["new_board_name"])
        for c in crud_case
    ]


@allure.feature("Trello API Test")
@allure.story("看板 CRUD")
@allure.title('完整 CRUD 流程')
@allure.description('透過 API 走一輪 Create → Read → Update → Delete，刪除後再查一次確認回 404')
# severity BLOCKER：看板是列表、卡片的前提，看板的建立、讀取、更新、刪除壞掉的話其他功能都無法使用（跟 UI 的 test_board_full_crud_flow 一致）
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.parametrize("board_name, new_board_name", build_crud_params())
def test_board_full_crud_flow(api_board_service, api_board_crud_names):
    # api_board_crud_names：yaml 的名稱加上唯一後綴；測試失敗時由它的 teardown 把留下的看板刪掉
    board_name, new_board_name = api_board_crud_names

    with allure.step('完整 CRUD 流程'):
        with allure.step(f'Create：建立看板「{board_name}」，檢查名稱一致、沒有被關閉'):
            board_id = api_board_service.create_board_and_verify(board_name=board_name).board_id

        with allure.step(f'Read：讀取看板（board_id={board_id}），檢查 id、名稱一致'):
            api_board_service.get_board_and_verify(board_id=board_id, board_name=board_name)

        with allure.step(f'Update：把看板名稱從「{board_name}」改成「{new_board_name}」，再讀一次確認已存到伺服器'):
            api_board_service.update_board_name_and_verify(board_id=board_id, new_board_name=new_board_name)

        with allure.step(f'Delete：刪除看板（board_id={board_id}），再查一次確認回 404'):
            api_board_service.delete_board_and_verify(board_id=board_id)
