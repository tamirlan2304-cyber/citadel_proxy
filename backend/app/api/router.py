from fastapi import APIRouter

from app.api.endpoints import auth, users, virtual_machines, connections, websocket


api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(virtual_machines.router)
api_router.include_router(connections.router)
api_router.include_router(websocket.router)