import os


os.environ.setdefault(
    "PROXY_DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/proxy_server",
)
os.environ.setdefault(
    "PROXY_ACCESS_TOKEN_SECRET",
    "test-secret-key-with-enough-length-for-hs256",
)
