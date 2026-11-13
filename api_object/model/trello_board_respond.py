from pydantic import BaseModel, Field, StrictStr, StrictBool



class TrelloBoardResponse(BaseModel):
    board_id: StrictStr = Field(...,alias='id')
    name: StrictStr = Field(...,alias='name')
    closed: StrictBool = Field(False,alias='closed')
    url: StrictStr = Field(...,alias='url')


class TrelloBoardRequest(BaseModel):
    # 建立看板時只需要送 name（必填）；id、url 是建立後 Trello 才回傳的，所以不放在 Request
    name: StrictStr = Field(...,alias='name')
    # defaultLists=True 時 Trello 會自動建立「待辦/進行中/完成」三個列表
    default_lists: StrictBool = Field(True,alias='defaultLists')


class TrelloBoardUpdateRequest(BaseModel):
    # 修改看板名稱時只送 name；不能共用 TrelloBoardRequest，因為它會多送 defaultLists（只有建立時才有意義）
    name: StrictStr = Field(...,alias='name')