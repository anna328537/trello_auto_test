import pytest
from core.rest_client import RestClient

# 使用fixture，用config
@pytest.fixture(scope='session')
def api_client(get_config):
    return RestClient(get_config.get('trello', 'base_url'))

@pytest.fixture(scope='session')
def auth_params(get_config):
    return {
        'key': get_config.get('trello', 'api_key'),
        'token': get_config.get('trello', 'token'),
    }

@pytest.fixture(scope='session')
def get_base_url(get_config):
    return get_config.get('trello', 'base_url')


