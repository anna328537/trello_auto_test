from pydantic import TypeAdapter

from api_object.api.api_trello_board import TrelloBoardAPI
from api_object.api.api_trello_list import TrelloListAPI
from api_object.api.api_trello_card import TrelloCardAPI
from api_object.model.trello_board_respond import TrelloBoardRequest, TrelloBoardResponse, TrelloBoardUpdateRequest
from api_object.model.trello_card_respond import TrelloCardRequest, TrelloCardResponse, TrelloCardUpdateRequest
from api_object.model.trello_list_respond import TrelloListRequest, TrelloListResponse, TrelloListUpdateRequest, TrelloListArchiveRequest


# Path 層依資源分成 board、list、card 三個檔，Operation 同時繼承三個，就能呼叫全部的 Path 方法
class TrelloOperation(TrelloBoardAPI, TrelloListAPI, TrelloCardAPI):

    def __init__(self, api_root_url: str, auth_params):
        super().__init__(api_root_url, auth_params)

    def get_board(self, board_id) -> TrelloBoardResponse:
        # 看板存在時才用這個：把 respond 的 json 轉成 model 回傳
        headers = {"Content-Type": "application/json"}
        res = self.get_read_board(headers=headers, board_id=board_id)
        return TrelloBoardResponse.model_validate(res.json())

    def get_board_status_code(self, board_id) -> int:
        # 給「刪除後確認看板不存在」用：看板不存在時 Trello 回 404，內容只是一段文字、不是看板 JSON，
        # 沒辦法轉成 model，所以這裡只回傳 status code
        headers = {"Content-Type": "application/json"}
        return self.get_read_board(headers=headers, board_id=board_id).status_code

    def create_board(self, board_name, default_lists=True) -> TrelloBoardResponse:
        headers = {"Content-Type": "application/json"}
        request_model = TrelloBoardRequest(name=board_name, defaultLists=default_lists)
        res = self.post_create_board(headers=headers, json_body=request_model.model_dump(by_alias=True))
        # 跟 create_card 一樣：Operation 層負責把 respond 的 json 轉成 model 再回傳
        return TrelloBoardResponse.model_validate(res.json())

    def update_board(self, board_id, new_board_name) -> TrelloBoardResponse:
        headers = {"Content-Type": "application/json"}
        request_model = TrelloBoardUpdateRequest(name=new_board_name)
        res = self.put_update_board(headers=headers, json_body=request_model.model_dump(by_alias=True),
                                    board_id=board_id)
        return TrelloBoardResponse.model_validate(res.json())

    def delete_board(self, board_id) -> int:
        # 刪除後的回應不是看板資料，沒辦法轉成 model，所以只回傳 status code
        headers = {"Content-Type": "application/json"}
        return self.del_delete_board(headers=headers, board_id=board_id).status_code

    def get_my_boards(self):
        headers = {"Content-Type": "application/json"}
        # 跟 get_card_on_a_list 一樣：把整包 JSON 陣列轉成 model 陣列再回傳
        adapter = TypeAdapter(list[TrelloBoardResponse])
        respond = self.get_read_my_boards(headers=headers)
        return adapter.validate_python(respond.json())

    def get_lists_on_a_board(self, board_id) -> list[TrelloListResponse]:
        headers = {"Content-Type": "application/json"}
        adapter = TypeAdapter(list[TrelloListResponse])
        res = self.get_read_lists_on_a_board(headers=headers, board_id=board_id)
        return adapter.validate_python(res.json())

    def create_list(self, board_id, list_name) -> TrelloListResponse:
        headers = {"Content-Type": "application/json"}
        request_model = TrelloListRequest(idBoard=board_id, name=list_name)
        res = self.post_create_list(headers=headers, json_body=request_model.model_dump(by_alias=True))
        return TrelloListResponse.model_validate(res.json())

    def get_list(self, list_id) -> TrelloListResponse:
        # 封存後的列表一樣讀得到（closed 會是 True），所以可以直接轉成 model
        headers = {"Content-Type": "application/json"}
        res = self.get_read_list(headers=headers, list_id=list_id)
        return TrelloListResponse.model_validate(res.json())

    def update_list(self, list_id, new_list_name) -> TrelloListResponse:
        headers = {"Content-Type": "application/json"}
        request_model = TrelloListUpdateRequest(name=new_list_name)
        res = self.put_update_list(headers=headers, json_body=request_model.model_dump(by_alias=True),
                                   list_id=list_id)
        return TrelloListResponse.model_validate(res.json())

    def archive_list(self, list_id) -> TrelloListResponse:
        headers = {"Content-Type": "application/json"}
        request_model = TrelloListArchiveRequest(value=True)
        res = self.put_archive_list(headers=headers, json_body=request_model.model_dump(by_alias=True),
                                    list_id=list_id)
        return TrelloListResponse.model_validate(res.json())

    def create_card(self, list_id, card_name):
        headers = {"Content-Type": "application/json"}
        request_model = TrelloCardRequest(idList=list_id, name=card_name)

        res = self.post_create_card(headers=headers, json_body=request_model.model_dump(by_alias=True))
        return TrelloCardResponse.model_validate(res.json())
    #   Operation — 層是「怎麼組 payload、!!回什麼!!」
    #   所以!!!我在這裡把 respond 的 json 資料轉換成 trello_card_respond.py 檔案內用 pydantic 統一定義好的 資料模組(model)

    def update_card(self, card_name, card_id) -> TrelloCardResponse:
        headers = {"Content-Type": "application/json"}
        request_model = TrelloCardUpdateRequest(name=card_name)
        res = self.put_update_card(headers=headers, json_body=request_model.model_dump(by_alias=True), card_id=card_id)
        return TrelloCardResponse.model_validate(res.json())

    def get_card(self, card_id) -> TrelloCardResponse:
        headers = {"Content-Type": "application/json"}
        res = self.get_read_card(headers=headers, card_id=card_id)
        return TrelloCardResponse.model_validate(res.json())

    def get_card_status_code(self, card_id) -> int:
        # 給「刪除後再查一次卡片」用：卡片不存在時的回應沒辦法轉成 model，所以只回傳 status code（跟 get_board_status_code 一樣）
        headers = {"Content-Type": "application/json"}
        return self.get_read_card(headers=headers, card_id=card_id).status_code

    def delete_card(self, card_id) -> int:
        # 刪除後的回應不是卡片資料，沒辦法轉成 model，所以只回傳 status code
        headers = {"Content-Type": "application/json"}
        return self.del_delete_card(headers=headers, card_id=card_id).status_code

    def get_card_on_a_list(self,list_id):
        headers = {"Content-Type": "application/json"}
        # 建立該型別的 Adapter
        adapter = TypeAdapter(list[TrelloCardResponse])
        respond =  self.get_read_card_in_a_list(header=headers, list_id=list_id)
        # 直接把整包 JSON 陣列轉成 model 陣列
        cards = adapter.validate_python(respond.json())
        return cards