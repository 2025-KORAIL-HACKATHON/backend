from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


TicketKind = Literal["TRAIN", "PACKAGE"]


class QuickBuyRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    from_station: str = Field(..., alias="from", description="출발역")
    to_station: str = Field(..., alias="to", description="도착역")
    departDate: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    departTime: str = Field(default="08:00", pattern=r"^\d{2}:\d{2}$")
    adults: int = Field(default=1, ge=0, le=9)
    children: int = Field(default=0, ge=0, le=9)
    seniors: int = Field(default=0, ge=0, le=9)
    isRoundTrip: bool = False
    returnDate: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    returnTime: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")


class TicketCreateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    kind: TicketKind
    title: Optional[str] = None
    trainNo: Optional[str] = None
    departTime: Optional[str] = None
    arriveTime: Optional[str] = None
    from_station: Optional[str] = Field(default=None, alias="from")
    to_station: Optional[str] = Field(default=None, alias="to")
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    price: int = Field(..., ge=0)
    passengers: int = Field(default=1, ge=1, le=9)
    packageId: Optional[str] = None

    # Optional round-trip fields for TRAIN kind
    isRoundTrip: bool = False
    returnTrainNo: Optional[str] = None
    returnDepartTime: Optional[str] = None
    returnArriveTime: Optional[str] = None
    returnDate: Optional[str] = None
    returnPrice: Optional[int] = None


class TicketOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    trainNo: Optional[str] = None
    departTime: Optional[str] = None
    arriveTime: Optional[str] = None
    from_station: Optional[str] = Field(default=None, alias="from")
    to_station: Optional[str] = Field(default=None, alias="to")
    date: str
    price: int
    kind: TicketKind
    title: Optional[str] = None
    createdAt: str


class BenefitOut(BaseModel):
    id: str
    title: str
    subtitle: str
    category: str
    discountText: str
    requiresPurchaseHistory: bool
    validUntil: str
    description: str
    claimed: bool
    claimedAt: Optional[str] = None
    eligible: bool
