from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class ChatRoomOut(BaseModel):
    id: str
    postId: Optional[str] = None
    name: str
    lastText: str
    lastAgo: str
    updatedAt: str


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    roomId: str
    from_role: Literal["me", "other", "system"] = Field(alias="from")
    text: str
    ts: str


class SendMessageRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)


class CompanionRequestBody(BaseModel):
    message: Optional[str] = None
