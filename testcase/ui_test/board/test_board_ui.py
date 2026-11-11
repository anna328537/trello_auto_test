import allure

from utilities.allure_helper import attach_screenshot


# ===== 看板（Board）：用 UI 建立看板 =====
# 看板名稱由 ui_board_name fixture 產生（加上時間，避免重複），測試結束後用 API 依名稱刪除
# 這個測試只測「建立看板」，不依賴其他測試，可以單獨執行
# allure：class 上放 feature、story（分組用）；title、description、severity 放在每個測試上
@allure.feature("Trello UI Test")
@allure.story("建立-看板 Create-Board")
class TestBoardUI:
    @allure.title("建立 Trello Board")
    @allure.description("透過 點擊建立 Board")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_board(self, login_service, get_driver, get_board_service, ui_board_name):
        with allure.step('前置條件：回到首頁'):
            # 瀏覽器是 session 共用，上一個測試可能讓畫面停在其他頁（例如已刪除的看板頁）
            get_board_service.go_to_home()

        with allure.step(f'建立看板「{ui_board_name}」'):
            with allure.step('上方「建立」→「建立看板」→ 輸入看板名稱 →「建立」'):
                get_board_service.create_board(board_name=ui_board_name)
            with allure.step('檢查目前在看板頁，而且上方顯示的看板名稱一致'):
                get_board_service.verify_board_created(board_name=ui_board_name)
                attach_screenshot(get_driver, "screen_shot/board_ui_created.png", "建立後的看板")
