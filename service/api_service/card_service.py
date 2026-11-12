from api_object.operation.operation_trello import TrelloOperation
from service.api_service.list_service import ListService



class CardService:
    def __init__(self, api_root_url, auth_params):
        self.operation = TrelloOperation(api_root_url, auth_params)
        # 檢查卡片時要先用列表名稱找出 list_id，這件事屬於列表，所以交給 ListService 處理
        self.list_service = ListService(api_root_url, auth_params)

    def create_card_and_verify(self, list_id, card_name):
        card_model = self.operation.create_card(list_id=list_id, card_name=card_name)
        # 因為我在 operation_trello.py 的 create_card 已經轉換好 model 了(model_validate(res.json()))
        # 所以我下方可以直接用.的點到model內的變數 name
        assert card_model.name == card_name
        # assert res.status_code == 200
        return card_model.card_id

    def update_card_and_verify(self, new_name, card_id):
        assert self.operation.update_card(card_name=new_name, card_id=card_id).status_code == 200

    def get_card_and_verify(self, card_id):
        assert self.operation.get_card(card_id=card_id).status_code == 200

    def delete_card_and_verify(self, card_id):
        assert self.operation.delete_card(card_id=card_id).status_code == 200
        print(self.operation.get_card(card_id=card_id).status_code)
        # 實際上我有刪成功，但她還是會給我200

    def cleanup_all_test_cards(self, list_id):
        all_card = self.operation.get_card_on_a_list(list_id = list_id)
        delete_card_ids = []
        for b in all_card:
            if b.name and b.name.startswith('test_'):
                delete_card_ids.append(b.card_id)

        for c in delete_card_ids:
            self.delete_card_and_verify(card_id=c)

    # ===== 以下是用 API 查詢伺服器資料並驗證的方法 =====
    # 只負責用 API 確認資料真的存進 Trello 伺服器，不管呼叫的是 API 測試還是 UI 測試

    def get_cards_in_list_and_verify(self, board_id, list_name, card_names):
        # 確認列表裡的卡片名稱、數量、順序都跟預期一樣
        list_id = self.list_service.get_list_id_and_verify(board_id=board_id, list_name=list_name)
        actual_names = [c.name for c in self.operation.get_card_on_a_list(list_id=list_id)]
        assert actual_names == card_names, f"列表 {list_name} 的卡片不符：預期 {card_names}，實際 {actual_names}"

    def get_card_desc_and_verify(self, board_id, list_name, card_name, card_desc):
        # 確認卡片描述有存進去
        list_id = self.list_service.get_list_id_and_verify(board_id=board_id, list_name=list_name)
        card_ids = [c.card_id for c in self.operation.get_card_on_a_list(list_id=list_id) if c.name == card_name]
        assert card_ids, f"列表 {list_name} 裡找不到卡片：{card_name}"
        actual_desc = self.operation.get_card(card_id=card_ids[0]).json()["desc"]
        assert actual_desc == card_desc, f"卡片 {card_name} 的描述不符：預期 {card_desc}，實際 {actual_desc}"
