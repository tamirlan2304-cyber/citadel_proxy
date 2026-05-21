from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db
from app.models.user import User
from app.models.virtual_machine import VirtualMachine
from app.schemas.virtual_machine import ActivateKeyRequest, ProxyConnectionResponse
from app.services.connection_manager import connection_manager
from app.services.security import create_access_token


router = APIRouter(prefix="/connections", tags=["connections"])


@router.post("/activate-key", response_model=ProxyConnectionResponse)
async def activate_key(
    payload: ActivateKeyRequest,
    db: AsyncSession = Depends(get_db),
) -> ProxyConnectionResponse:
    result = await db.execute(
        select(User).where(User.activation_key == payload.activation_key)
    )
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activation key not found",
        )

    activation_key_expires = user.activation_key_expires

    if activation_key_expires is not None:
        if activation_key_expires.tzinfo is None:
            activation_key_expires = activation_key_expires.replace(tzinfo=timezone.utc)

        if activation_key_expires < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Activation key expired",
            )

    result = await db.execute(
        select(VirtualMachine).where(VirtualMachine.current_user_id == user.id)
    )
    existing_virtual_machine = result.scalar_one_or_none()

    if existing_virtual_machine is not None:
        user.activation_key = None
        user.activation_key_expires = None

        await db.commit()
        await db.refresh(existing_virtual_machine)

        await connection_manager.send_status(
            user.id,
            "connected",
            f"Connected to {existing_virtual_machine.name}",
        )

        return build_proxy_connection_response(user, existing_virtual_machine)

    result = await db.execute(
        select(VirtualMachine).where(
            VirtualMachine.is_active.is_(True),
            VirtualMachine.current_user_id.is_(None),
        )
        .order_by(VirtualMachine.id).limit(1)
    )
    virtual_machine = result.scalar_one_or_none()

    if virtual_machine is None:
        await connection_manager.send_status(
            user.id,
            "no_free_vms",
            "All proxies are busy",
        )

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="All proxies are busy",
        )

    virtual_machine.current_user_id = user.id
    virtual_machine.last_used_at = datetime.now(timezone.utc)

    user.activation_key = None
    user.activation_key_expires = None

    await db.commit()
    await db.refresh(virtual_machine)

    await connection_manager.send_status(
        user.id,
        "connected",
        f"Connected to {virtual_machine.name}",
    )

    return ProxyConnectionResponse(
        status="connected",
        user_id=user.id,
        virtual_machine=virtual_machine,
        access_token=create_access_token(str(user.id)),
    )


@router.post(
    "/disconnect",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def disconnect(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    result = await db.execute(
        select(VirtualMachine).where(
            VirtualMachine.current_user_id == current_user.id,
        )
    )
    virtual_machine = result.scalar_one_or_none()

    if virtual_machine is not None:
        virtual_machine.current_user_id = None
        await db.commit()

    await connection_manager.send_status(
        current_user.id,
        "disconnected",
    )


def build_proxy_connection_response(
    user: User,
    virtual_machine: VirtualMachine,
) -> ProxyConnectionResponse:
    return ProxyConnectionResponse(
        status="connected",
        user_id=user.id,
        virtual_machine=virtual_machine,
        access_token=create_access_token(str(user.id)),
    )
