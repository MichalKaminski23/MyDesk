import os


os.environ.update(
    {
        "DATABASE_URL": "sqlite://",
        "SECRET_KEY": "mydesk-isolated-test-key-never-for-production-0123456789abcdef",
        "ALGORITHM": "HS256",
        "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
        "ALLOWED_ORIGINS": "http://localhost",
    }
)
