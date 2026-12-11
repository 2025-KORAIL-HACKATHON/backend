from datetime import date, timedelta
import math
from typing import Dict, List, Tuple

from app.core.database import db
from app.schemas.recommend import (
    DayItinerary,
    ItineraryRequest,
    ItineraryResponse,
    PackageItemOut,
    PackageRecommendRequest,
    PackageRecommendResponse,
    TimelineItem,
)
from app.services import train_service

REGION_TO_STATION: List[Tuple[str, str]] = [
    ("강릉", "강릉"),
    ("속초", "강릉"),
    ("평창", "평창"),
    ("부산", "부산"),
    ("해운대", "부산"),
    ("여수", "여수EXPO"),
    ("순천", "여수EXPO"),
    ("전주", "전주"),
    ("경주", "신경주"),
    ("대구", "동대구"),
    ("대전", "대전"),
    ("광주", "광주송정"),
    ("목포", "목포"),
    ("울산", "울산"),
    ("수원", "수원"),
    ("용산", "용산"),
    ("청량리", "청량리"),
    ("서울", "서울"),
]

PERIOD_TO_DAYS: Dict[str, int] = {
    "당일": 1,
    "1박2일": 2,
    "2박3일": 3,
    "3박4일": 4,
    "4박이상": 5,
}

