"""SQLAlchemy engine, session factory and the FastAPI DB dependency."""
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.config import settings

_url = settings.sqlalchemy_database_url
_is_sqlite = _url.startswith("sqlite")

# Neon's pooled connection string already does connection pooling via pgbouncer;
# stacking SQLAlchemy's own pool on top of a serverless function wastes connections.
engine = create_engine(
    _url,
    connect_args={"check_same_thread": False} if _is_sqlite else {},
    poolclass=NullPool if not _is_sqlite else None,
    pool_pre_ping=not _is_sqlite,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


_seeded = False


def get_db() -> Generator[Session, None, None]:
    global _seeded
    db = SessionLocal()
    try:
        if not _seeded:
            # shortcut: covers serverless runtimes that skip the lifespan startup hook; the
            # lifespan handler already does this on platforms where it does run, and
            # seed_if_empty is a no-op once the DB has data either way.
            from app.seed import seed_if_empty

            Base.metadata.create_all(bind=engine)
            seed_if_empty(db)
            _seeded = True
        yield db
    finally:
        db.close()
