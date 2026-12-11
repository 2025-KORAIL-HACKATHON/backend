from fastapi import APIRouter, Depends
from prisma.models import User

from app.core.responses import ok
from app.core.security import get_current_user
from app.schemas.ticket import QuickBuyRequest, TicketCreateRequest
from app.services import ticket_service

router = APIRouter(prefix="/tickets", tags=["E. 나의 티켓 & 혜택·정기권"])


@router.post("/quick-buy", summary="선택 조건의 가장 빠른 열차 간편구매 (편도/왕복)")
async def quick_buy(
    body: QuickBuyRequest,
    user: User = Depends(get_current_user),
):
    result = await ticket_service.quick_buy_ticket(user, body)
    return ok(result, message="간편구매가 완료되었습니다.")


@router.get("/purchase-history", summary="승차권 구매 이력 보유 여부 조회")
async def purchase_history(user: User = Depends(get_current_user)):
    result = await ticket_service.get_purchase_history(user)
    return ok(result)


@router.get("", summary="내 예매 티켓/패키지 목록 조회")
async def get_tickets(user: User = Depends(get_current_user)):
    tickets = await ticket_service.list_my_tickets(user)
    return ok([t.model_dump(by_alias=True) for t in tickets])


@router.post("", summary="승차권(편도/왕복) 또는 패키지 예약 생성")
async def create_ticket(
    body: TicketCreateRequest,
    user: User = Depends(get_current_user),
):
    result = await ticket_service.create_ticket(user, body)
    return ok(result, message="예약이 완료되었습니다.")


@router.delete("/{ticketId}", summary="예매 취소")
async def delete_ticket(
    ticketId: str,
    user: User = Depends(get_current_user),
):
    result = await ticket_service.delete_ticket(user, ticketId)
    return ok(result, message="예매가 취소되었습니다.")
