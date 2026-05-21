from pydantic import BaseModel, Field

from app.models.virtual_machine import ProxyProtocol


class VirtualMachineCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    host: str = Field(min_length=3, max_length=250)
    port: int = Field(gt=0, le=65535)
    protocol: ProxyProtocol


class VirtualMachineRead(BaseModel):
    id: int
    name: str
    host: str
    port: int
    protocol: ProxyProtocol
    is_active: bool
    current_user_id: int | None

    model_config = {"from_attributes": True}


class ActivateKeyRequest(BaseModel):
    activation_key: str = Field(min_length=16, max_length=64)


class ProxyConnectionResponse(BaseModel):
    status: str
    user_id: int
    virtual_machine: VirtualMachineRead
    access_token: str
    token_type: str = "bearer"
