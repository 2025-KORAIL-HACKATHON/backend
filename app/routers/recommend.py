from fastapi import APIRouter

from app.core.responses import ok
from app.schemas.recommend import ItineraryRequest, PackageRecommendRequest
from app.services import recommend_service

router = APIRouter(prefix="/recommend", tags=["D. ko-trip (AI 여행 코스 & 패키지 추천)"])


@router.post("/itinerary", summary="자유여행 AI 일정표 및 맞춤 가는/오는 승차권 생성")
async def create_itinerary(body: ItineraryRequest):
    result = await recommend_service.generate_itinerary(body)
    return ok(result.model_dump(by_alias=True))


@router.post("/packages", summary="도착지·기간·목적 기반 패키지 추천 리스트 조회")
async def get_recommended_packages(body: PackageRecommendRequest):
    result = await recommend_service.recommend_packages(body)
    return ok(result.model_dump())
