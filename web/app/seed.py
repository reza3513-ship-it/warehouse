"""ساخت جدول‌ها و داده اولیه (کاربر admin + دسته/واحد/انبار نمونه)."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine
from app.models import Category, Unit, User, Warehouse
from app.security import hash_password


def init_db(db: Session | None = None) -> None:
    Base.metadata.create_all(bind=engine)
    own_session = db is None
    if own_session:
        from app.database import SessionLocal
        db = SessionLocal()
    try:
        if not db.scalar(select(User).where(User.username == "admin")):
            db.add(User(
                username="admin",
                full_name="مدیر سیستم",
                email="admin@example.com",
                password_hash=hash_password("admin123"),
                role="admin",
            ))

        seed_data = [
            (Category, [("لپ‌تاپ", "LAP"), ("مانیتور", "MON"), ("موس و کیبورد", "PER"),
                        ("هارد اکسترنال", "HDD"), ("کارت شبکه", "NIC")],
             lambda name, prefix: Category(name=name, prefix=prefix)),
            (Unit, [("عدد",), ("بسته",), ("جفت",), ("کیلوگرم",)],
             lambda name: Unit(name=name)),
            (Warehouse, [("انبار مرکزی", "تهران"), ("انبار پشتیبان", "اصفهان")],
             lambda name, location: Warehouse(name=name, location=location)),
        ]
        for model, rows, factory in seed_data:
            for row in rows:
                name = row[0]
                exists = db.scalar(select(model).where(model.name == name))
                if not exists:
                    db.add(factory(*row))
        db.commit()
    finally:
        if own_session:
            db.close()
