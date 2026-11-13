import time
import uuid

import pytest

# API 的 service fixture（api_board_service、api_list_service、api_card_service）放在 testcase/conftest.py，讓 api_test 與 ui_test 共用


@pytest.fixture(scope='function')
def unique_suffix():
    # 給測試名稱加的唯一後綴：「時間 + uuid 前 8 碼」，例如 20261113234606_1a2b3c4d
    # 保證每次執行的看板名稱都不一樣，依名稱刪除時不會刪到別的看板
    return f"{time.strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}"