# Curated local spots by destination keyword and purpose
DESTINATION_SPOTS: Dict[str, List[dict]] = {
    "강릉": [
        {"title": "강릉 중앙시장 먹방 투어", "place": "강릉 중앙시장", "category": "먹방", "desc": "배니닭강정, 어묵고로케, 아이스크림 호떡 등 로컬 간식 탐방"},
        {"title": "안목해변 커피거리 오션뷰 카페", "place": "안목해변", "category": "카페·힐링", "desc": "동해바다를 바라보며 스페셜티 핸드드립 커피 즐기기"},
        {"title": "초당순두부마을 점심 & 젤라또", "place": "초당동", "category": "먹방", "desc": "고소한 짬뽕순두부와 순두부 젤라또 디저트 코스"},
        {"title": "경포호 자전거 라이딩 & 경포대", "place": "경포호수", "category": "자연·액티비티", "desc": "호수 둘레길을 따라 여유롭게 산책 및 포토스팟 인증"},
        {"title": "아르떼뮤지엄 강릉 미디어아트", "place": "난설헌로", "category": "문화·전시", "desc": "몰입형 미디어아트 전시 관람 및 감성 사진 촬영"},
        {"title": "정동진 해안단구 바다부채길", "place": "정동진", "category": "자연·힐링", "desc": "기암괴석과 푸른 동해가 어우러진 해안 트레킹"},
    ],
    "부산": [
        {"title": "자갈치시장 & 국제시장 로컬 맛집", "place": "남포동", "category": "먹방", "desc": "씨앗호떡, 비빔당면, 신선한 회 한 상으로 부산 미식 시작"},
        {"title": "해운대 블루라인파크 해변열차", "place": "해운대 미포~청사포", "category": "관광·포토", "desc": "해안 절경을 감상하며 달리는 인기 해변열차 탑승"},
        {"title": "광안리 해수욕장 오션뷰 브런치 & 야경", "place": "광안리", "category": "카페·힐링", "desc": "광안대교를 정면으로 바라보는 감성 카페와 야경 산책"},
        {"title": "감천문화마을 골목 스탬프 투어", "place": "사하구 감천동", "category": "문화·포토", "desc": "파스텔톤 계단식 마을과 어린왕자 포토존 방문"},
        {"title": "전포 카페거리 & 서면 돼지국밥", "place": "전포동", "category": "먹방", "desc": "트렌디한 디저트 카페와 진한 국물의 원조 돼지국밥"},
        {"title": "태종대 다누비열차 해안 절벽 투어", "place": "영도구", "category": "자연·힐링", "desc": "영도 등대와 시원한 남해 절벽 전망 감상"},
    ],
    "여수": [
        {"title": "여수 돌산갓김치 & 게장 백반 점심", "place": "봉산동 게장거리", "category": "먹방", "desc": "여수 대표 밥도둑 간장게장·양념게장 정식"},
        {"title": "여수 해상케이블카 & 돌산공원", "place": "돌산읍", "category": "관광·포토", "desc": "크리스탈 캐빈으로 바다 위를 가로지르는 탁 트인 전망"},
        {"title": "오동도 동백숲 산책로", "place": "오동도", "category": "자연·힐링", "desc": "동백열차와 해안 산책로를 따라 힐링 워킹"},
        {"title": "이순신광장 & 낭만포차거리 야경", "place": "종화동", "category": "먹방", "desc": "여수 밤바다를 보며 즐기는 돌문어 삼합과 로컬 디저트"},
        {"title": "아르떼뮤지엄 여수 & 엑스포 해양공원", "place": "여수엑스포역 인근", "category": "문화·전시", "desc": "역에서 도보 이동 가능한 미디어아트 & 아쿠아플라넷"},
    ],
    "전주": [
        {"title": "전주 한옥마을 한복 체험 & 경기전", "place": "전주 한옥마을", "category": "문화·포토", "desc": "고즈넉한 한옥 골목과 조선 태조 어진이 모셔진 경기전 산책"},
        {"title": "전주 비빔밥 & 남부시장 콩나물국밥", "place": "남부시장", "category": "먹방", "desc": "전주 본고장의 깊은 맛과 야시장 길거리 음식 탐방"},
        {"title": "객리단길 감성 카페 & 소품샵", "place": "객사길", "category": "카페·힐링", "desc": "트렌디한 로컬 카페와 아기자기한 공방 투어"},
        {"title": "자만벽화마을 & 오목대 전망대", "place": "풍남동", "category": "관광·포토", "desc": "한옥마을 지붕 전경이 한눈에 내려다보이는 노을 명소"},
    ],
    "경주": [
        {"title": "황리단길 맛집 & 감성 한옥 카페", "place": "황남동", "category": "먹방", "desc": "십원빵, 경주 쫀드기, 한옥 브런치 카페 투어"},
        {"title": "대릉원 천마총 & 첨성대 산책", "place": "황남동", "category": "문화·포토", "desc": "신라 고분군 사이 포토존과 계절 꽃밭 감상"},
        {"title": "동궁과 월지(안압지) 야경 투어", "place": "인왕동", "category": "관광·포토", "desc": "연못에 비치는 신라 궁궐의 환상적인 야경"},
        {"title": "불국사 & 석굴암 유네스코 역사 기행", "place": "진현동", "category": "문화·힐링", "desc": "다보탑·석가탑과 토함산의 고즈넉한 분위기 만끽"},
    ],
}


def _resolve_station(region_text: str) -> str:
    for keyword, station in REGION_TO_STATION:
        if keyword in region_text:
            return station
    return "서울"


def _resolve_spot_pool(region2: str, purposes: List[str]) -> List[dict]:
    pool: List[dict] = []
    for key, spots in DESTINATION_SPOTS.items():
        if key in region2:
            pool = list(spots)
            break
    if not pool:
        city = region2.split()[-1] if region2.strip() else "여행지"
        pool = [
            {"title": f"{city} 대표 로컬 시장 먹방", "place": f"{city} 중앙시장", "category": "먹방", "desc": "현지 인기 간식과 향토 음식 즐기기"},
            {"title": f"{city} 랜드마크 & 포토스팟", "place": f"{city} 명소 거리", "category": "관광·포토", "desc": "SNS 인기 스팟에서 인생샷 남기기"},
            {"title": f"{city} 감성 오션/뷰 카페", "place": f"{city} 카페거리", "category": "카페·힐링", "desc": "여유로운 커피 타임과 디저트 휴식"},
            {"title": f"{city} 자연 산책로 힐링 코스", "place": f"{city} 수변공원", "category": "자연·힐링", "desc": "도심을 벗어나 자연 속 여유로운 산책"},
            {"title": f"{city} 로컬 야시장 & 저녁 식사", "place": f"{city} 문화의 거리", "category": "먹방", "desc": "여행의 피로를 푸는 현지 특선 저녁"},
        ]

    # Prioritize spots matching user's purposes
    purpose_joined = " ".join(purposes)
    def score(spot: dict) -> int:
        s = 0
        if "먹방" in purpose_joined and "먹방" in spot["category"]:
            s += 3
        if ("힐링" in purpose_joined or "자연" in purpose_joined) and ("힐링" in spot["category"] or "자연" in spot["category"]):
            s += 3
        if ("사진" in purpose_joined or "포토" in purpose_joined) and "포토" in spot["category"]:
            s += 3
        if ("문화" in purpose_joined or "역사" in purpose_joined) and "문화" in spot["category"]:
            s += 3
        return s

    pool.sort(key=score, reverse=True)
    return pool


