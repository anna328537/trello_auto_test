import pytest
from utilities.config_reader import ConfigReader
from core.rest_client import RestClient



# 使用fixture
@pytest.fixture(scope='session')
def api_client():
    config = ConfigReader('config/config.ini')
    return RestClient(config.get('trello', 'base_url'))

@pytest.fixture(scope='session')
def auth_params():
    config = ConfigReader('config/config.ini')
    return {
        'key': config.get('trello', 'api_key'),
        'token': config.get('trello', 'token'),
    }

@pytest.fixture(scope='session')
def get_base_url():
    config = ConfigReader('config/config.ini')
    return config.get('trello', 'base_url')


