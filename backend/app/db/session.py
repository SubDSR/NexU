from __future__ import annotations
from sqlalchemy import Engine, create_engine, func, select
from sqlalchemy.pool import StaticPool
from app.db.tables import metadata, users


def make_engine(url: str) -> Engine:
    """Crea el engine. Acepta `postgresql://` (se normaliza a psycopg 3) o `sqlite://`."""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    if url.startswith("sqlite"):
        kwargs: dict = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in url or url in ("sqlite://", "sqlite:///"):
            kwargs["poolclass"] = StaticPool  # misma BD en memoria para todos los hilos
        return create_engine(url, **kwargs)
    return create_engine(url, pool_pre_ping=True)


def init_db(engine: Engine) -> None:
    """Crea las tablas que falten (para producción real, usar Alembic)."""
    metadata.create_all(engine)


def seed_if_empty(engine: Engine) -> bool:
    """Carga los datos de `mock_data` solo si la BD está vacía. True si sembró."""
    from mock_data import (
        USERS, PROPERTIES, BOOKINGS, REVIEWS, NOTIFICATIONS, CONVERSATIONS, AMENITY_CATEGORIES,
    )
    from app.db import tables as t

    with engine.begin() as conn:
        if conn.scalar(select(func.count()).select_from(users)):
            return False
        for table, rows in (
            (t.users, USERS), (t.properties, PROPERTIES), (t.bookings, BOOKINGS),
            (t.reviews, REVIEWS), (t.notifications, NOTIFICATIONS),
        ):
            if rows:
                conn.execute(table.insert(), [r.model_dump() for r in rows])
        for c in CONVERSATIONS:
            conn.execute(t.conversations.insert().values(
                id=c.id, participants=c.participants,
                property_id=c.property_id, last_message_at=c.last_message_at,
            ))
            for m in c.messages:
                conn.execute(t.messages.insert().values(conversation_id=c.id, **m.model_dump()))
        for ci, cat in enumerate(AMENITY_CATEGORIES):
            conn.execute(t.amenity_categories.insert().values(position=ci, title=cat.title))
            for ai, a in enumerate(cat.amenities):
                conn.execute(t.amenities.insert().values(
                    category_position=ci, position=ai, **a.model_dump()))
    return True