def _estimate_people_count(people: str) -> int:
    if people == "혼자서":
        return 1
    if people == "단둘이":
        return 2
    return 3


async def generate_itinerary(req: ItineraryRequest) -> ItineraryResponse:
    from_station = _resolve_station(req.region1)
    to_station = _resolve_station(req.region2)
    if from_station == to_station:
        to_station = "강릉" if from_station != "강릉" else "부산"

    adults = _estimate_people_count(req.people)

    # Fetch outbound & inbound trains
    outbound = await train_service.find_earliest_schedule(
        from_station=from_station,
        to_station=to_station,
        depart_date=req.startDate,
        depart_time="08:00",
        adults=adults,
    )
    inbound = await train_service.find_earliest_schedule(
        from_station=to_station,
        to_station=from_station,
        depart_date=req.endDate,
        depart_time="17:00",
        adults=adults,
    )

    num_days = PERIOD_TO_DAYS.get(req.period, 2)
    try:
        start_dt = date.fromisoformat(req.startDate)
    except ValueError:
        start_dt = date.today()

    spots_per_day = {"여유": 2, "중간": 3, "강행군": 4}.get(req.intensity, 3)
    pool = _resolve_spot_pool(req.region2, req.purposes)
    time_slots = ["11:30", "13:30", "15:30", "18:00", "19:30"]

    days: List[DayItinerary] = []
    spot_idx = 0

    for d in range(1, num_days + 1):
        current_date = (start_dt + timedelta(days=d - 1)).isoformat()
        items: List[TimelineItem] = []

        # Day 1 starts with outbound train ticket
        if d == 1:
            items.append(
                TimelineItem(
                    id=f"day{d}_ticket_out",
                    kind="TICKET",
                    time=outbound.departTime,
                    title=f"가는 열차 ({outbound.from_station} → {outbound.to_station})",
                    subtitle=f"{outbound.durationText} · {req.people}",
                    trainNo=outbound.trainNo,
                    departTime=outbound.departTime,
                    arriveTime=outbound.arriveTime,
                    **{"from": outbound.from_station, "to": outbound.to_station},
                    price=outbound.price,
                    badgeText=outbound.badge or "AI 추천 최저가",
                )
            )

        # Fill day's normal itinerary items
        day_spot_count = spots_per_day if d != num_days or num_days == 1 else max(2, spots_per_day - 1)
        for slot_i in range(day_spot_count):
            spot = pool[spot_idx % len(pool)]
            spot_idx += 1
            items.append(
                TimelineItem(
                    id=f"day{d}_spot_{slot_i + 1}",
                    kind="NORMAL",
                    time=time_slots[min(slot_i, len(time_slots) - 1)],
                    title=spot["title"],
                    place=spot["place"],
                    category=spot["category"],
                    description=spot["desc"],
                )
            )

        # Last day ends with return train ticket
        if d == num_days:
            items.append(
                TimelineItem(
                    id=f"day{d}_ticket_in",
                    kind="TICKET",
                    time=inbound.departTime,
                    title=f"오는 열차 ({inbound.from_station} → {inbound.to_station})",
                    subtitle=f"{inbound.durationText} · {req.people}",
                    trainNo=inbound.trainNo,
                    departTime=inbound.departTime,
                    arriveTime=inbound.arriveTime,
                    **{"from": inbound.from_station, "to": inbound.to_station},
                    price=inbound.price,
                    badgeText=inbound.badge or "맞춤 귀가 열차",
                )
            )

        theme = (
            f"{req.region2} 도착 & {', '.join(req.purposes[:2]) or '핵심'} 투어"
            if d == 1
            else (f"{req.region2} 마무리 & 귀가" if d == num_days else f"{req.region2} 심화 로컬 탐방")
        )
        days.append(DayItinerary(day=d, date=current_date, theme=theme, items=items))

    purpose_label = ", ".join(req.purposes) if req.purposes else "맞춤 자유여행"
    summary = (
        f"{req.region1}에서 {req.region2}으로 떠나는 {req.period}({req.intensity}) {purpose_label} 코스입니다. "
        f"{from_station}↔{to_station} 맞춤 왕복 승차권이 포함되어 있습니다."
    )
    return ItineraryResponse(
        summary=summary,
        fromStation=from_station,
        toStation=to_station,
        days=days,
    )


