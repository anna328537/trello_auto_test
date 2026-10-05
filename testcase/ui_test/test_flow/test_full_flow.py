import time

from page_object.pages.board_page_operator import BoardService
from page_object.pages.card_page_operator import CardService
from page_object.pages.list_page_operator import ListService
from page_object.pages.login_page_operator import LoginOperator, LoginService

def test_trello_full_flow(get_driver, login_service, get_board_service,get_list_service,get_card_service):

    login_service.login()
    get_driver.expect_url_in_page(r".*/boards.*")
    get_driver.screenshot(path="screen_shot/login_success.png")

    get_board_service.create_board()
    get_driver.screenshot(path="screen_shot/board_created.png")

    # ad_service = ADService(driver)
    # ad_service.clear_ad()

    get_list_service.create_list()
    get_card_service.create_card()
    get_driver.screenshot(path="screen_shot/card_created.png")

    time.sleep(30)

# 拆分檔案
# 資料用fixture
# 用yaml去產資料
# 用UI去新增卡片