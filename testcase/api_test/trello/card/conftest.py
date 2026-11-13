import allure
import pytest


@pytest.fixture(scope='session')
def get_list_id(get_config):
    return get_config.get('trello', 'list_id')


@pytest.fixture(scope='session')
def get_board_id(get_config):
    return get_config.get('trello','board_id')

@pytest.fixture(scope='function')
def create_card_id(api_card_service, get_list_id, create_name):
    # fixture 裡的 allure.step 會記錄在報告的 Set up（yield 前）/ Tear down（yield 後）區塊
    # ===== setup =====
    with allure.step(f'Create：在列表建立卡片「{create_name}」，檢查名稱一致'):
        card_id = api_card_service.create_card_and_verify(get_list_id, create_name)

    yield card_id

    # ===== teardown =====
    with allure.step(f'Delete：刪除卡片（card_id={card_id}），檢查回應成功'):
        api_card_service.delete_card_and_verify(card_id=card_id)

#問一下clear_up這邊用function跟session差別在哪邊, 這邊沒有RETURN 東西, 用哪一個有甚麼差
@pytest.fixture(scope='session')
def clear_up(get_list_id,api_card_service):
    with allure.step('前置清理：刪除列表裡之前殘留、名稱以 test_ 開頭的卡片'):
        api_card_service.cleanup_all_test_cards(list_id=get_list_id)

