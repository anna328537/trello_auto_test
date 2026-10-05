import pytest


@pytest.fixture(scope='session')
def get_list_id(get_config):
    return get_config.get('trello', 'list_id')


@pytest.fixture(scope='session')
def get_board_id(get_config):
    return get_config.get('trello','board_id')

@pytest.fixture(scope='session')
def clear_up(get_list_id,trello_service):
    trello_service.cleanup_all_test_cards(list_id=get_list_id)