"""مدل‌های SQLAlchemy — یک اسکیمای واحد که روی SQLite و SQL Server کار می‌کند.

نگاشت از پروژه قدیمی:
  categories  -> دسته‌بندی کالا (prefix برای کد کالا)
  units       -> واحد شمارش
  warehouses  -> انبارها
  products    -> کالاها (حذف نرم با is_active)
  stock       -> موجودی کالا در هر انبار  (جایگزین product_stock)
  product_logs-> لاگ ورود/خروج           (جایگزین product_log، یکپارچه)
  users       -> کاربران با رمز هش‌شده
  deliveries  -> لاگ تحویل بین کاربران    (جایگزین delivery_log)
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, Text,
    func, text as sql_text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    prefix: Mapped[str] = mapped_column(String(10), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sql_text("1"))

    products: Mapped[list["Product"]] = relationship(back_populates="category")


class Unit(Base):
    __tablename__ = "units"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sql_text("1"))

    products: Mapped[list["Product"]] = relationship(back_populates="unit")


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    location: Mapped[str | None] = mapped_column(String(200))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sql_text("1"))

    stock_rows: Mapped[list["ProductStock"]] = relationship(back_populates="warehouse")


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(30), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    brand: Mapped[str | None] = mapped_column(String(100))
    unit_id: Mapped[int | None] = mapped_column(ForeignKey("units.id"))
    serial_number: Mapped[str | None] = mapped_column(String(100))
    is_valuable: Mapped[bool] = mapped_column(Boolean, default=False, server_default=sql_text("0"))
    asset_tag: Mapped[str] = mapped_column(String(50), default="", server_default="")
    financial_tag: Mapped[str] = mapped_column(String(50), default="", server_default="")
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sql_text("1"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    category: Mapped["Category | None"] = relationship(back_populates="products")
    unit: Mapped["Unit | None"] = relationship(back_populates="products")
    stock_rows: Mapped[list["ProductStock"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
    logs: Mapped[list["ProductLog"]] = relationship(back_populates="product")

    @property
    def total_quantity(self) -> int:
        return sum(row.quantity for row in self.stock_rows)


class ProductStock(Base):
    __tablename__ = "stock"
    __table_args__ = (
        CheckConstraint("quantity >= 0", name="ck_stock_quantity_nonnegative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), index=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    product: Mapped["Product"] = relationship(back_populates="stock_rows")
    warehouse: Mapped["Warehouse"] = relationship(back_populates="stock_rows")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str | None] = mapped_column(String(150))
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="operator", server_default="operator")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sql_text("1"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ProductLog(Base):
    __tablename__ = "product_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), index=True)
    action_type: Mapped[str] = mapped_column(String(10))  # entry | exit | return
    quantity_before: Mapped[int] = mapped_column(Integer, default=0)
    quantity_after: Mapped[int] = mapped_column(Integer, default=0)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    note: Mapped[str | None] = mapped_column(Text)
    ticket_number: Mapped[str | None] = mapped_column(String(50), index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)

    product: Mapped["Product"] = relationship(back_populates="logs")
    warehouse: Mapped["Warehouse"] = relationship()
    user: Mapped["User | None"] = relationship()

    ACTION_LABELS = {"entry": "ورود", "exit": "خروج", "return": "بازگشت"}

    @property
    def action_label(self) -> str:
        return self.ACTION_LABELS.get(self.action_type, self.action_type)


class DeliveryLog(Base):
    __tablename__ = "deliveries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"))
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(String(20), default="deliver")  # deliver | return
    delivered_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    received_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    ticket_number: Mapped[str | None] = mapped_column(String(50))
    note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)

    product: Mapped["Product"] = relationship()
    warehouse: Mapped["Warehouse"] = relationship()
    deliverer: Mapped["User"] = relationship(foreign_keys=[delivered_by])
    receiver: Mapped["User"] = relationship(foreign_keys=[received_by])

    @property
    def action_label(self) -> str:
        return "تحویل" if self.action == "deliver" else "بازگشت"
