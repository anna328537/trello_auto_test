import allure
import pytest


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
    with allure.step('清理：刪除測試失敗時留下的看板（正常情況下已被 Delete 步驟刪除）'):
        for name in (unique_board_name, unique_new_board_name):
            api_board_service.delete_board_by_name_and_verify(board_name=name)
