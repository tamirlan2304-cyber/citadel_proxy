from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: dict[int, set[WebSocket]] = defaultdict(set)

    async def connect(self, user_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections[user_id].add(websocket)

    def disconnect(self, user_id: int, websocket: WebSocket) -> None:
        self.active_connections[user_id].discard(websocket)

        if not self.active_connections[user_id]:
            self.active_connections.pop(user_id, None)

    async def send_status(
        self,
        user_id: int,
        status: str,
        message: str | None = None,
    ) -> None:
        payload = {
            "status": status,
        }

        if message is not None:
            payload["message"] = message

        disconnected_websockets: list[WebSocket] = []

        for websocket in self.active_connections.get(user_id, set()):
            try:
                await websocket.send_json(payload)
            except RuntimeError:
                disconnected_websockets.append(websocket)

        for websocket in disconnected_websockets:
            self.disconnect(user_id, websocket)


connection_manager = ConnectionManager()