import pytest
from service.api_service.trello_service import TrelloService

@pytest.fixture(scope='session')
def trello_service(get_base_url, auth_params):
    return TrelloService(get_base_url, auth_params)