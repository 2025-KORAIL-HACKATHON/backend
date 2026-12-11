from datetime import datetime, timezone
from typing import List, Optional
from prisma.models import ChatMessage, ChatRoom, User

from app.core.database import db
from app.core.exceptions import AppException
from app.core.ws_manager import ws_manager
from app.schemas.chat import ChatMessageOut, ChatRoomOut


def _format_relative_korean(dt: datetime) -> str:
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    diff_sec = max(0, int((now - dt).total_seconds()))
    if diff_sec < 60:
        return "방금 전"
    if diff_sec < 3600:
        return f"{diff_sec // 60}분 전"
    if diff_sec < 86400:
        return f"{diff_sec // 3600}시간 전"
    return f"{diff_sec // 86400}일 전"


def _to_message_out(msg: ChatMessage, viewer_id: str) -> ChatMessageOut:
    if msg.isSystem or msg.senderId is None:
        from_role = "system"
    elif msg.senderId == viewer_id:
        from_role = "me"
    else:
        from_role = "other"

    return ChatMessageOut(
        id=msg.id,
        roomId=msg.roomId,
        **{"from": from_role},
        text=msg.text,
        ts=msg.createdAt.isoformat(),
    )


async def _get_room_for_member(room_id: str, user_id: str) -> ChatRoom:
    room = await db.chatroom.find_unique(where={"id": room_id})
    if not room:
        raise AppException(404, "CHAT_ROOM_NOT_FOUND", "채팅방을 찾을 수 없습니다.")
    if room.userAId != user_id and room.userBId != user_id:
        raise AppException(403, "FORBIDDEN_CHAT_ROOM", "해당 채팅방에 접근 권한이 없습니다.")
    return room


async def list_my_rooms(user: User) -> List[ChatRoomOut]:
    rooms = await db.chatroom.find_many(
        where={"OR": [{"userAId": user.id}, {"userBId": user.id}]},
        include={
            "userA": {"include": {"profile": True}},
            "userB": {"include": {"profile": True}},
        },
        order={"updatedAt": "desc"},
    )

    results: List[ChatRoomOut] = []
    for room in rooms:
        partner = room.userB if room.userAId == user.id else room.userA
        partner_name = "여행 메이트"
        if partner:
            partner_name = partner.profile.nickname if partner.profile else partner.name

        results.append(
            ChatRoomOut(
                id=room.id,
                postId=room.postId,
                name=partner_name,
                lastText=room.lastText,
                lastAgo=_format_relative_korean(room.updatedAt),
                updatedAt=room.updatedAt.isoformat(),
            )
        )
    return results


async def get_room_messages(user: User, room_id: str) -> List[ChatMessageOut]:
    await _get_room_for_member(room_id, user.id)
    messages = await db.chatmessage.find_many(
        where={"roomId": room_id},
        order={"createdAt": "asc"},
    )
    return [_to_message_out(m, user.id) for m in messages]


async def send_message(user: User, room_id: str, text: str) -> ChatMessageOut:
    await _get_room_for_member(room_id, user.id)
    cleaned = text.strip()
    if not cleaned:
        raise AppException(400, "EMPTY_MESSAGE", "메시지 내용을 입력해 주세요.")

    msg = await db.chatmessage.create(
        data={
            "roomId": room_id,
            "senderId": user.id,
            "isSystem": False,
            "text": cleaned,
        }
    )
    await db.chatroom.update(
        where={"id": room_id},
        data={"lastText": cleaned},
    )

    await ws_manager.broadcast_message(
        room_id=room_id,
        message_id=msg.id,
        sender_id=user.id,
        is_system=False,
        text=msg.text,
        ts=msg.createdAt.isoformat(),
    )
    return _to_message_out(msg, user.id)


async def send_companion_request(
    user: User,
    room_id: str,
    custom_message: Optional[str] = None,
) -> ChatMessageOut:
    room = await _get_room_for_member(room_id, user.id)
    profile = await db.travelprofile.find_unique(where={"userId": user.id})
    display_name = profile.nickname if profile else user.name

    sys_text = (
        custom_message.strip()
        if custom_message and custom_message.strip()
        else f"[동행 신청] {display_name}님이 공식 여행 동행을 신청했습니다. 수락하고 함께 일정을 확정해 보세요!"
    )

    msg = await db.chatmessage.create(
        data={
            "roomId": room_id,
            "senderId": None,
            "isSystem": True,
            "text": sys_text,
        }
    )
    await db.chatroom.update(
        where={"id": room_id},
        data={"lastText": sys_text},
    )

    # Update related MateMatch status if present
    if room.postId:
        other_id = room.userBId if room.userAId == user.id else room.userAId
        await db.matematch.update_many(
            where={
                "postId": room.postId,
                "applicantId": {"in": [user.id, other_id]},
            },
            data={"status": "COMPANION_REQUESTED"},
        )

    await ws_manager.broadcast_message(
        room_id=room_id,
        message_id=msg.id,
        sender_id=None,
        is_system=True,
        text=msg.text,
        ts=msg.createdAt.isoformat(),
    )
    return _to_message_out(msg, user.id)
