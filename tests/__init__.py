import os


_test_database_url = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://mydesk_user:change_me@localhost:5432/mydesk_test",
)

os.environ.update(
    {
        "DATABASE_URL": _test_database_url,
        "SECRET_KEY": "mydesk-isolated-test-key-never-for-production-0123456789abcdef",
        "ALGORITHM": "HS256",
        "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
        "ALLOWED_ORIGINS": "http://localhost",
    }
)
