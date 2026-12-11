from typing import Optional
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from prisma.models import User

from app.core.exceptions import AppException
from app.core.responses import ok
from app.core.security import get_current_user, get_ws_user
from app.core.ws_manager import ws_manager
from app.schemas.chat import CompanionRequestBody, SendMessageRequest
from app.services import chat_service

router = APIRouter(prefix="/chat", tags=["G. 1:1 채팅 (REST & WebSocket)"])


@router.get("/rooms", summary="내 채팅방 목록 조회")
async def list_chat_rooms(user: User = Depends(get_current_user)):
    rooms = await chat_service.list_my_rooms(user)
    return ok([r.model_dump() for r in rooms])


@router.get("/rooms/{roomId}/messages", summary="채팅방 메시지 내역 조회")
async def get_chat_messages(
    roomId: str,
    user: User = Depends(get_current_user),
):
    messages = await chat_service.get_room_messages(user, roomId)
    return ok([m.model_dump(by_alias=True) for m in messages])


@router.post("/rooms/{roomId}/messages", summary="메시지 전송 및 채팅방 마지막 메시지 갱신")
async def post_chat_message(
    roomId: str,
    body: SendMessageRequest,
    user: User = Depends(get_current_user),
):
    msg = await chat_service.send_message(user, roomId, body.text)
    return ok(msg.model_dump(by_alias=True))


@router.post("/rooms/{roomId}/companion-request", summary="채팅방 내 동행 신청 처리 (시스템 메시지 기록)")
async def companion_request(
    roomId: str,
    body: Optional[CompanionRequestBody] = None,
    user: User = Depends(get_current_user),
):
    msg = await chat_service.send_companion_request(
        user,
        roomId,
        custom_message=body.message if body else None,
    )
    return ok(msg.model_dump(by_alias=True), message="동행 신청이 완료되었습니다.")


@router.websocket("/ws/{roomId}")
async def chat_websocket(
    websocket: WebSocket,
    roomId: str,
    token: Optional[str] = None,
    testUserId: Optional[str] = None,
):
    """
    실시간 1:1 채팅 WebSocket 엔드포인트.
    연결 예시:
      ws://localhost:8000/api/v1/chat/ws/{roomId}?token=<JWT>
      ws://localhost:8000/api/v1/chat/ws/{roomId}?testUserId=user_demo_001
    수신 JSON:
      {"type": "message", "text": "안녕하세요!"}
      {"type": "companion_request", "message": "선택 메시지"}
    """
    try:
        user = await get_ws_user(token=token, test_user_id=testUserId)
        await chat_service._get_room_for_member(roomId, user.id)
    except AppException as exc:
        await websocket.close(code=4401 if exc.status_code == 401 else 4403, reason=exc.message)
        return

    await ws_manager.connect(roomId, user.id, websocket)
    try:
        while True:
            payload = await websocket.receive_json()
            msg_type = payload.get("type", "message")
            if msg_type == "companion_request":
                await chat_service.send_companion_request(
                    user,
                    roomId,
                    custom_message=payload.get("message"),
                )
            else:
                text = str(payload.get("text", "")).strip()
                if text:
                    await chat_service.send_message(user, roomId, text)
    except WebSocketDisconnect:
        ws_manager.disconnect(roomId, websocket)
    except Exception:
        ws_manager.disconnect(roomId, websocket)
