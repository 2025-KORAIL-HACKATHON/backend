from typing import List, Optional

from app.core.database import db
from app.core.exceptions import AppException
from app.schemas.service_info import (
    AirportBusRouteOut,
    FacilityInfo,
    LockerInfo,
    ParkingInfoOut,
    PlatformInfo,
    StationGuideOut,
    TrainLocationItem,
)
from app.services.train_service import normalize_station_name


async def get_station_guide(station_name: str) -> StationGuideOut:
    name = normalize_station_name(station_name)
    station = await db.station.find_unique(
        where={"name": name},
        include={"guide": True},
    )
    if not station:
        raise AppException(404, "STATION_NOT_FOUND", f"'{station_name}' 역 정보를 찾을 수 없습니다.")

    if station.guide:
        guide = station.guide
        return StationGuideOut(
            station=station.name,
            platforms=[PlatformInfo(**p) for p in (guide.platforms or [])],
            lockers=[LockerInfo(**l) for l in (guide.lockers or [])],
            facilities=[FacilityInfo(**f) for f in (guide.facilities or [])],
            notice=guide.notice,
        )

    # Default station guide fallback if not specifically seeded
    return StationGuideOut(
        station=station.name,
        platforms=[
            PlatformInfo(
                platformNo="1~2번 승강장",
                direction="상행 (서울/용산 방면)",
                lines=[station.lineName],
                elevatorLocation="중앙 맞이방 2층 에스컬레이터 우측",
            ),
            PlatformInfo(
                platformNo="3~4번 승강장",
                direction="하행 (지방 주요역 방면)",
                lines=[station.lineName],
                elevatorLocation="중앙 맞이방 2층 매표소 좌측",
            ),
        ],
        lockers=[
            LockerInfo(
                location="1층 대합실 동쪽 출구 인근",
                sizes=["소형", "중형", "대형"],
                feeText="소형 2,000원 / 중형 3,000원 / 대형 4,000원 (2시간 기준)",
                operatingHours="05:00 ~ 24:00",
            )
        ],
        facilities=[
            FacilityInfo(name="스토리웨이 편의점", category="편의점", floor="1층 맞이방", hours="05:30 ~ 23:30"),
            FacilityInfo(name="코레일 라운지 & 수유실", category="휴게시설", floor="2층 대합실", hours="06:00 ~ 22:00"),
            FacilityInfo(name="여행센터 (관광안내)", category="안내소", floor="1층 중앙", hours="09:00 ~ 18:00"),
        ],
        notice="열차 출발 15분 전부터 승강장 입장이 가능합니다.",
    )


async def get_train_locations(from_station: Optional[str], to_station: Optional[str]) -> List[TrainLocationItem]:
    where: dict = {}
    if from_station:
        where["fromStation"] = normalize_station_name(from_station)
    if to_station:
        where["toStation"] = normalize_station_name(to_station)

    schedules = await db.trainschedule.find_many(
        where=where,
        order={"departTime": "asc"},
        take=10,
    )

    items: List[TrainLocationItem] = []
    for s in schedules:
        delay = s.delayMinutes
        items.append(
            TrainLocationItem(
                trainId=s.id,
                trainType=s.trainType,
                trainNo=s.trainNo,
                **{"from": s.fromStation, "to": s.toStation},
                departTime=s.departTime,
                arriveTime=s.arriveTime,
                currentStation=s.currentStation or s.fromStation,
                nextStation=s.nextStation or s.toStation,
                isOnTime=delay == 0,
                delayMinutes=delay,
                statusText=s.statusText if delay == 0 else f"약 {delay}분 지연 운행",
            )
        )
    return items


async def get_station_parking(station_name: str) -> ParkingInfoOut:
    name = normalize_station_name(station_name)
    station = await db.station.find_unique(
        where={"name": name},
        include={"parking": True},
    )
    if not station:
        raise AppException(404, "STATION_NOT_FOUND", f"'{station_name}' 역 정보를 찾을 수 없습니다.")

    if station.parking:
        p = station.parking
        occ = round(((p.totalSpaces - p.availableSpaces) / max(p.totalSpaces, 1)) * 100, 1)
        return ParkingInfoOut(
            station=station.name,
            lotName=p.lotName,
            totalSpaces=p.totalSpaces,
            availableSpaces=p.availableSpaces,
            occupancyRate=occ,
            baseFeeText=p.baseFeeText,
            dailyMaxFee=p.dailyMaxFee,
            ticketDiscountRate=p.ticketDiscountRate,
            ticketDiscountNote=p.ticketDiscountNote,
            operatingHours=p.operatingHours,
        )

    return ParkingInfoOut(
        station=station.name,
        lotName=f"{station.name}역 코레일네트웍스 주차장",
        totalSpaces=240,
        availableSpaces=78,
        occupancyRate=67.5,
        baseFeeText="최초 30분 1,500원 / 추가 10분당 500원",
        dailyMaxFee=15000,
        ticketDiscountRate=30,
        ticketDiscountNote="코레일톡 당일 승차권 제시 시 주차요금 30% 할인 (정산기 QR 스캔)",
        operatingHours="00:00 ~ 24:00",
    )


async def get_airport_buses(station_name: str) -> List[AirportBusRouteOut]:
    name = normalize_station_name(station_name)
    station = await db.station.find_unique(
        where={"name": name},
        include={"airportBuses": True},
    )
    if not station:
        raise AppException(404, "STATION_NOT_FOUND", f"'{station_name}' 역 정보를 찾을 수 없습니다.")

    if station.airportBuses:
        return [
            AirportBusRouteOut(
                id=b.id,
                station=station.name,
                routeNo=b.routeNo,
                airportName=b.airportName,
                boardingPoint=b.boardingPoint,
                intervalMin=b.intervalMin,
                firstBusTime=b.firstBusTime,
                lastBusTime=b.lastBusTime,
                fare=b.fare,
                durationText=b.durationText,
            )
            for b in station.airportBuses
        ]

    return [
        AirportBusRouteOut(
            id=f"bus_default_{station.code}",
            station=station.name,
            routeNo="리무진 100",
            airportName="인천국제공항 T1/T2",
            boardingPoint=f"{station.name}역 광장 시외·공항버스 승강장",
            intervalMin="40~60분",
            firstBusTime="05:00",
            lastBusTime="19:30",
            fare=23000,
            durationText="약 2시간 10분",
        )
    ]
