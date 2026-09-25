import pytest

from utilities.config_reader import ConfigReader

@pytest.fixture
def get_list_id():
    config = ConfigReader('config/config.ini')
    return config.get('trello', 'list_id')
