from api_object.api.api_trello import TrelloAPI


class TrelloBoardAPI(TrelloAPI):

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
