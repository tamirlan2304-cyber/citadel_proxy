from datetime import datetime
from enum import StrEnum

from sqlalchemy import Boolean, DateTime, String, func, ForeignKey, Enum, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ProxyProtocol(StrEnum):
    http = "http"
    https = "https"
    socks5 = "socks5"


class VirtualMachine(Base):
    __tablename__ = "virtual_machines"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    host: Mapped[str] = mapped_column(String(250), nullable=False)
    port: Mapped[int] = mapped_column(Integer,nullable=False)
    protocol: Mapped[ProxyProtocol] = mapped_column(Enum(ProxyProtocol), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    current_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), unique=True,nullable=True, index=True)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)   

    current_user: Mapped["User | None"] = relationship(back_populates="virtual_machines")
