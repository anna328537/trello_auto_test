from api_object.operation.operation_trello import TrelloOperation
from api_object.model.trello_list_respond import TrelloListResponse


# 列表相關的 API 操作（原本在 trello_service.py 的 TrelloService）
class ListService:
    def __init__(self, api_root_url, auth_params):
        self.operation = TrelloOperation(api_root_url, auth_params)

    def create_list_and_verify(self, board_id, list_name):
        res = self.operation.create_list(board_id=board_id, list_name=list_name)
        assert res.status_code == 200
        list_model = TrelloListResponse.model_validate(res.json())
        # 確認列表名稱正確、而且建在指定的看板上
        assert list_model.name == list_name
        assert list_model.board_id == board_id
        return list_model

    # 舊版寫法（原本在 trello_service.py 就是註解狀態）
    # def create_list_and_verify(self):
    #     list_name = "test list3333"
    #     res = self.operation.create_list(list_name)
    #     assert res.status_code == 200
    #     return res.json()

    def create_list_and_card_and_verify(self,board_id, list_name, card_name):
        res = self.operation.create_list(board_id, list_name)
        list_id = res.json()['id']
        assert res.status_code == 200
        assert self.operation.create_card(list_id, card_name).status_code == 200

    # ===== 以下是 for UI 測試的 assert =====
    # UI 操作完成後，透過 API 確認資料真的存進 Trello 伺服器

    def get_list_id(self, board_id, list_name):
        # 用列表名稱找出 list_id（CardService 檢查卡片時也會用到，所以不加底線、讓外部可以呼叫）
        lists = self.operation.get_lists_on_a_board(board_id=board_id).json()
        list_ids = [l["id"] for l in lists if l["name"] == list_name]
        assert list_ids, f"看板上找不到列表：{list_name}"
        return list_ids[0]

    def verify_list_on_board(self, board_id, list_name):
        # 確認看板上有這個列表
        self.get_list_id(board_id=board_id, list_name=list_name)
