import allure
from api_object.operation.operation_trello import TrelloOperation
from api_object.model.trello_list_respond import TrelloListResponse



class ListService:
    def __init__(self, api_root_url, auth_params):
        self.operation = TrelloOperation(api_root_url, auth_params)

    @allure.step('API 在看板建立列表 {list_name}，檢查名稱、所屬看板一致')
    def create_list_and_verify(self, board_id, list_name):
        res = self.operation.create_list(board_id=board_id, list_name=list_name)
        assert res.status_code == 200
        list_model = TrelloListResponse.model_validate(res.json())
        # 確認列表名稱正確、而且建在指定的看板上
        assert list_model.name == list_name
        assert list_model.board_id == board_id
        return list_model

    @allure.step('API 讀取列表（list_id={list_id}），檢查名稱是 {list_name}、沒有被封存')
    def get_list_and_verify(self, list_id, list_name, board_id):
        # 讀取列表，確認名稱、所屬看板跟預期一樣，而且沒有被封存
        list_model = self.operation.get_list(list_id=list_id)
        assert list_model.list_id == list_id
        assert list_model.name == list_name
        assert list_model.board_id == board_id
        assert list_model.closed is False
        return list_model

    @allure.step('API 把列表（list_id={list_id}）改名為 {new_list_name}，再讀一次確認已存到伺服器')
    def update_list_name_and_verify(self, list_id, new_list_name, board_id):
        # 1. 修改後 Trello 回傳的列表名稱要是新名稱
        list_model = self.operation.update_list(list_id=list_id, new_list_name=new_list_name)
        assert list_model.name == new_list_name
        # 2. 再讀一次，確認新名稱真的存到伺服器
        self.get_list_and_verify(list_id=list_id, list_name=new_list_name, board_id=board_id)
        return list_model

    @allure.step('API 封存列表（list_id={list_id}），再讀一次確認 closed=True、看板上已找不到它')
    def archive_list_and_verify(self, list_id, board_id):
        # Trello 的列表不能真的刪除，「刪除」= 封存（archive）
        # 1. 封存後 Trello 回傳的 closed 要是 True
        assert self.operation.archive_list(list_id=list_id).closed is True
        # 2. 再讀一次，確認伺服器上的列表已經是封存狀態
        assert self.operation.get_list(list_id=list_id).closed is True
        # 3. 看板上的列表（預設只回傳未封存的）裡已經找不到它
        open_list_ids = [l["id"] for l in self.operation.get_lists_on_a_board(board_id=board_id).json()]
        assert list_id not in open_list_ids, f"列表封存後還出現在看板上：{list_id}"


    def create_list_and_card_and_verify(self,board_id, list_name, card_name):
        res = self.operation.create_list(board_id, list_name)
        list_id = res.json()['id']
        assert res.status_code == 200
        assert self.operation.create_card(list_id, card_name).status_code == 200

    # ===== 以下是用 API 查詢伺服器資料並驗證的方法 =====
    # 只負責用 API 確認資料真的存進 Trello 伺服器，不管呼叫的是 API 測試還是 UI 測試

    @allure.step('API 找出列表 {list_name} 的 list_id')
    def get_list_id_and_verify(self, board_id, list_name):
        # 用列表名稱找出 list_id（CardService 檢查卡片時也會用到，所以不加底線、讓外部可以呼叫）
        lists = self.operation.get_lists_on_a_board(board_id=board_id).json()
        list_ids = [l["id"] for l in lists if l["name"] == list_name]
        assert list_ids, f"看板上找不到列表：{list_name}"
        return list_ids[0]

    @allure.step('API 確認看板上有列表 {list_name}')
    def get_list_on_board_and_verify(self, board_id, list_name):
        # 確認看板上有這個列表
        self.get_list_id_and_verify(board_id=board_id, list_name=list_name)
