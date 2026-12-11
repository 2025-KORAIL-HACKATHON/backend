from fastapi import APIRouter, Query

from app.core.responses import ok
from app.services import train_service

router = APIRouter(tags=["A. 홈 승차권 예매 & 열차 조회"])


@router.get("/stations", summary="전국 주요 기차역 목록 조회")
async def get_stations():
    stations = await train_service.list_stations()
    return ok([s.model_dump() for s in stations])


@router.get("/trains/schedules", summary="열차 시간표 및 운임·잔여석 조회")
async def get_train_schedules(
    from_station: str = Query(..., alias="from", description="출발역 (예: 대전)"),
    to_station: str = Query(..., alias="to", description="도착역 (예: 강릉)"),
    departDate: str = Query(..., description="출발일 (YYYY-MM-DD)"),
    departTime: str = Query("00:00", description="출발 시각 (HH:mm)"),
    adults: int = Query(1, ge=0, le=9, description="어른 인원"),
    children: int = Query(0, ge=0, le=9, description="어린이 인원"),
    seniors: int = Query(0, ge=0, le=9, description="경로 인원"),
):
    schedules = await train_service.search_train_schedules(
        from_station=from_station,
        to_station=to_station,
        depart_date=departDate,
        depart_time=departTime,
        adults=adults,
        children=children,
        seniors=seniors,
    )
    return ok([s.model_dump(by_alias=True) for s in schedules])
