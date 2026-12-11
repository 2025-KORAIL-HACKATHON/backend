from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


PeriodType = Literal["당일", "1박2일", "2박3일", "3박4일", "4박이상"]
IntensityType = Literal["여유", "중간", "강행군"]
PeopleType = Literal["혼자서", "단둘이", "3명 이상"]


class ItineraryRequest(BaseModel):
    travelType: Literal["FREE"] = "FREE"
    region1: str = Field(..., description="출발지 (예: 서울 강남구)")
    region2: str = Field(..., description="도착지 (예: 강원 강릉시)")
    period: PeriodType
    purposes: List[str] = Field(default_factory=list)
    intensity: IntensityType = "중간"
    people: PeopleType = "단둘이"
    startDate: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    endDate: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")


class TimelineItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    kind: Literal["TICKET", "NORMAL"]
    time: str
    title: str
    subtitle: Optional[str] = None
    place: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    # TICKET-specific fields
    trainNo: Optional[str] = None
    departTime: Optional[str] = None
    arriveTime: Optional[str] = None
    from_station: Optional[str] = Field(default=None, alias="from")
    to_station: Optional[str] = Field(default=None, alias="to")
    price: Optional[int] = None
    badgeText: Optional[str] = None


class DayItinerary(BaseModel):
    day: int
    date: str
    theme: str
    items: List[TimelineItem]


class ItineraryResponse(BaseModel):
    summary: str
    fromStation: str
    toStation: str
    days: List[DayItinerary]


class PackageRecommendRequest(BaseModel):
    region: Optional[str] = Field(default=None, description="도착지 (예: 강원 강릉시)")
    region2: Optional[str] = Field(default=None, description="도착지 별칭")
    period: Optional[str] = Field(default=None, description="여행 기간 (예: 1박2일)")
    purposes: List[str] = Field(default_factory=list, description="여행 목적 필터")
    sort: Literal["relevance", "price_asc"] = "relevance"
    page: int = Field(default=1, ge=1)
    size: int = Field(default=10, ge=1, le=50)


class PackageItemOut(BaseModel):
    id: str
    title: str
    region: str
    period: str
    purposes: List[str]
    price: int
    provider: str
    description: Optional[str] = None
    highlights: List[str] = Field(default_factory=list)
    thumbnailUrl: Optional[str] = None


class PackageRecommendResponse(BaseModel):
    items: List[PackageItemOut]
    total: int
    page: int
    size: int
    totalPages: int
