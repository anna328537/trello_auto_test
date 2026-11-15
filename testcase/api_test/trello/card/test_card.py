# fixture 不需要 import，pytest 會自動從 conftest.py 注入
import allure

# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入

# 測 更新
# @pytest.mark.parametrize("origin_name, update_name", build_update_params())
# def test_case_update(api_card_service, get_list_id, origin_name, update_name):
#     card_id = api_card_service.create_card_and_verify(get_list_id, origin_name)
#     api_card_service.update_card_and_verify(update_name, card_id)



# @pytest.mark.parametrize("create_name, update_name", build_card_crud_params())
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
def test_card_full_crud_flow(api_card_service, get_list_id, create_name, update_name, clear_up, create_card_id):
    # Create & Delete：由 create_card_id fixture 負責，Service 的步驟會記錄在 allure 報告的 Set up / Tear down 區塊

    # Read
    api_card_service.get_card_and_verify(create_card_id)

    # Update
    api_card_service.update_card_and_verify(update_name, create_card_id)



