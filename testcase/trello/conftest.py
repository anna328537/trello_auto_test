import pytest
from service.api_service.trello_service import TrelloService
from utilities.config_reader import ConfigReader

@pytest.fixture(scope='session')
def get_config():
    return ConfigReader('config/config.ini')


@pytest.fixture(scope='session')
def trello_service(get_base_url, auth_params):
    return TrelloService(get_base_url, auth_params)