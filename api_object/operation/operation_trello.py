from pydantic import TypeAdapter

from api_object.api.api_trello import TrelloAPI
from api_object.model.trello_board_respond import TrelloBoardRequest, TrelloBoardResponse
from api_object.model.trello_card_respond import TrelloCardRequest, TrelloCardResponse


class TrelloOperation(TrelloAPI):

    def __init__(self, api_root_url: str, auth_params):
        super().__init__(api_root_url, auth_params)

    def get_board(self, board_id):
        headers = {"Content-Type": "application/json"}
        return self.get_read_board(headers=headers, board_id=board_id)

    def create_board(self, board_name, default_lists=True):
        headers = {"Content-Type": "application/json"}
        request_model = TrelloBoardRequest(name=board_name, defaultLists=default_lists)
        res = self.post_create_board(headers=headers, json_body=request_model.model_dump(by_alias=True))
        # 跟 create_card 一樣：Operation 層負責把 respond 的 json 轉成 model 再回傳
        return TrelloBoardResponse.model_validate(res.json())

    def delete_board(self, board_id):
        headers = {"Content-Type": "application/json"}
        return self.del_delete_board(headers=headers, board_id=board_id)

    def get_my_boards(self):
        headers = {"Content-Type": "application/json"}
        # 跟 get_card_on_a_list 一樣：把整包 JSON 陣列轉成 model 陣列再回傳
        adapter = TypeAdapter(list[TrelloBoardResponse])
        respond = self.get_read_my_boards(headers=headers)
        return adapter.validate_python(respond.json())

    def get_lists_on_a_board(self, board_id):
        headers = {"Content-Type": "application/json"}
        return self.get_read_lists_on_a_board(headers=headers, board_id=board_id)

    def create_list(self, board_id, list_name):
        headers = {"Content-Type": "application/json"}
        json_body = {"idBoard": board_id,'name':list_name}
        return self.post_create_list(headers=headers, json_body=json_body)

    def create_card(self, list_id, card_name):
        headers = {"Content-Type": "application/json"}
        # json_body= {"idList": "6aa92904ccda231352ecc899", "name": card_name}
        # json_body = {"idList": list_id, "name": card_name}
        request_model = TrelloCardRequest(idList=list_id, name=card_name)

        res = self.post_create_card(headers=headers, json_body=request_model.model_dump(by_alias=True))
        return TrelloCardResponse.model_validate(res.json())
    #   Operation — 層是「怎麼組 payload、!!回什麼!!」
    #   所以!!!我在這裡把 respond 的 json 資料轉換成 trello_card_respond.py 檔案內用 pydantic 統一定義好的 資料模組(model)

    def update_card(self, card_name, card_id):
        headers = {"Content-Type": "application/json"}
        json_body = { "name":  card_name}
        return self.put_update_card(headers=headers, json_body=json_body, card_id=card_id)

    def get_card(self, card_id):
        headers = {"Content-Type": "application/json"}
        return  self.get_read_card(headers=headers, card_id = card_id)

    def delete_card(self, card_id):
        headers = {"Content-Type": "application/json"}
        return self.del_delete_card(headers=headers, card_id= card_id)

    def get_card_on_a_list(self,list_id):
        headers = {"Content-Type": "application/json"}
        # 建立該型別的 Adapter
        adapter = TypeAdapter(list[TrelloCardResponse])
        respond =  self.get_read_card_in_a_list(header=headers, list_id=list_id)
        # 直接把整包 JSON 陣列轉成 model 陣列
        cards = adapter.validate_python(respond.json())
        return cards