from pydantic import BaseModel, Field, StrictStr, StrictBool



class TrelloBoardResponse(BaseModel):
    board_id: StrictStr = Field(...,alias='id')
    name: StrictStr = Field(...,alias='name')
    closed: StrictBool = Field(False,alias='closed')
    url: StrictStr = Field(...,alias='url')



# class TrelloCreateCardRequest(BaseModel):
#     board_id: StrictStr = Field(...,alias='id')
#     name: StrictStr = Field(...,alias='name')
#     closed: StrictBool = Field(False,alias='closed')
#     url: StrictStr = Field(...,alias='url')

