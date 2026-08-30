from __future__ import annotations

from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import DATABASE_URL, IS_SQL_SERVER

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    """وابستگی FastAPI: یک نشست دیتابیس برای هر درخواست."""
    db = SessionLocal()
    try:
        if not IS_SQL_SERVER:
            db.execute(text("PRAGMA foreign_keys = ON"))
        yield db
    finally:
        db.close()
