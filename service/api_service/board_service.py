from api_object.operation.operation_trello import TrelloOperation


# 看板相關的 API 操作（原本在 trello_service.py 的 TrelloService）
class BoardService:
    def __init__(self, api_root_url, auth_params):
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
