from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.auth import ChangePasswordRequest
from app.schemas.user import ActivationKeyResponse, UserProfile
from app.services.security import generate_activation_key, hash_password, verify_password
from app.tasks.email import send_activation_key_email_task


router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserProfile)
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post("/me/activation-key", response_model=ActivationKeyResponse)
async def refresh_activation_key(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ActivationKeyResponse:
    activation_key = generate_activation_key()
    activation_key_expires = datetime.now(timezone.utc) + timedelta(
        hours=settings.activation_key_expire_hours,
    )

    current_user.activation_key = activation_key
    current_user.activation_key_expires = activation_key_expires

    await db.commit()

    send_activation_key_email_task.delay(current_user.email, activation_key)

    return ActivationKeyResponse(
        message="Activation key refreshed and sent to your email.",
    )


@router.post("/me/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    if not verify_password(payload.old_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Old password is incorrect",
        )

    current_user.password_hash = hash_password(payload.new_password)

    await db.commit()
