import pytest


@pytest.fixture(scope='session')
def get_list_id(get_config):
    return get_config.get('trello', 'list_id')


@pytest.fixture(scope='session')
def get_board_id(get_config):
    return get_config.get('trello','board_id')

@pytest.fixture(scope='function')
def create_card_id(trello_service, get_list_id, create_name):
    # ===== setup =====
    card_id = trello_service.create_card_and_verify(get_list_id, create_name)

    yield card_id

    # ===== teardown =====
    trello_service.delete_card_and_verify(card_id=card_id)

#問一下clear_up這邊用function跟session差別在哪邊, 這邊沒有RETURN 東西, 用哪一個有甚麼差
@pytest.fixture(scope='function')
def clear_up(get_list_id,trello_service):
    yield
    trello_service.cleanup_all_test_cards(list_id=get_list_id)

