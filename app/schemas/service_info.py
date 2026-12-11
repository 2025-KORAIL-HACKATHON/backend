from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class PlatformInfo(BaseModel):
    platformNo: str
    direction: str
    lines: List[str]
    elevatorLocation: str


class LockerInfo(BaseModel):
    location: str
    sizes: List[str]
    feeText: str
    operatingHours: str


class FacilityInfo(BaseModel):
    name: str
    category: str
    floor: str
    hours: str


class StationGuideOut(BaseModel):
    station: str
    platforms: List[PlatformInfo]
    lockers: List[LockerInfo]
    facilities: List[FacilityInfo]
    notice: Optional[str] = None


class TrainLocationItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    trainId: str
    trainType: str
    trainNo: str
    from_station: str = Field(alias="from")
    to_station: str = Field(alias="to")
    departTime: str
    arriveTime: str
    currentStation: str
    nextStation: str
    isOnTime: bool
    delayMinutes: int
    statusText: str


class ParkingInfoOut(BaseModel):
    station: str
    lotName: str
    totalSpaces: int
    availableSpaces: int
    occupancyRate: float
    baseFeeText: str
    dailyMaxFee: int
    ticketDiscountRate: int
    ticketDiscountNote: str
    operatingHours: str


class AirportBusRouteOut(BaseModel):
    id: str
    station: str
    routeNo: str
    airportName: str
    boardingPoint: str
    intervalMin: str
    firstBusTime: str
    lastBusTime: str
    fare: int
    durationText: str
