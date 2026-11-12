import allure

from utilities.allure_helper import attach_screenshot


# ===== 看板（Board）：用 UI 走一輪完整 CRUD =====
# 目前只跑 Create → Read → Update：Delete、Re-Read 的按鈕沒有 data-testid，
#   改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解（見 BoardOperatorPageLocator 的說明）
# 看板名稱由 board_crud_names fixture 產生（原本名稱、改名後名稱都是唯一的）
#   測試結束後由 fixture 的 teardown 用 API 依兩個名稱找出看板並刪除
# 這個測試不依賴其他測試，可以單獨執行
@allure.feature("Trello UI Test")
@allure.story("看板 CRUD")
class TestTrelloBoard:
    @allure.title('完整 CRUD 流程')
    @allure.description('走一輪 Create → Read → Update（Delete、Re-Read 定位容易壞，先註解）')
    @allure.severity(allure.severity_level.BLOCKER)
    def test_board_full_crud_flow(self, logged_in, get_driver, get_board_service, board_crud_names):
        # logged_in：這個測試的新分頁已套用登入狀態，一開始就在首頁
        board_name, new_board_name = board_crud_names

        with allure.step('完整 CRUD 流程'):
            with allure.step('Create'):
                get_board_service.create_board_and_verify(board_name=board_name)
                attach_screenshot(get_driver, "screen_shot/board_crud_create.png", "Create 後的看板")

            with allure.step('Read'):
                # 從首頁點看板方塊重新進入看板，確認看板名稱一致
                get_board_service.open_board_from_home_and_verify(board_name=board_name)

            with allure.step('Update'):
                get_board_service.update_board_name_and_verify(board_name=board_name, new_board_name=new_board_name)
                attach_screenshot(get_driver, "screen_shot/board_crud_update.png", "Update 後的看板")

            # Delete、Re-Read：沒有 data-testid，改用它們跟旁邊按鈕的相對位置來定位，但容易壞先註解
            # with allure.step('Delete'):
            #     get_board_service.delete_board_and_verify(board_name=new_board_name)
            #     attach_screenshot(get_driver, "screen_shot/board_crud_delete.png", "Delete 後的首頁")
            #
            # with allure.step('Re-Read'):
            #     # 重新前往首頁，向伺服器重新讀一次看板清單，確認看板是真的刪掉了
            #     get_board_service.reload_home_and_verify_board_deleted(board_name=new_board_name)
