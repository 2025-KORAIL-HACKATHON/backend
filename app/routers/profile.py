from fastapi import APIRouter, Depends
from prisma.models import User

from app.core.responses import ok
from app.core.security import get_current_user
from app.schemas.profile import TravelProfileIn
from app.services import profile_service

router = APIRouter(prefix="/profile", tags=["C. 여행 프로필 & 본인인증"])


@router.get("/me", summary="내 여행 프로필 조회 (없으면 null)")
async def get_my_profile(user: User = Depends(get_current_user)):
    profile = await profile_service.get_my_profile(user)
    return ok(profile.model_dump() if profile else None)


@router.put("/me", summary="내 여행 프로필 생성/수정")
async def upsert_my_profile(
    body: TravelProfileIn,
    user: User = Depends(get_current_user),
):
    profile = await profile_service.upsert_my_profile(user, body)
    return ok(profile.model_dump(), message="여행 프로필이 저장되었습니다.")
