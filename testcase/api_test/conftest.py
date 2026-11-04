import pytest
from core.rest_client import RestClient

# 使用fixture，用config
# auth_params、get_base_url 已移到 testcase/conftest.py 讓 UI 測試也能共用
@pytest.fixture(scope='session')
def api_client(get_config):
    return RestClient(get_config.get('trello', 'base_url'))
