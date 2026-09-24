from pydantic import BaseModel, Field, StrictStr,StrictBool

# "id": "6aa92904ccda231352ecc899",
#         "name": "我的新增列表1",
#         "closed": false,
#         "color": null,
#         "idBoard": "69e433c4d2172cfeca7e3329",

class TrelloListResponse(BaseModel):
    list_id: StrictStr = Field(...,alias='id')
    name: StrictStr = Field(...,alias='name')
    board_id:StrictStr = Field(...,alias='idBoard')
    closed:StrictBool = Field(False,alias='closed')
    # id、name、id_board、closed

class TrelloListRequest(BaseModel):
    list_id: StrictStr = Field(...,alias='id')
    name: StrictStr = Field(...,alias='name')
    board_id:StrictStr = Field(...,alias='idBoard')
    closed:StrictBool = Field(False,alias='closed')