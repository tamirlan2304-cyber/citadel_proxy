from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.dependencies import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse, UserLogin, UserRegister
from app.schemas.user import ActivationKeyResponse
from app.services.security import create_access_token, generate_activation_key, hash_password, verify_password
from app.tasks.email import send_activation_key_email_task


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=ActivationKeyResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: UserRegister, db: AsyncSession = Depends(get_db)) -> ActivationKeyResponse:
    result = await db.execute(
        select(User).where(User.email == payload.email)
    )
    existing_user = result.scalar_one_or_none()

    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    activation_key = generate_activation_key()
    activation_key_expires = datetime.now(timezone.utc) + timedelta(
        hours=settings.activation_key_expire_hours,
    )

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        activation_key=activation_key,
        activation_key_expires=activation_key_expires,
    )

    db.add(user)
    await db.commit()

    send_activation_key_email_task.delay(user.email, activation_key)

    return ActivationKeyResponse(
        message="Registration complete. Activation key has been sent to your email.",
    )


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    payload: UserLogin,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    result = await db.execute(
        select(User).where(User.email == payload.email)
    )
    user = result.scalar_one_or_none()

    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    access_token = create_access_token(subject=str(user.id))

    return TokenResponse(access_token=access_token)
