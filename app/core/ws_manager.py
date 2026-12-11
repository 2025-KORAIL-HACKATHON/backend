from collections import defaultdict
from typing import Dict, List, Tuple
from fastapi import WebSocket


class ChatConnectionManager:
    """In-memory WebSocket connection manager keyed by room_id."""

    def __init__(self) -> None:
        # room_id -> list of (user_id, websocket)
        self._rooms: Dict[str, List[Tuple[str, WebSocket]]] = defaultdict(list)

    async def connect(self, room_id: str, user_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms[room_id].append((user_id, websocket))

    def disconnect(self, room_id: str, websocket: WebSocket) -> None:
        if room_id in self._rooms:
            self._rooms[room_id] = [
                (uid, ws) for uid, ws in self._rooms[room_id] if ws is not websocket
            ]
            if not self._rooms[room_id]:
                del self._rooms[room_id]

    async def broadcast_message(
        self,
        room_id: str,
        message_id: str,
        sender_id: str | None,
        is_system: bool,
        text: str,
        ts: str,
    ) -> None:
        connections = list(self._rooms.get(room_id, []))
        stale: List[WebSocket] = []

        for viewer_id, ws in connections:
            if is_system or sender_id is None:
                from_role = "system"
            elif viewer_id == sender_id:
                from_role = "me"
            else:
                from_role = "other"

            payload = {
                "event": "new_message",
                "data": {
                    "id": message_id,
                    "roomId": room_id,
                    "from": from_role,
                    "text": text,
                    "ts": ts,
                },
            }
            try:
                await ws.send_json(payload)
            except Exception:
                stale.append(ws)

        for ws in stale:
            self.disconnect(room_id, ws)


ws_manager = ChatConnectionManager()
