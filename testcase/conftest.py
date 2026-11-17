import json
import shutil
import subprocess
from pathlib import Path

import allure
import pytest
from utilities.config_reader import ConfigReader
# 跟 UI 的 BoardService、ListService、CardService 同名，所以取別名 Api...
from service.api_service.board_service import BoardService as ApiBoardService
from service.api_service.list_service import ListService as ApiListService
from service.api_service.card_service import CardService as ApiCardService


@pytest.fixture(scope='session')
def get_config():
    # 一般設定（網址、board_id 等），可以 commit
    return ConfigReader('config/config.ini')


@pytest.fixture(scope='session')
def get_token():
    # 機密（API key、token、UI 帳號密碼），放在 config/token.json，已加進 .gitignore，不可 commit
    # 格式：{"trello": {"api_key": "...", "token": "..."}, "trello_ui": {"username": "...", "password": "..."}}
    token_path = Path(__file__).resolve().parents[1] / 'config' / 'token.json'
    if not token_path.exists():
        raise FileNotFoundError(f'找不到機密檔：{token_path}，請依上方格式自行建立')
    with open(token_path, encoding='utf-8') as f:
        return json.load(f)

# 以下 fixture 放在最上層 conftest，api_test 與 ui_test 都能共用
# （例如 UI 測試用 API 建立看板當 setup）
@pytest.fixture(scope='session')
def auth_params(get_token):
    return {
        'key': get_token['trello']['api_key'],
        'token': get_token['trello']['token'],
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

def _find_allure_cmd():
    # 用 scoop 安裝的 allure：優先直接用真正的 allure.bat
    # 原因：shutil.which 找到的是 scoop 的捷徑檔 scoop/shims/allure.cmd，捷徑檔裡寫死了 allure.bat 的完整路徑；
    # 使用者資料夾名稱是中文時，Windows 的 cmd（cp950）讀捷徑檔會把中文路徑讀錯，出現「系統找不到指定的路徑」
    # 直接呼叫 allure.bat 時，路徑由 Python 傳進去，中文不會讀錯
    scoop_allure = Path.home() / "scoop" / "apps" / "allure" / "current" / "bin" / "allure.bat"
    if scoop_allure.exists():
        return str(scoop_allure)
    # 不是用 scoop 安裝的（例如 npm、手動安裝），就照一般方式從 PATH 找
    return shutil.which("allure")


# ===== 測試全部跑完後，自動產生 allure 報告 =====
# pytest 只會把結果寫進 allure-results（pytest.ini 的 --alluredir），不會自動產生報告
# 沒有重新 allure generate 的話，allure-report/index.html 會一直是舊的那份
# 所以在整次執行結束時（pytest_sessionfinish）自動執行：
#   allure generate allure-results -o allure-report --clean --single-file
# 產生後直接打開 allure-report/index.html 就是這次的結果
# trylast=True：排在其他 plugin（包含 allure 自己）之後才執行，確保結果都寫完了才產生報告
@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    # 之後如果用 pytest-xdist 平行執行，每個 worker 也會呼叫這個 hook；只讓主程序產生一次報告
    if hasattr(session.config, "workerinput"):
        return
    # 有些執行方式不會寫 allure 結果（例如 --collect-only 只收集測試），這時不用產生報告
    results_dir = session.config.getoption("allure_report_dir", default=None)
    if not results_dir or session.config.getoption("collectonly"):
        return
    # 找不到 allure 指令（電腦沒裝 allure CLI）就只提示，不影響測試結果
    allure_cmd = _find_allure_cmd()
    if allure_cmd is None:
        print("\n[allure] 找不到 allure 指令，略過自動產生報告")
        return
    try:
        subprocess.run([allure_cmd, "generate", results_dir, "-o", "allure-report", "--clean", "--single-file"],
                       check=True, capture_output=True, timeout=180)
        print("\n[allure] 報告已產生：allure-report/index.html")
    except Exception as e:
        # 產生報告失敗也不能讓測試變成失敗，只印出原因
        print("\n[allure] 自動產生報告失敗：", e)
