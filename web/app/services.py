"""منطق کسب‌وکار: تولید کد کالا، ثبت ورود/خروج به‌صورت تراکنش اتمیک، آمار و گزارش‌ها."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Category, DeliveryLog, Product, ProductLog, ProductStock, Unit, User, Warehouse,
)

try:
    import jdatetime
    _YEAR = lambda: jdatetime.date.today().year  # noqa: E731
except Exception:  # pragma: no cover
    _YEAR = lambda: datetime.today().year  # noqa: E731


class BusinessError(Exception):
    """خطای قابل‌نمایش به کاربر."""


# ---------- کالا ----------

def generate_product_code(db: Session, category_id: int) -> str:
    """الگوی قدیمی: PREFIX-YYYY-NNN (سال شمسی، شمارنده سریال در هر دسته)."""
    category = db.get(Category, category_id)
    prefix = category.prefix if category else "GEN"
    count = db.scalar(select(func.count(Product.id)).where(Product.category_id == category_id)) or 0
    return f"{prefix}-{_YEAR()}-{count + 1:03d}"


def get_stock(db: Session, product_id: int, warehouse_id: int) -> ProductStock | None:
    return db.scalar(
        select(ProductStock).where(
            ProductStock.product_id == product_id,
            ProductStock.warehouse_id == warehouse_id,
        )
    )


def has_stock_or_logs(db: Session, product_id: int) -> bool:
    has_stock = db.scalar(
        select(func.count(ProductStock.id)).where(
            ProductStock.product_id == product_id, ProductStock.quantity > 0
        )
    )
    has_log = db.scalar(
        select(func.count(ProductLog.id)).where(ProductLog.product_id == product_id)
    )
    return bool(has_stock or has_log)


def apply_stock_movement(
    db: Session,
    product_id: int,
    warehouse_id: int,
    action_type: str,   # entry | exit | return
    quantity: int,
    user_id: int | None,
    note: str = "",
    ticket_number: str | None = None,
) -> ProductLog:
    """ثبت ورود/خروج/بازگشت به همراه به‌روزرسانی موجودی — همه در یک تراکنش."""
    if action_type not in ("entry", "exit", "return"):
        raise BusinessError("نوع عملیات نامعتبر است")
    if quantity <= 0:
        raise BusinessError("تعداد باید بزرگ‌تر از صفر باشد")

    product = db.get(Product, product_id)
    if not product:
        raise BusinessError("کالا یافت نشد")
    if not db.get(Warehouse, warehouse_id):
        raise BusinessError("انبار یافت نشد")

    row = get_stock(db, product_id, warehouse_id)
    before = row.quantity if row else 0

    if action_type == "entry":
        after = before + quantity
    elif action_type == "return":
        after = before + quantity        # بازگشت کالا به انبار
    else:  # exit
        if quantity > before:
            raise BusinessError(f"موجودی کافی نیست (موجودی فعلی این انبار: {before})")
        after = before - quantity

    if row:
        row.quantity = after
        row.updated_at = datetime.utcnow()
    else:
        row = ProductStock(product_id=product_id, warehouse_id=warehouse_id, quantity=after)
        db.add(row)

    log = ProductLog(
        product_id=product_id,
        warehouse_id=warehouse_id,
        action_type=action_type,
        quantity_before=before,
        quantity_after=after,
        quantity=quantity,
        note=note or None,
        ticket_number=ticket_number or None,
        user_id=user_id,
    )
    db.add(log)
    return log


# ---------- تحویل کالا بین کاربران ----------

def deliver_product(
    db: Session,
    product_id: int,
    warehouse_id: int,
    quantity: int,
    delivered_by: int,
    received_by: int,
    action: str,          # deliver | return
    ticket_number: str | None = None,
    note: str | None = None,
) -> DeliveryLog:
    if quantity <= 0:
        raise BusinessError("تعداد باید بزرگ‌تر از صفر باشد")
    if delivered_by == received_by:
        raise BusinessError("تحویل‌دهنده و تحویل‌گیرنده نمی‌توانند یک نفر باشند")

    # تحویل = خروج از انبار، بازگشت = ورود به انبار
    apply_stock_movement(
        db,
        product_id=product_id,
        warehouse_id=warehouse_id,
        action_type="exit" if action == "deliver" else "return",
        quantity=quantity,
        user_id=delivered_by,
        note=note or f"{'تحویل' if action == 'deliver' else 'بازگشت'} کالا بین کاربران",
        ticket_number=ticket_number,
    )
    record = DeliveryLog(
        product_id=product_id,
        warehouse_id=warehouse_id,
        quantity=quantity,
        action=action,
        delivered_by=delivered_by,
        received_by=received_by,
        ticket_number=ticket_number,
        note=note,
    )
    db.add(record)
    return record


# ---------- آمار داشبورد و گزارش‌ها ----------

def dashboard_stats(db: Session) -> dict:
    active_products = db.scalar(select(func.count(Product.id)).where(Product.is_active == True))  # noqa: E712
    active_users = db.scalar(select(func.count(User.id)).where(User.is_active == True))  # noqa: E712
    warehouses = db.scalar(select(func.count(Warehouse.id)).where(Warehouse.is_active == True))  # noqa: E712
    total_stock = db.scalar(
        select(func.coalesce(func.sum(ProductStock.quantity), 0)).join(Product).where(Product.is_active == True)  # noqa: E712
    )
    deliveries = db.scalar(select(func.count(DeliveryLog.id)))

    by_category = db.execute(
        select(Category.name, func.coalesce(func.sum(ProductStock.quantity), 0))
        .join(Product, Product.category_id == Category.id, isouter=True)
        .join(ProductStock, ProductStock.product_id == Product.id, isouter=True)
        .where(Product.is_active == True)  # noqa: E712
        .group_by(Category.name)
        .order_by(Category.name)
    ).all()

    by_warehouse = db.execute(
        select(Warehouse.name, func.coalesce(func.sum(ProductStock.quantity), 0))
        .join(ProductStock, ProductStock.warehouse_id == Warehouse.id, isouter=True)
        .join(Product, Product.id == ProductStock.product_id, isouter=True)
        .where(Product.is_active == True)  # noqa: E712
        .group_by(Warehouse.name)
    ).all()

    # سری ۱۴ روز اخیر — تجمیع در پایتون تا هم روی SQLite و هم SQL Server یکسان کار کند
    since = datetime.utcnow() - timedelta(days=13)
    logs = db.scalars(select(ProductLog).where(ProductLog.created_at >= since)).all()
    per_day_entry: Counter = Counter()
    per_day_exit: Counter = Counter()
    for log in logs:
        day = log.created_at.date().isoformat()
        if log.action_type in ("entry", "return"):
            per_day_entry[day] += log.quantity
        else:
            per_day_exit[day] += log.quantity
    days, entries, exits = [], [], []
    for i in range(14):
        day = (datetime.utcnow() - timedelta(days=13 - i)).date().isoformat()
        days.append(day)
        entries.append(per_day_entry.get(day, 0))
        exits.append(per_day_exit.get(day, 0))

    recent = db.scalars(
        select(ProductLog).order_by(ProductLog.created_at.desc()).limit(10)
    ).all()

    return {
        "products": active_products,
        "users": active_users,
        "warehouses": warehouses,
        "total_stock": total_stock,
        "deliveries": deliveries,
        "by_category": by_category,
        "by_warehouse": by_warehouse,
        "chart_days": days,
        "chart_entries": entries,
        "chart_exits": exits,
        "recent_logs": recent,
    }


def zero_stock_products(db: Session):
    """کالاهای فعال با مجموع موجودی صفر در همه انبارها."""
    products = db.scalars(
        select(Product).where(Product.is_active == True).order_by(Product.name)  # noqa: E712
    ).all()
    return [p for p in products if p.total_quantity == 0]


def lookups(db: Session) -> dict:
    """لیست‌های کمکی فرم‌ها."""
    return {
        "categories": db.scalars(select(Category).where(Category.is_active == True).order_by(Category.name)).all(),  # noqa: E712
        "units": db.scalars(select(Unit).where(Unit.is_active == True).order_by(Unit.name)).all(),  # noqa: E712
        "warehouses": db.scalars(select(Warehouse).where(Warehouse.is_active == True).order_by(Warehouse.name)).all(),  # noqa: E712
        "users": db.scalars(select(User).where(User.is_active == True).order_by(User.full_name)).all(),  # noqa: E712
    }
