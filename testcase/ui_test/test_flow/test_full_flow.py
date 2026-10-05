import time

from page_object.pages.board_page_operator import BoardService
from page_object.pages.card_page_operator import CardService
from page_object.pages.list_page_operator import ListService
from page_object.pages.login_page_operator import LoginOperator, LoginService

def test_trello_full_flow(get_driver):

    service = LoginService(get_driver)

    service.login()
    get_driver.expect_url_in_page(r".*/boards.*")
    get_driver.screenshot(path="screen_shot/login_success.png")

    board_service = BoardService(get_driver)
    # 下述代表我叫這個board_service執行board這個function
    board_service.create_board()
    get_driver.screenshot(path="screen_shot/board_created.png")

    # ad_service = ADService(driver)
    # ad_service.clear_ad()
    # time.sleep(5)

    list_service = ListService(get_driver)
    list_service.create_list()

    card_service = CardService(get_driver)
    card_service.create_card()
    get_driver.screenshot(path="screen_shot/card_created.png")

    time.sleep(30)

