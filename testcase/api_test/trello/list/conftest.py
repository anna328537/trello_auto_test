import allure
import pytest


@pytest.fixture(scope='function')
def api_temp_board(api_board_service, unique_suffix):
    # 列表一定要建在看板上：用 API 建一個暫時看板給這個測試用，測完刪掉
    # default_lists=False：不要 Trello 自動建立的「待辦/進行中/完成」三個列表，看板上只會有測試自己建的列表
    # ===== setup =====
    with allure.step('前置：用 API 建立暫時看板'):
        board = api_board_service.create_board_and_verify(board_name=f"test_board_API 列表測試_{unique_suffix}",
                                                          default_lists=False)

    yield board

    # ===== teardown =====：刪掉看板，裡面的列表（包含封存的）會一起消失，不會留下測試資料
    with allure.step(f'清理：刪除暫時看板（board_id={board.board_id}）'):
        api_board_service.delete_board_and_verify(board_id=board.board_id)
