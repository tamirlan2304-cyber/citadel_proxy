import asyncio

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.virtual_machine import ProxyProtocol, VirtualMachine


INITIAL_VIRTUAL_MACHINES = [
    {
        "name": "proxy-1",
        "host": "127.0.0.1",
        "port": 1080,
        "protocol": ProxyProtocol.socks5,
    },
    {
        "name": "proxy-2",
        "host": "10.10.0.2",
        "port": 8080,
        "protocol": ProxyProtocol.http,
    },
    {
        "name": "proxy-3",
        "host": "10.10.0.3",
        "port": 3128,
        "protocol": ProxyProtocol.https,
    },
]


async def seed_virtual_machines() -> None:
    async with AsyncSessionLocal() as db:
        for virtual_machine_data in INITIAL_VIRTUAL_MACHINES:
            result = await db.execute(
                select(VirtualMachine).where(
                    VirtualMachine.name == virtual_machine_data["name"],
                )
            )

            if result.scalar_one_or_none() is None:
                db.add(VirtualMachine(**virtual_machine_data))

        await db.commit()


async def main() -> None:
    await seed_virtual_machines()


if __name__ == "__main__":
    asyncio.run(main())
