# import pytest
# from pydantic import TypeAdapter
# from model.trello_card_respond import TrelloCardResponse
# from model.trello_list_respond import TrelloListResponse
#
# # 取得列表的id
# @pytest.fixture
# def test_get_list_on_a_board(api_client, auth_params):
#     board_id = '69e433c4d2172cfeca7e3329'
#     res = api_client.get(f'/1/boards/{board_id}/lists', params = auth_params)
#     print(res.json())
#     adapter = TypeAdapter(list[TrelloListResponse])
#     list_models = adapter.validate_python(res.json())
#     return list_models
#
# # <C>
# @pytest.fixture
# def prepare_post_card(api_client, auth_params, test_get_list_on_a_board):
#     # ----setup-----
#     payload = {'idList':test_get_list_on_a_board[0].list_id,'name':'我0917新增'}
#     res = api_client.post('/1/cards', params = auth_params, json=payload)
#     print(res.json())
#     card_model = TrelloCardResponse.model_validate(res.json())
#
#     yield card_model
#
#     assert card_model.board_id == '69e433c4d2172cfeca7e3329'
#     # ----teardown----
#     api_client.delete(f'/1/cards/{card_model.card_id}', params = auth_params)
#
# # <U>
# @pytest.fixture
# def test_put_card(api_client, auth_params, prepare_post_card):
#     payload = {'name':'修改修改','desc':'這是內容'}
#     res = api_client.put(f'/1/cards/{prepare_post_card.card_id}', params = auth_params, json=payload)
#     card_model = TrelloCardResponse.model_validate(res.json())
#     assert card_model.list_id == '6aaa547c5dfde7cb791e9e25'
#     return card_model
#
# # <R>
# @pytest.fixture
# def test_get_card(api_client, auth_params, test_put_card):
#     res = api_client.get(f'/1/cards/{test_put_card.card_id}', params = auth_params)
#     card_model = TrelloCardResponse.model_validate(res.json())
#     assert card_model.name == '修改修改'
#     assert card_model.desc == '這是內容'
#     return card_model
#
# # <D>
# def test_crud(api_client, auth_params, test_get_card):
#     print("跑 card 的 crud")