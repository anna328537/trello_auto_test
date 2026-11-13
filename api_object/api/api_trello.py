from core.rest_client import RestClient


class TrelloAPI(RestClient):
    def __init__(self, api_root_url, auth_params):
        super().__init__(api_root_url)
        self.auth_params = auth_params

    def get_read_board(self, headers, board_id):
        return self.get(url=f'/1/boards/{board_id}', headers=headers, params=self.auth_params)

    def post_create_board(self, headers, json_body):
        return self.post(url='/1/boards', headers=headers, json=json_body, params=self.auth_params)

    def put_update_board(self, headers, json_body, board_id):
        return self.put(url=f'/1/boards/{board_id}', headers=headers, json=json_body, params=self.auth_params)

    def del_delete_board(self, headers, board_id):
        return self.delete(url=f'/1/boards/{board_id}', headers=headers, params=self.auth_params)

    def get_read_my_boards(self, headers):
        # 取得目前帳號（token 的擁有者）所有的看板
        return self.get(url='/1/members/me/boards', headers=headers, params=self.auth_params)

    def get_read_lists_on_a_board(self, headers, board_id):
        return self.get(url=f'/1/boards/{board_id}/lists', headers=headers, params=self.auth_params)


    def get_read_list(self, headers, list_id):
        # GET 不送 body：原本多傳的 json=json_body 會跟 RestClient.get 內部的 json 參數衝突（got multiple values for 'json'）
        return self.get(url=f'/1/lists/{list_id}',headers=headers, params=self.auth_params)

    def post_create_list(self, headers, json_body):
        return self.post(url='/1/lists', headers=headers, json=json_body, params = self.auth_params)

    def put_update_list(self, headers, json_body, list_id):
        return self.put(url=f'/1/lists/{list_id}', headers=headers, json=json_body, params=self.auth_params)

    def put_archive_list(self, headers, json_body, list_id):
        # Trello 的列表不能真的刪除，只能封存（archive）：json_body 帶 {"value": true}
        return self.put(url=f'/1/lists/{list_id}/closed', headers=headers, json=json_body, params=self.auth_params)


    def post_create_card(self, headers, json_body):
        return self.post(url="/1/cards", headers=headers, json=json_body, params=self.auth_params)

    def put_update_card(self, headers, json_body, card_id):
        return self.put(url=f"/1/cards/{card_id}", headers=headers, json=json_body, params=self.auth_params)

    def get_read_card(self, headers, card_id):
        return self.get(url=f'/1/cards/{card_id}',headers=headers, params=self.auth_params)

    def del_delete_card(self, headers, card_id):
        return self.delete(url=f'/1/cards/{card_id}', headers = headers, params = self.auth_params)


    def get_read_card_in_a_list(self, header, list_id):
        return self.get(url=f'/1/lists/{list_id}/cards',headers=header, params=self.auth_params)
