import allure
# fixture 不需要 import，pytest 會自動從 conftest.py 注入
# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入


@allure.feature("Trello API Test")
@allure.story("列表 CRUD")
@allure.title('完整 CRUD 流程')
@allure.description('透過 API 走一輪 Create → Read → Update → Delete（Trello 的列表不能真的刪除，Delete = 封存），'
                    '封存後再讀一次確認 closed=True、看板上已找不到它')
# severity BLOCKER：列表是卡片的前提，列表的建立、讀取、更新、封存壞掉的話卡片相關功能都無法使用（跟 UI 的 test_list_full_crud_flow 一致）
@allure.severity(allure.severity_level.BLOCKER)
def test_list_full_crud_flow(api_list_service, api_temp_board, list_name, new_list_name):
    # api_temp_board：用 API 建立的暫時看板，測完由它的 teardown 刪除
    board_id = api_temp_board.board_id

    # Create
    list_id = api_list_service.create_list_and_verify(board_id=board_id, list_name=list_name).list_id

    # Read
    api_list_service.get_list_and_verify(list_id=list_id, list_name=list_name, board_id=board_id)

    # Update
    api_list_service.update_list_name_and_verify(list_id=list_id, new_list_name=new_list_name,
                                                 board_id=board_id)

    # Delete（封存）
    api_list_service.archive_list_and_verify(list_id=list_id, board_id=board_id)
