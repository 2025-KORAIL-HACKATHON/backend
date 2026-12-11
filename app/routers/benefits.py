from fastapi import APIRouter, Depends
from prisma.models import User

from app.core.responses import ok
from app.core.security import get_current_user
from app.services import ticket_service

router = APIRouter(prefix="/benefits", tags=["E. 나의 티켓 & 혜택·정기권"])


@router.get("", summary="혜택·정기권 목록 조회")
async def get_benefits(user: User = Depends(get_current_user)):
    benefits = await ticket_service.list_benefits(user)
    return ok([b.model_dump() for b in benefits])


@router.post("/{benefitId}/claim", summary="혜택·정기권 발급")
async def claim_benefit(
    benefitId: str,
    user: User = Depends(get_current_user),
):
    benefit = await ticket_service.claim_benefit(user, benefitId)
    return ok(benefit.model_dump(), message="혜택이 발급되었습니다.")
