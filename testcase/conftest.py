import pytest
from utilities.config_reader import ConfigReader


@pytest.fixture(scope='session')
def get_config():
    return ConfigReader('config/config.ini')