import allure
from api_object.operation.operation_trello import TrelloOperation



class BoardService:
    def __init__(self, api_root_url, auth_params):
        self.operation = TrelloOperation(api_root_url, auth_params)

    @allure.step('API 建立看板 {board_name}，檢查名稱一致、沒有被關閉')
    def create_board_and_verify(self, board_name, default_lists=True):
        board_model = self.operation.create_board(board_name=board_name, default_lists=default_lists)
        assert board_model.name == board_name
        assert board_model.closed is False
        # 回傳整個 model：UI 測試需要 url 才能 goto 到看板，teardown 刪除時需要 board_id
        return board_model

    @allure.step('API 讀取看板（board_id={board_id}），檢查名稱是 {board_name}、沒有被關閉')
    def get_board_and_verify(self, board_id, board_name):
        # 讀取看板，確認 id、名稱跟預期一樣，而且沒有被關閉
        board_model = self.operation.get_board(board_id=board_id)
        assert board_model.board_id == board_id
        assert board_model.name == board_name
        assert board_model.closed is False
        return board_model

    @allure.step('API 把看板（board_id={board_id}）改名為 {new_board_name}，再讀一次確認已存到伺服器')
    def update_board_name_and_verify(self, board_id, new_board_name):
        # 1. 修改後 Trello 回傳的看板名稱要是新名稱
        board_model = self.operation.update_board(board_id=board_id, new_board_name=new_board_name)
        assert board_model.name == new_board_name
        # 2. 再讀一次，確認新名稱真的存到伺服器
        self.get_board_and_verify(board_id=board_id, board_name=new_board_name)
        return board_model

    @allure.step('API 刪除看板（board_id={board_id}），再查一次確認回 404')
    def delete_board_and_verify(self, board_id):
        assert self.operation.delete_board(board_id=board_id).status_code == 200
        # 刪除後再查一次，應該要找不到（404）
        assert self.operation.get_board_status_code(board_id=board_id) == 404

    @allure.step('API 依名稱刪除看板 {board_name}（找不到就略過）')
    def delete_board_by_name_and_verify(self, board_name):
        # 用看板名稱找出看板再刪除：給「用 UI 建立的看板」做 teardown 用（UI 建立時拿不到 board_id）
        # 找不到就不刪：代表測試在 UI 建立看板之前就失敗了，沒有看板需要清除
        for board in self.operation.get_my_boards():
            if board.name == board_name:
                self.delete_board_and_verify(board_id=board.board_id)
