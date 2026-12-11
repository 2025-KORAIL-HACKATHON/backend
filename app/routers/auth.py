from typing import Optional
from fastapi import APIRouter, Depends
from prisma.models import User

from app.core.responses import ok
from app.core.security import get_current_user
from app.schemas.profile import DevLoginRequest, VerifyRequest
from app.services import profile_service

router = APIRouter(prefix="/auth", tags=["C. 여행 프로필 & 본인인증"])


@router.post("/dev-login", summary="개발/테스트용 JWT 토큰 발급 (더미 로그인)")
async def dev_login(req: DevLoginRequest):
    data = await profile_service.dev_login(req)
    return ok(data, message="개발용 JWT 토큰이 발급되었습니다.")


@router.get("/verify", summary="본인인증 상태 조회")
async def get_verify_status(user: User = Depends(get_current_user)):
    data = await profile_service.get_verification_status(user)
    return ok(data)


@router.post("/verify", summary="본인인증 완료 처리")
async def post_verify(
    req: Optional[VerifyRequest] = None,
    user: User = Depends(get_current_user),
):
    data = await profile_service.complete_verification(user, req)
    return ok(data, message="본인인증이 완료되었습니다.")
