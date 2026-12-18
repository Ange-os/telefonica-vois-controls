from contextlib import contextmanager
from typing import Generator

from psycopg2 import pool
from psycopg2.extras import RealDictCursor

from app.config import settings

_connection_pool: pool.ThreadedConnectionPool | None = None


def init_pool() -> None:
    global _connection_pool
    if _connection_pool is None:
        _connection_pool = pool.ThreadedConnectionPool(
            minconn=1,
            maxconn=10,
            dsn=settings.database_url,
        )


def close_pool() -> None:
    global _connection_pool
    if _connection_pool is not None:
        _connection_pool.closeall()
        _connection_pool = None


@contextmanager
def get_connection() -> Generator:
    if _connection_pool is None:
        init_pool()
    assert _connection_pool is not None
    conn = _connection_pool.getconn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        _connection_pool.putconn(conn)


@contextmanager
def get_cursor() -> Generator:
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
