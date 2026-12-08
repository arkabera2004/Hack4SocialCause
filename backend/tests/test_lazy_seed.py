"""get_db() must seed on first use if the lifespan startup hook never ran."""
import app.db as db_module
from app.db import Base, engine, get_db
from app.models import Village


def test_get_db_seeds_when_lifespan_was_skipped():
    Base.metadata.drop_all(bind=engine)
    db_module._seeded = False

    gen = get_db()
    db = next(gen)
    try:
        assert db.query(Village).first() is not None
    finally:
        gen.close()
