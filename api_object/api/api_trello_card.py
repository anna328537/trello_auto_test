from api_object.api.api_trello import TrelloAPI


class TrelloCardAPI(TrelloAPI):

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
