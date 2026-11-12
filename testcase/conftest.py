import allure
import pytest
from utilities.config_reader import ConfigReader
# 跟 UI 的 BoardService、ListService、CardService 同名，所以取別名 Api...
from service.api_service.board_service import BoardService as ApiBoardService
from service.api_service.list_service import ListService as ApiListService
from service.api_service.card_service import CardService as ApiCardService


@pytest.fixture(scope='session')
def get_config():
    return ConfigReader('config/config.ini')

# 以下 fixture 放在最上層 conftest，api_test 與 ui_test 都能共用
# （例如 UI 測試用 API 建立看板當 setup）
@pytest.fixture(scope='session')
def auth_params(get_config):
    return {
        'key': get_config.get('trello', 'api_key'),
        'token': get_config.get('trello', 'token'),
    }

@pytest.fixture(scope='session')
def get_base_url(get_config):
    return get_config.get('trello', 'base_url')

# API 的看板、列表、卡片 Service（service/api_service/ 底下）
# 加上 api_ 前綴，避免跟 UI 的 get_board_service、get_list_service、get_card_service 搞混
@pytest.fixture(scope='session')
def api_board_service(get_base_url, auth_params):
    return ApiBoardService(get_base_url, auth_params)

@pytest.fixture(scope='session')
def api_list_service(get_base_url, auth_params):
    return ApiListService(get_base_url, auth_params)

@pytest.fixture(scope='session')
def api_card_service(get_base_url, auth_params):
    return ApiCardService(get_base_url, auth_params)

# ===== UI 測試失敗時自動截圖，附到 allure 報告） =====
# pytest_runtest_makereport 是 pytest 的 hook：每個測試的 setup、call（測試本體）、teardown 跑完都會呼叫一次
# 測試檔不用改任何一行，只要是有用到 get_driver 的 UI 測試，失敗時就會自動截圖
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    # 原本只處理「測試本體」失敗；這裡多加 setup 失敗也截圖：前置條件失敗（例如 ui_temp_board 建看板失敗）也截圖
    # 不看 teardown：teardown 時 get_driver 已經把分頁關掉了，截不到圖
    if report.when not in ("setup", "call"):
        return
    if not report.failed:
        return
    # 補完缺口 1：driver 由 ui_test/conftest.py 的 get_driver 掛在 item（這個測試）身上
    # API 測試沒有 get_driver，拿到 None 就不截圖
    driver = getattr(item, "_driver_for_screenshot", None)
    if driver:
        try:
            # 補完缺口 2：PlaywrightDriver.screenshot 一定要傳 path、回傳的不是圖片內容，
            # 所以改用 Playwright 原生的 page.screenshot()：不傳 path 時直接回傳圖片內容（bytes），不用存檔
            # （不改底層 PlaywrightDriver，只透過它提供的 page 屬性）
            screenshot = driver.page.screenshot()
            allure.attach(screenshot, name="screenshot_on_failure", attachment_type=allure.attachment_type.PNG)
        except Exception as e:
            # 截圖本身失敗（例如瀏覽器已經關了）不能影響測試結果，只印出原因
            print("Screenshot failed:", e)