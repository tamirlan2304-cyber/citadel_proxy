import asyncio
from collections.abc import Callable, Generator
from unittest.mock import Mock

import asyncpg
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.engine import make_url

from app.api.endpoints import auth, users
from app.db.base import Base
from app.db.session import AsyncSessionLocal, engine
from app.main import app
from app.models import ProxyProtocol, User, VirtualMachine
from app.services.security import hash_password


TEST_DATABASE_URL = engine.url.render_as_string(hide_password=False)


def _async_run(coro):
    return asyncio.run(coro)


@pytest.fixture(scope="session", autouse=True)
def test_database() -> Generator[None, None, None]:
    _async_run(_create_test_database())

    yield

    _async_run(engine.dispose())


@pytest.fixture(autouse=True)
def clean_database(test_database: None) -> Generator[None, None, None]:
    _async_run(_reset_database())

    yield


@pytest.fixture
def email_task_delay(monkeypatch: pytest.MonkeyPatch) -> Mock:
    task_delay = Mock()

    monkeypatch.setattr(auth.send_activation_key_email_task, "delay", task_delay)
    monkeypatch.setattr(users.send_activation_key_email_task, "delay", task_delay)

    return task_delay


@pytest.fixture
def client(email_task_delay: Mock) -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def get_user_by_email() -> Callable[[str], User | None]:
    return lambda email: _async_run(_get_user_by_email(email))


@pytest.fixture
def create_user() -> Callable[..., User]:
    def _create_user(
        email: str = "user@example.com",
        password: str = "StrongPassword123",
        activation_key: str | None = "activation-key-1234567890",
    ) -> User:
        return _async_run(_create_user_record(email, password, activation_key))

    return _create_user


@pytest.fixture
def create_virtual_machine() -> Callable[..., VirtualMachine]:
    def _create_virtual_machine(
        name: str = "proxy-1",
        host: str = "127.0.0.1",
        port: int = 1080,
        protocol: ProxyProtocol = ProxyProtocol.socks5,
        current_user_id: int | None = None,
    ) -> VirtualMachine:
        return _async_run(
            _create_virtual_machine_record(
                name=name,
                host=host,
                port=port,
                protocol=protocol,
                current_user_id=current_user_id,
            )
        )

    return _create_virtual_machine


@pytest.fixture
def get_virtual_machine_by_id() -> Callable[[int], VirtualMachine | None]:
    return lambda virtual_machine_id: _async_run(
        _get_virtual_machine_by_id(virtual_machine_id)
    )


async def _create_test_database() -> None:
    url = make_url(TEST_DATABASE_URL)
    database_name = url.database

    if database_name is None:
        raise RuntimeError("Test database name is not configured")

    maintenance_url = url.set(database="postgres").render_as_string(hide_password=False)
    maintenance_dsn = maintenance_url.replace("postgresql+asyncpg://", "postgresql://")

    connection = await asyncpg.connect(maintenance_dsn, ssl=False)

    try:
        exists = await connection.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1",
            database_name,
        )

        if exists is None:
            await connection.execute(f'CREATE DATABASE "{database_name}"')
    finally:
        await connection.close()


async def _reset_database() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)


async def _get_user_by_email(email: str) -> User | None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()


async def _create_user_record(
    email: str,
    password: str,
    activation_key: str | None,
) -> User:
    async with AsyncSessionLocal() as db:
        user = User(
            email=email,
            password_hash=hash_password(password),
            activation_key=activation_key,
        )

        db.add(user)
        await db.commit()
        await db.refresh(user)

        return user


async def _create_virtual_machine_record(
    name: str,
    host: str,
    port: int,
    protocol: ProxyProtocol,
    current_user_id: int | None,
) -> VirtualMachine:
    async with AsyncSessionLocal() as db:
        virtual_machine = VirtualMachine(
            name=name,
            host=host,
            port=port,
            protocol=protocol,
            current_user_id=current_user_id,
        )

        db.add(virtual_machine)
        await db.commit()
        await db.refresh(virtual_machine)

        return virtual_machine


async def _get_virtual_machine_by_id(virtual_machine_id: int) -> VirtualMachine | None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(VirtualMachine).where(VirtualMachine.id == virtual_machine_id)
        )
        return result.scalar_one_or_none()
