from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

if not settings.DATABASE_URL.startswith("postgresql"):
    raise ValueError(
        "DATABASE_URL must use PostgreSQL (e.g. postgresql+psycopg2://user:password@localhost:5432/mydesk_db)."
    )

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

_CREATE_OVERLAP_CONSTRAINT_SQL = text("""
    DO $$
    BEGIN
        IF to_regclass('reservations') IS NOT NULL
           AND NOT EXISTS (
               SELECT 1
               FROM pg_constraint
               WHERE conname = 'ex_reservations_no_active_overlap'
                 AND conrelid = to_regclass('reservations')
           ) THEN
            ALTER TABLE reservations
            ADD CONSTRAINT ex_reservations_no_active_overlap
            EXCLUDE USING gist (
                resource_id WITH =,
                tsrange(start_time, end_time, '[)') WITH &&
            )
            WHERE (status = 'active');
        END IF;
    END $$;
""")


def _apply_postgresql_reservation_constraints(connection) -> None:
    has_extension = connection.execute(
        text("SELECT 1 FROM pg_extension WHERE extname = 'btree_gist'")
    ).scalar()
    if not has_extension:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS btree_gist"))
    connection.execute(_CREATE_OVERLAP_CONSTRAINT_SQL)


@event.listens_for(Base.metadata, "after_create")
def _ensure_constraints_after_create(metadata, connection, **kwargs) -> None:
    if connection.dialect.name != "postgresql":
        return
    if "reservations" in metadata.tables:
        _apply_postgresql_reservation_constraints(connection)


def ensure_postgresql_reservation_constraints(bind_engine: Engine | None = None) -> None:
    target_engine = bind_engine or engine
    with target_engine.begin() as connection:
        _apply_postgresql_reservation_constraints(connection)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
