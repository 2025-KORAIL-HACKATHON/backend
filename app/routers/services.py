from typing import Optional
from fastapi import APIRouter, Query

from app.core.responses import ok
from app.services import service_info_service

router = APIRouter(prefix="/services", tags=["B. 홈 부가 서비스 안내"])


@router.get("/station-guide", summary="역사 길안내 (승강장, 물품보관함, 편의시설)")
async def station_guide(
    station: str = Query(..., description="기차역명 (예: 서울, 대전, 강릉)"),
):
    guide = await service_info_service.get_station_guide(station)
    return ok(guide.model_dump())


@router.get("/train-location", summary="실시간 열차 운행 위치 및 정시/지연 여부")
async def train_location(
    from_station: Optional[str] = Query(default=None, alias="from", description="출발역"),
    to_station: Optional[str] = Query(default=None, alias="to", description="도착역"),
):
    locations = await service_info_service.get_train_locations(from_station, to_station)
    return ok([loc.model_dump(by_alias=True) for loc in locations])


@router.get("/parking", summary="역사 주차장 잔여면 수 및 승차권 할인 요금 안내")
async def station_parking(
    station: str = Query(..., description="기차역명 (예: 서울, 대전, 부산)"),
):
    parking = await service_info_service.get_station_parking(station)
    return ok(parking.model_dump())


@router.get("/airport-bus", summary="공항버스 연계 노선·배차간격·요금 안내")
async def airport_bus(
    station: str = Query(..., description="기차역명 (예: 서울, 대전, 동대구)"),
):
    routes = await service_info_service.get_airport_buses(station)
    return ok([r.model_dump() for r in routes])
