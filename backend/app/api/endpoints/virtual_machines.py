from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db
from app.models.user import User
from app.models.virtual_machine import VirtualMachine
from app.schemas.virtual_machine import VirtualMachineCreate, VirtualMachineRead


router = APIRouter(prefix="/virtual-machines", tags=["virtual machines"])


@router.post("", response_model=VirtualMachineRead, status_code=status.HTTP_201_CREATED)
async def create_virtual_machine(
    payload: VirtualMachineCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> VirtualMachine:
    result = await db.execute(
        select(VirtualMachine).where(VirtualMachine.name == payload.name)
    )
    existing_virtual_machine = result.scalar_one_or_none()

    if existing_virtual_machine is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Virtual machine with this name already exists",
        )

    virtual_machine = VirtualMachine(
        name=payload.name,
        host=payload.host,
        port=payload.port,
        protocol=payload.protocol,
    )

    db.add(virtual_machine)
    await db.commit()
    await db.refresh(virtual_machine)

    return virtual_machine


@router.get("", response_model=list[VirtualMachineRead])
async def get_virtual_machines(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[VirtualMachine]:
    result = await db.execute(
        select(VirtualMachine).order_by(VirtualMachine.id)
    )

    return list(result.scalars().all())


@router.get("/{virtual_machine_id}", response_model=VirtualMachineRead)
async def get_virtual_machine(
    virtual_machine_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> VirtualMachine:
    result = await db.execute(
        select(VirtualMachine).where(VirtualMachine.id == virtual_machine_id)
    )
    virtual_machine = result.scalar_one_or_none()

    if virtual_machine is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Virtual machine not found",
        )

    return virtual_machine