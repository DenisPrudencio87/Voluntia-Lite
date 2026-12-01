from sqlalchemy import create_engine, text
from .config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True, hide_parameters=True)


def connection():
    with engine.begin() as conn:
        yield conn


def one(conn, sql, **params):
    return conn.execute(text(sql), params).mappings().first()


def rows(conn, sql, **params):
    return [dict(row) for row in conn.execute(text(sql), params).mappings()]
