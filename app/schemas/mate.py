from typing import List, Optional
from pydantic import BaseModel, Field


class TripPostOut(BaseModel):
    id: str
    authorId: str
    title: str
    desc: str
    nickname: str
    ageGroup: str
    gender: str
    start: str
    end: str
    daysText: str
    region: str
    period: str
    people: str
    intensity: str
    budget: str
    purpose: str
    mateTypes: List[str]
    companionSummary: str
    authorTags: List[str]
    purposeImages: List[str]
    createdAt: str


class TripPostDetailOut(TripPostOut):
    matchScore: Optional[int] = None
    matchedItems: List[str] = Field(default_factory=list)


class MatePostCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    desc: str = Field(..., min_length=5, max_length=2000)
    nickname: Optional[str] = None
    ageGroup: str = Field(default="20대 후반")
    gender: str = Field(default="ANY")
    start: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    end: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    daysText: str = Field(default="1박 2일")
    region: str
    period: str
    people: str
    intensity: str = Field(default="중간")
    budget: str = Field(default="20만원대")
    purpose: str = Field(default="관광보다 먹방")
    mateTypes: List[str] = Field(default_factory=list)
    companionSummary: str = Field(default="")
    authorTags: List[str] = Field(default_factory=list)
    purposeImages: List[str] = Field(default_factory=list)


class AiDraftStep1(BaseModel):
    region: str
    period: str
    start: Optional[str] = None
    end: Optional[str] = None
    people: str = "2명"
    intensity: str = "중간"
    budget: str = "20만원대"
    purpose: str = "관광보다 먹방"


class AiDraftStep2(BaseModel):
    preferredGender: str = "무관"
    preferredAgeGroup: str = "20~30대"
    mateTypes: List[str] = Field(default_factory=list)
    smoking: Optional[str] = "비흡연 선호"
    drinking: Optional[str] = "가볍게 한잔"
    extraNote: Optional[str] = None


class AiDraftRequest(BaseModel):
    step1: AiDraftStep1
    step2: AiDraftStep2


class AiDraftResponse(BaseModel):
    title: str
    desc: str
    companionSummary: str
    suggestedTags: List[str]
