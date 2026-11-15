from core.rest_client import RestClient


# Trello Path 層的共用父類別：只放共用的初始化（API 網址、認證參數 key / token）
# 各資源的 API 分檔放：api_trello_board.py、api_trello_list.py、api_trello_card.py
class TrelloAPI(RestClient):
    def __init__(self, api_root_url, auth_params):
        super().__init__(api_root_url)
        self.auth_params = auth_params
