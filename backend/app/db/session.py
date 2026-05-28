from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings

engine_options = {
    "echo": False,
}

if settings.database_url.endswith("_test"):
    engine_options["poolclass"] = NullPool

engine = create_async_engine(
    settings.database_url,
    **engine_options,
)

AsyncSessionLocal = async_sessionmaker(
    bind = engine,
    class_ = AsyncSession,
    expire_on_commit = False,
    autoflush=False
)
