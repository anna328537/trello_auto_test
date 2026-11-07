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

# @pytest.hookimpl(hookwrapper=True)
# def pytest_runtest_makereport(item, call):
#     outcome = yield
#     report = outcome.get_result()
#     if report.when != "call": return
#     if not report.failed: return
#     # Screenshot for UI (PlaywrightDriver)
#     # 課程作業等待我補：目前沒有任何地方設定 item._driver_for_screenshot，driver 永遠是 None，失敗時不會截圖
#     driver = getattr(item, "_driver_for_screenshot", None)
#     if driver:
#         try:
#             # 課程作業等待我補：PlaywrightDriver.screenshot 需要 path 參數，目前沒傳會出錯；allure.attach 也還沒啟用
#             screenshot = driver.screenshot()
#             # allure.attach(screenshot, name="screenshot_on_failure", attachment_type=allure.attachment_type.PNG)
#         except Exception as e:
#             print("Screenshot failed:", e)