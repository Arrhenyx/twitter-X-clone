import json
import os
import ssl
from collections.abc import Generator
from urllib.parse import urlsplit
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker


def _connect_settings():
    raw = os.environ.get("DATABASE_URL")
    if not raw:
        raise RuntimeError("DATABASE_URL is required")
    url = make_url(raw)
    if url.drivername == "mysql":
        url = url.set(drivername="mysql+pymysql")
    query = dict(url.query)
    tls_value = query.pop("ssl", None)
    url = url.set(query=query)
    connect_args = {}
    if tls_value:
        options = json.loads(tls_value)
        if not isinstance(options, dict) or options.get("rejectUnauthorized") is not True:
            raise RuntimeError("Database TLS must require certificate verification")
        connect_args["ssl"] = ssl.create_default_context()
    elif url.host not in {"localhost", "127.0.0.1", "::1"}:
        raise RuntimeError("Non-local MySQL connections require verified TLS")
    return url, connect_args


DATABASE_URL, CONNECT_ARGS = _connect_settings()
engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=240, pool_size=5, max_overflow=5, connect_args=CONNECT_ARGS)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
