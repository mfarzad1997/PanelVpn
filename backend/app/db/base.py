"""Database base class and engine/session factory.

``Base`` is the SQLAlchemy declarative base shared by all models.
``engine`` / ``SessionLocal`` are created from ``settings.DATABASE_URL``.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all PanelVpn models."""


engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
