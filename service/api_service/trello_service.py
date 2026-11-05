from functools import wraps

from api_object.operation.operation_trello import TrelloOperation
from api_object.model.trello_card_respond import TrelloCardResponse


class TrelloService:
    def __init__(self, api_root_url, auth_params):
        # self.api_root_url = api_root_url
        self.operation = TrelloOperation(api_root_url, auth_params)
    def create_board_and_verify(self, board_name, default_lists=True):
        board_model = self.operation.create_board(board_name=board_name, default_lists=default_lists)
        assert board_model.name == board_name
        assert board_model.closed is False
        # 回傳整個 model：UI 測試需要 url 才能 goto 到看板，teardown 刪除時需要 board_id
        return board_model

    # def get_board_and_verify(self, board_id):
    #     res = self.operation.get_board(board_id)
    #     assert res.status_code == 200
    #
    # def get_lists_on_a_board_and_verify(self):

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

    def delete_board_and_verify(self, board_id):
        assert self.operation.delete_board(board_id=board_id).status_code == 200
        # 刪除後再查一次，應該要找不到（404）
        assert self.operation.get_board(board_id=board_id).status_code == 404

    def delete_board_by_name_and_verify(self, board_name):
        # 用看板名稱找出看板再刪除：給「用 UI 建立的看板」做 teardown 用（UI 建立時拿不到 board_id）
        # 找不到就不刪：代表測試在 UI 建立看板之前就失敗了，沒有看板需要清除
        for board in self.operation.get_my_boards():
            if board.name == board_name:
                self.delete_board_and_verify(board_id=board.board_id)

    def delete_card_and_verify(self, card_id):
        assert self.operation.delete_card(card_id=card_id).status_code == 200
        print(self.operation.get_card(card_id=card_id).status_code)
        # 實際上我有刪成功，但她還是會給我200

    def full_card_crud_flow(self, list_id, initial_name, updated_name):
        create_res = self.operation.create_card(list_id=list_id,card_name=initial_name)
        card_id = create_res.json()['id']
        # card_model = TrelloCardResponse.model_validate(create_res.json())
        self.get_card_and_verify(card_id=card_id)
        self.update_card_and_verify(new_name=updated_name, card_id=card_id)
        self.delete_card_and_verify(card_id=card_id)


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
#

    def cleanup_all_test_cards(self, list_id):
        all_card = self.operation.get_card_on_a_list(list_id = list_id)
        delete_card_ids = []
        for b in all_card:
            if b.name and b.name.startswith('test_'):
                delete_card_ids.append(b.card_id)

        for c in delete_card_ids:
            self.delete_card_and_verify(card_id=c)

    # ===== 以下是 for UI 測試的 assert =====
    # UI 操作完成後，透過 API 確認資料真的存進 Trello 伺服器

    def _get_list_id(self, board_id, list_name):
        # 內部用：用列表名稱找出 list_id
        lists = self.operation.get_lists_on_a_board(board_id=board_id).json()
        list_ids = [l["id"] for l in lists if l["name"] == list_name]
        assert list_ids, f"看板上找不到列表：{list_name}"
        return list_ids[0]

    def verify_list_on_board(self, board_id, list_name):
        # 確認看板上有這個列表
        self._get_list_id(board_id=board_id, list_name=list_name)

    def verify_cards_in_list(self, board_id, list_name, card_names):
        # 確認列表裡的卡片名稱、數量、順序都跟預期一樣
        list_id = self._get_list_id(board_id=board_id, list_name=list_name)
        actual_names = [c.name for c in self.operation.get_card_on_a_list(list_id=list_id)]
        assert actual_names == card_names, f"列表 {list_name} 的卡片不符：預期 {card_names}，實際 {actual_names}"

    def verify_card_desc(self, board_id, list_name, card_name, card_desc):
        # 確認卡片描述有存進去
        list_id = self._get_list_id(board_id=board_id, list_name=list_name)
        card_ids = [c.card_id for c in self.operation.get_card_on_a_list(list_id=list_id) if c.name == card_name]
        assert card_ids, f"列表 {list_name} 裡找不到卡片：{card_name}"
        actual_desc = self.operation.get_card(card_id=card_ids[0]).json()["desc"]
        assert actual_desc == card_desc, f"卡片 {card_name} 的描述不符：預期 {card_desc}，實際 {actual_desc}"


