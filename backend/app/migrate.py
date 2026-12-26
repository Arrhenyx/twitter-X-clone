from alembic import command
from alembic.config import Config
from sqlalchemy import text
from .database import engine


def run_migrations():
    cfg = Config("backend/alembic.ini")
    with engine.connect() as connection:
        locked = False
        if connection.dialect.name == "mysql":
            locked = connection.execute(text("SELECT GET_LOCK('twitclone_schema_migration', 30)")).scalar() == 1
            if not locked:
                raise RuntimeError("Could not acquire schema migration lock")
        try:
            cfg.attributes["connection"] = connection
            command.upgrade(cfg, "head")
        finally:
            if locked:
                connection.execute(text("SELECT RELEASE_LOCK('twitclone_schema_migration')"))
