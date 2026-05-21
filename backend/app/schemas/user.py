from datetime import datetime

from pydantic import BaseModel


class UserProfile(BaseModel):
    id: int
    email: str
    is_active: bool
    has_activation_key: bool
    activation_key_expires: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ActivationKeyResponse(BaseModel):
    message: str
