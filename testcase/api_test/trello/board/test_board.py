import allure
# fixture 不需要 import，pytest 會自動從 conftest.py 注入
# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入


@allure.feature("Trello API Test")
@allure.story("看板 CRUD")
@allure.title('完整 CRUD 流程')
@allure.description('透過 API 走一輪 Create → Read → Update → Delete，刪除後再查一次確認回 404')
# severity BLOCKER：看板是列表、卡片的前提，看板的建立、讀取、更新、刪除壞掉的話其他功能都無法使用（跟 UI 的 test_board_full_crud_flow 一致）
@allure.severity(allure.severity_level.BLOCKER)
def test_board_full_crud_flow(api_board_service, api_board_crud_names):
    # api_board_crud_names：yaml 的名稱加上唯一後綴；測試失敗時由它的 teardown 把留下的看板刪掉
    board_name, new_board_name = api_board_crud_names

    # Create
    board_id = api_board_service.create_board_and_verify(board_name=board_name).board_id

    # Read
    api_board_service.get_board_and_verify(board_id=board_id, board_name=board_name)

    # Update
    api_board_service.update_board_name_and_verify(board_id=board_id, new_board_name=new_board_name)

    # Delete：刪除後再查一次確認回 404
    api_board_service.delete_board_and_verify(board_id=board_id)