async def recommend_packages(req: PackageRecommendRequest) -> PackageRecommendResponse:
    all_packages = await db.travelpackage.find_many(order={"price": "asc"})

    target_region = (req.region or req.region2 or "").strip()
    target_purposes = set(req.purposes)

    scored: List[Tuple[int, object]] = []
    for pkg in all_packages:
        # Filter by purpose if specified (at least one overlap if strict, or score boost)
        pkg_purposes = set(pkg.purposes or [])
        if target_purposes and not (pkg_purposes & target_purposes):
            continue

        score = 0
        if target_region:
            # Match either full region or city keyword
            region_tokens = [tok for tok in target_region.split() if len(tok) >= 2]
            if target_region in pkg.region or any(tok in pkg.region for tok in region_tokens):
                score += 10
        if req.period and pkg.period == req.period:
            score += 5
        score += len(pkg_purposes & target_purposes) * 4

        scored.append((score, pkg))

    # If strict purpose filtering emptied results, fallback to all packages ranked by region/period
    if not scored and all_packages:
        for pkg in all_packages:
            score = 0
            if target_region and any(tok in pkg.region for tok in target_region.split() if len(tok) >= 2):
                score += 10
            if req.period and pkg.period == req.period:
                score += 5
            scored.append((score, pkg))

    if req.sort == "price_asc":
        scored.sort(key=lambda x: (x[1].price, -x[0]))  # type: ignore[attr-defined]
    else:
        scored.sort(key=lambda x: (-x[0], x[1].price))  # type: ignore[attr-defined]

    total = len(scored)
    total_pages = max(1, math.ceil(total / req.size))
    start = (req.page - 1) * req.size
    page_items = scored[start : start + req.size]

    items = [
        PackageItemOut(
            id=pkg.id,  # type: ignore[attr-defined]
            title=pkg.title,  # type: ignore[attr-defined]
            region=pkg.region,  # type: ignore[attr-defined]
            period=pkg.period,  # type: ignore[attr-defined]
            purposes=list(pkg.purposes or []),  # type: ignore[attr-defined]
            price=pkg.price,  # type: ignore[attr-defined]
            provider=pkg.provider,  # type: ignore[attr-defined]
            description=pkg.description,  # type: ignore[attr-defined]
            highlights=list(pkg.highlights or []),  # type: ignore[attr-defined]
            thumbnailUrl=pkg.thumbnailUrl,  # type: ignore[attr-defined]
        )
        for _, pkg in page_items
    ]

    return PackageRecommendResponse(
        items=items,
        total=total,
        page=req.page,
        size=req.size,
        totalPages=total_pages,
    )
