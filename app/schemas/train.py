from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


TrainType = Literal["KTX", "KTX-이음", "ITX-새마을", "무궁화호"]


class StationOut(BaseModel):
    id: str
    code: str
    name: str
    region: str
    lineName: str
    isMajor: bool = True


class TrainScheduleOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    trainType: TrainType
    trainNo: str
    departTime: str
    arriveTime: str
    durationText: str
    from_station: str = Field(alias="from")
    to_station: str = Field(alias="to")
    price: int
    seatsLeft: int
    badge: Optional[str] = None
