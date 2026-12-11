from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class DevLoginRequest(BaseModel):
    userId: Optional[str] = Field(default=None, description="지정 시 해당 ID로 로그인/생성")
    email: str = Field(default="demo@korail-talk.kr")
    name: str = Field(default="김코레일")


class VerifyRequest(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    birth: Optional[str] = None


class TravelProfileIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    nickname: str = Field(..., min_length=1, max_length=30)
    gender: Literal["M", "F"]
    birth: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD")
    region: str = Field(..., min_length=1, max_length=50)
    intro: str = Field(default="", max_length=150)
    mbti: str = Field(..., min_length=4, max_length=4)
    wakeUp: Literal["morning", "night", "flex"]
    food: List[str] = Field(default_factory=list)
    etc: List[str] = Field(default_factory=list)
    avatarSeed: str = Field(default="K", max_length=10)


class TravelProfileOut(TravelProfileIn):
    id: str
    userId: str
    updatedAt: str
