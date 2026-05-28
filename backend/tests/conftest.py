import os


os.environ["PROXY_DATABASE_URL"] = os.getenv(
    "PROXY_TEST_DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5433/proxy_server_test",
)
os.environ["PROXY_ACCESS_TOKEN_SECRET"] = os.getenv(
    "PROXY_ACCESS_TOKEN_SECRET",
    "test-secret-key-with-enough-length-for-hs256",
)
