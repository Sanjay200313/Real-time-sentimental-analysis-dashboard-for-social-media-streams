# from pydantic import BaseModel
# from datetime import datetime

# class MessageSchema(BaseModel):
#     id: str
#     text: str
#     author: str
#     timestamp: datetime
#     hashtags: str
#     sentiment: str

#     class Config:
#         orm_mode = True

# class StatsSchema(BaseModel):
#     positive: int
#     negative: int
#     neutral: int




# schemas.py
# from pydantic import BaseModel
# from datetime import datetime
# from typing import Optional
# import uuid

# class MessageBase(BaseModel):
#     text: str
#     author: str
#     hashtags: Optional[str] = None
#     sentiment: Optional[str] = None

# class MessageCreate(MessageBase):
#     pass

# class Message(MessageBase):
#     id: uuid.UUID
#     timestamp: datetime

#     class Config:
#         orm_mode = True



from pydantic import BaseModel

from datetime import datetime
from pydantic import BaseModel


class Message(BaseModel):
    id: str
    text: str
    author: str
    timestamp: str  # Expect ISO string
    hashtags: str
    sentiment: str

    class Config:
        orm_mode = True

class SentimentStats(BaseModel):
    positive: int
    negative: int
    neutral: int
