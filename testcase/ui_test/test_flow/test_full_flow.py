import time

import pytest

from page_object.pages.board_page_operator import BoardService
from page_object.pages.card_page_operator import CardService
from page_object.pages.list_page_operator import ListService
from page_object.pages.login_page_operator import LoginOperator, LoginService
from testcase.api_test.trello.card.test_card import api_yaml_data
from utilities.yaml_reader import YamlReader

ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')
create_case = ui_yaml_data.get('create_card_cases')

def create_ui_params():

    param_list = []
    for c in create_case:
        param_list.append(pytest.param(c["name"], c["desc"]))
    print(param_list)
    return  param_list


def test_login_to_create_list(login_service, get_driver, get_board_service, get_list_service):

    login_service.login()
    get_driver.expect_url_in_page(r".*/boards.*")
    get_driver.screenshot(path="screen_shot/login_success.png")

    get_board_service.create_board()
    get_driver.screenshot(path="screen_shot/board_created.png")

    # ad_service = ADService(driver)
    # ad_service.clear_ad()

    get_list_service.create_list()

@pytest.mark.parametrize('name, desc', create_ui_params())
def test_trello_full_flow(get_driver, get_card_service, name, desc):

    get_card_service.create_card(card_name=name, card_desc=desc)
    get_driver.screenshot(path="screen_shot/card_created.png")

    time.sleep(10)

# 拆分檔案
# 資料用fixture
# 用yaml去產資料
# 用UI去新增卡片