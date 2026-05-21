from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.virtual_machine import VirtualMachine
from app.services.connection_manager import connection_manager


router = APIRouter(prefix="/ws", tags=["websocket"])


@router.websocket("/connection-status/{user_id}")
async def connection_status(
    websocket: WebSocket,
    user_id: int,
) -> None:
    await connection_manager.connect(user_id, websocket)
    await websocket.send_json(await get_current_connection_status(user_id))

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connection_manager.disconnect(user_id, websocket)


async def get_current_connection_status(user_id: int) -> dict:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(VirtualMachine).where(VirtualMachine.current_user_id == user_id)
        )
        virtual_machine = result.scalar_one_or_none()

    if virtual_machine is None:
        return {
            "status": "disconnected",
            "message": "No active proxy connection",
        }

    return {
        "status": "connected",
        "message": f"Connected to {virtual_machine.name}",
        "virtual_machine": {
            "id": virtual_machine.id,
            "name": virtual_machine.name,
            "host": virtual_machine.host,
            "port": virtual_machine.port,
            "protocol": virtual_machine.protocol.value,
        },
    }
