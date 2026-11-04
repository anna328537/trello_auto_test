import pytest
from utilities.config_reader import ConfigReader
from service.api_service.trello_service import TrelloService


@pytest.fixture(scope='session')
def get_config():
    return ConfigReader('config/config.ini')

# 以下 fixture 放在最上層 conftest，api_test 與 ui_test 都能共用
# （例如 UI 測試用 API 建立看板當 setup）
@pytest.fixture(scope='session')
def auth_params(get_config):
    return {
        'key': get_config.get('trello', 'api_key'),
        'token': get_config.get('trello', 'token'),
    }

@pytest.fixture(scope='session')
def get_base_url(get_config):
    return get_config.get('trello', 'base_url')

@pytest.fixture(scope='session')
def trello_service(get_base_url, auth_params):
    return TrelloService(get_base_url, auth_params)
