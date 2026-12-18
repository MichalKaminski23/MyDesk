import os
from unittest import TestCase

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import Base, ensure_postgresql_reservation_constraints
import app.models


def get_test_database_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL") or settings.TEST_DATABASE_URL
    if not url:
        raise RuntimeError(
            "TEST_DATABASE_URL must be set to a PostgreSQL database URL "
            "(e.g. postgresql+psycopg2://mydesk_user:change_me@localhost:5432/mydesk_test)."
        )
    if not url.startswith("postgresql"):
        raise RuntimeError(
            "TEST_DATABASE_URL must use PostgreSQL (e.g. postgresql+psycopg2://...)."
        )
    return url


class PostgreSQLTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.engine = create_engine(get_test_database_url(), pool_pre_ping=True)
        cls.addClassCleanup(cls.engine.dispose)
        Base.metadata.drop_all(cls.engine)
        Base.metadata.create_all(cls.engine)
        ensure_postgresql_reservation_constraints(cls.engine)
        cls.session = sessionmaker(autocommit=False, autoflush=False, bind=cls.engine)

    def setUp(self):
        super().setUp()
        with self.engine.begin() as connection:
            connection.execute(
                text("TRUNCATE TABLE reservations, resources, users RESTART IDENTITY CASCADE")
            )
