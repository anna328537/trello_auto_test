import time

import pytest

from utilities.yaml_reader import YamlReader

ui_yaml_data = YamlReader('utilities/test_data/trello/ui_test_case.yaml')
create_case = ui_yaml_data.get('create_card_cases')

def create_ui_params():

    param_list = []
    for c in create_case:
        param_list.append(pytest.param(c["name"], c["desc"]))
    print(param_list)
    return  param_list

@pytest.fixture(scope="session")
def session():
    print("session")

@pytest.fixture(scope="module")
def module():
    print("module")

@pytest.fixture(scope="class")
def class_a():
    print("class")

@pytest.fixture(scope="function")
def function():
    print("function")

class TestClass:
    def test_case_1(self, function):
        pass
    def test_case_2(self, function):
        pass
    def test_case_3(self, function):
        pass

# [case結束都會清理 cookie localhost session 執行快
# 瀏覽器啟動一次 case跑完了cookie clean_up
# clean_up scope就必須是 function]
# 希望每一個case都是乾淨的瀏覽器-> function
# 但一班情情況下我用class -> class裡面的test case都是同類型、同類型的瀏覽器可以共用cookie


# 3 case 1 class
# session
# module
# class
# function
# function
# function
# 5 case 3 class
# session
# module
# module
# module
# class
# class
# class
# function
# function
# function
# function
# function
# def test_login_to_create_list(login_service, get_driver, get_board_service, get_list_service):
#     get_list_service.create_list()


    # API create board setup
    # # house keeping
    #
    #
    # # ad_service = ADService(driver)
    # # ad_service.clear_ad()
    #
    #
    # API board delete teardown
    # login_service.login() -> setup
    # get_driver.expect_url_in_page(r".*/boards.*") -> log
    # get_driver.screenshot(path="screen_shot/login_success.png") ->login setup
    # get_board_service.create_board()
    # get_driver.screenshot(path="screen_shot/board_created.png") \ create board setup
    #
    # teardown -> api
# def test_create_flow(login_service, get_driver, get_board_service, get_list_service, get_card_service):
#     # login_setup
#     # login_service.login() -> setup
#     # get_driver.screenshot(path="screen_shot/login_success.png") ->login setup
#     # get_board_service.create_board() -> API setup
#     list_name_1 = get_list_service.create_list()
#     list_name_2 = get_list_service.create_list()
#     for list_name in [list_name_1, list_name_2]:
#         get_list_service.create_list(list_name=list_name)
#     list_name_3 = get_list_service.create_list()
    # teardown -> api

# @pytest.mark.parametrize('name, desc', create_ui_params())
# def test_trello_full_flow(login_service, get_board_service, get_list_service, get_driver, get_card_service, name, desc):
#     login_service.login()
#     get_board_service.create_board()
#     get_list_service.create_list()
#     get_card_service.create_card(card_name=name)這裡卡片名我可以自定義
#     get_card_service.add_card_desc(card_name=name, card_desc=desc)
#     get_driver.screenshot(path="screen_shot/card_created.png")
#
#     time.sleep(3)
#
# def test_card_delete(login_service, get_driver, get_board_service, get_list_service, get_card_service):
#     login_service.login()
#     get_board_service.create_board()
#     get_list_service.create_list()
#     get_card_service.create_card(card_name="test_card_delete") 預設的卡片名稱
#     get_card_service.delete_card

# 拆分檔案
# 資料用fixture
# 用yaml去產資料
# 用UI去新增卡片