from pydantic import BaseModel, Field, StrictStr, StrictBool, ConfigDict
from typing import Optional

#  "id": "6aa94cebe49bc00b9edc3f32"
# "closed": false,
#     "dateLastActivity": "2026-09-15T13:49:31.209Z",
#     "desc": ""

# "email": null,
# "idBoard": "69e433c4d2172cfeca7e3329",
# "idList": "6aa92904ccda231352ecc899",

# "name": "等等刪除的卡片",
# "url": "str",

class TrelloCardResponse(BaseModel):
    # (BaseModel):我繼承我爸的這個(BaseModel)，表示我可以使用所有的變數跟function
    card_id: StrictStr = Field("",alias='id')
    closed: StrictBool = Field(False,alias='closed')
    date_Last_Activity: StrictStr = Field("",alias='dateLastActivity')
    desc: StrictStr = Field("",alias='desc')
    board_id: StrictStr = Field("",alias='idBoard')
    list_id: StrictStr = Field("",alias='idList')
    name: StrictStr = Field("",alias='name')
    url: StrictStr = Field("",alias='url')


class TrelloCardRequest(BaseModel):
    # (BaseModel):我繼承我爸的這個(BaseModel)，表示我可以使用所有的變數跟function
    # model_config = ConfigDict(populate_by_name=True)
    card_id: Optional[StrictStr] = None
    # closed: Optional[StrictBool] = Field(False,alias='closed')
    # date_Last_Activity: Optional[StrictStr] = Field("",alias='dateLastActivity')
    # desc: Optional[StrictStr] = Field("",alias='desc')
    # board_id: Optional[StrictStr] = Field("",alias='idBoard')
    list_id: StrictStr = Field("",alias='idList')
    name: StrictStr = Field("",alias='name')
    # url: Optional[StrictStr] = Field("",alias='url')


class TrelloCardUpdateRequest(BaseModel):
    # 修改卡片名稱時只送 name
    name: StrictStr = Field(...,alias='name')
