from typing import List, Optional

from app.core.database import db
from app.core.exceptions import AppException
from app.schemas.train import StationOut, TrainScheduleOut


def calculate_fare(base_price: int, adults: int, children: int, seniors: int) -> int:
    """Calculate total fare: adult 100%, child 50%, senior 70%."""
    total_passengers = adults + children + seniors
    if total_passengers <= 0:
        return base_price
    adult_fare = base_price * adults
    child_fare = int(base_price * 0.5) * children
    senior_fare = int(base_price * 0.7) * seniors
    return adult_fare + child_fare + senior_fare


def normalize_station_name(name: str) -> str:
    """Strip trailing '역' if caller passes e.g. '서울역' -> '서울'."""
    cleaned = name.strip()
    if cleaned.endswith("역") and len(cleaned) > 1:
        cleaned = cleaned[:-1]
    return cleaned


async def list_stations() -> List[StationOut]:
    stations = await db.station.find_many(order={"displayOrder": "asc"})
    return [
        StationOut(
            id=s.id,
            code=s.code,
            name=s.name,
            region=s.region,
            lineName=s.lineName,
            isMajor=s.isMajor,
        )
        for s in stations
    ]


async def search_train_schedules(
    from_station: str,
    to_station: str,
    depart_date: str,
    depart_time: str = "00:00",
    adults: int = 1,
    children: int = 0,
    seniors: int = 0,
) -> List[TrainScheduleOut]:
    origin = normalize_station_name(from_station)
    dest = normalize_station_name(to_station)

    if origin == dest:
        raise AppException(400, "SAME_STATION", "출발역과 도착역은 서로 달라야 합니다.")

    total_passengers = adults + children + seniors
    if total_passengers <= 0:
        raise AppException(400, "INVALID_PASSENGERS", "탑승 인원은 최소 1명 이상이어야 합니다.")

    schedules = await db.trainschedule.find_many(
        where={
            "fromStation": origin,
            "toStation": dest,
            "departTime": {"gte": depart_time},
            "seatsLeft": {"gte": total_passengers},
        },
        order={"departTime": "asc"},
    )

    if not schedules:
        # Fallback: check if route exists earlier in the day or return synthetic KTX schedules
        all_route = await db.trainschedule.find_many(
            where={"fromStation": origin, "toStation": dest},
            order={"departTime": "asc"},
        )
        if all_route:
            schedules = [s for s in all_route if s.seatsLeft >= total_passengers]
        else:
            return _build_fallback_schedules(origin, dest, depart_time, adults, children, seniors)

    result: List[TrainScheduleOut] = []
    for s in schedules:
        result.append(
            TrainScheduleOut(
                id=s.id,
                trainType=s.trainType,  # type: ignore[arg-type]
                trainNo=s.trainNo,
                departTime=s.departTime,
                arriveTime=s.arriveTime,
                durationText=s.durationText,
                **{"from": s.fromStation, "to": s.toStation},
                price=calculate_fare(s.price, adults, children, seniors),
                seatsLeft=s.seatsLeft,
                badge=s.badge,
            )
        )
    return result


async def find_earliest_schedule(
    from_station: str,
    to_station: str,
    depart_date: str,
    depart_time: str = "00:00",
    adults: int = 1,
    children: int = 0,
    seniors: int = 0,
) -> TrainScheduleOut:
    schedules = await search_train_schedules(
        from_station=from_station,
        to_station=to_station,
        depart_date=depart_date,
        depart_time=depart_time,
        adults=adults,
        children=children,
        seniors=seniors,
    )
    if not schedules:
        raise AppException(404, "NO_TRAIN_AVAILABLE", "조건에 맞는 잔여석 열차가 없습니다.")
    return schedules[0]


def _add_minutes(hhmm: str, minutes: int) -> str:
    try:
        h, m = map(int, hhmm.split(":"))
    except ValueError:
        h, m = 9, 0
    total = (h * 60 + m + minutes) % (24 * 60)
    return f"{total // 60:02d}:{total % 60:02d}"


def _build_fallback_schedules(
    origin: str,
    dest: str,
    depart_time: str,
    adults: int,
    children: int,
    seniors: int,
) -> List[TrainScheduleOut]:
    """Generate realistic fallback schedules for any unseeded station pair."""
    base_slots = [
        ("KTX", "KTX 105", 20, 118, "1시간 58분", 34800, 18, "M 5% 적립"),
        ("KTX-이음", "KTX-이음 809", 55, 123, "2시간 3분", 27600, 14, "M 5% 적립"),
        ("ITX-새마을", "ITX-새마을 1011", 110, 175, "2시간 55분", 19800, 26, "특가 10%"),
        ("무궁화호", "무궁화호 1207", 150, 205, "3시간 25분", 14200, 32, None),
    ]
    results: List[TrainScheduleOut] = []
    for idx, (t_type, t_no, offset, dur, dur_text, base_price, seats, badge) in enumerate(base_slots, start=1):
        dep = _add_minutes(depart_time if depart_time >= "06:00" else "08:30", offset)
        arr = _add_minutes(dep, dur)
        results.append(
            TrainScheduleOut(
                id=f"dyn_{origin}_{dest}_{idx}",
                trainType=t_type,  # type: ignore[arg-type]
                trainNo=t_no,
                departTime=dep,
                arriveTime=arr,
                durationText=dur_text,
                **{"from": origin, "to": dest},
                price=calculate_fare(base_price, adults, children, seniors),
                seatsLeft=seats,
                badge=badge,
            )
        )
    return results
