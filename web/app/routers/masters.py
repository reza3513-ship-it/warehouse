"""مدیریت داده‌های پایه: دسته‌بندی، واحد شمارش، انبار."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, require_admin
from app.models import Category, Unit, User, Warehouse
from app.templating import flash, render

router = APIRouter(prefix="/masters", tags=["masters"])


# ---------- دسته‌بندی ----------
@router.get("/categories")
def categories(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(select(Category).order_by(Category.name)).all()
    return render(request, "masters/categories.html", categories=rows)


@router.post("/categories")
def create_category(
    request: Request,
    name: str = Form(...),
    prefix: str = Form(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
):
    try:
        db.add(Category(name=name.strip(), prefix=prefix.strip().upper()[:10]))
        db.commit()
        flash(request, "✅ دسته‌بندی ثبت شد", "success")
    except IntegrityError:
        db.rollback()
        flash(request, "❌ این نام دسته‌بندی تکراری است", "danger")
    return RedirectResponse("/masters/categories", status_code=303)


@router.post("/categories/{cat_id}/toggle")
def toggle_category(cat_id: int, request: Request, db: Session = Depends(get_db),
                    user: User = Depends(require_admin)):
    row = db.get(Category, cat_id)
    if row:
        row.is_active = not row.is_active
        db.commit()
    return RedirectResponse("/masters/categories", status_code=303)


# ---------- واحد ----------
@router.get("/units")
def units(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(select(Unit).order_by(Unit.name)).all()
    return render(request, "masters/units.html", units=rows)


@router.post("/units")
def create_unit(request: Request, name: str = Form(...), db: Session = Depends(get_db),
                user: User = Depends(require_admin)):
    try:
        db.add(Unit(name=name.strip()))
        db.commit()
        flash(request, "✅ واحد ثبت شد", "success")
    except IntegrityError:
        db.rollback()
        flash(request, "❌ این واحد تکراری است", "danger")
    return RedirectResponse("/masters/units", status_code=303)


@router.post("/units/{unit_id}/toggle")
def toggle_unit(unit_id: int, request: Request, db: Session = Depends(get_db),
                user: User = Depends(require_admin)):
    row = db.get(Unit, unit_id)
    if row:
        row.is_active = not row.is_active
        db.commit()
    return RedirectResponse("/masters/units", status_code=303)


# ---------- انبار ----------
@router.get("/warehouses")
def warehouses(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(select(Warehouse).order_by(Warehouse.name)).all()
    return render(request, "masters/warehouses.html", warehouses=rows)


@router.post("/warehouses")
def create_warehouse(request: Request, name: str = Form(...), location: str = Form(""),
                     db: Session = Depends(get_db), user: User = Depends(require_admin)):
    try:
        db.add(Warehouse(name=name.strip(), location=location.strip() or None))
        db.commit()
        flash(request, "✅ انبار ثبت شد", "success")
    except IntegrityError:
        db.rollback()
        flash(request, "❌ این نام انبار تکراری است", "danger")
    return RedirectResponse("/masters/warehouses", status_code=303)


@router.post("/warehouses/{wh_id}/toggle")
def toggle_warehouse(wh_id: int, request: Request, db: Session = Depends(get_db),
                     user: User = Depends(require_admin)):
    row = db.get(Warehouse, wh_id)
    if row:
        row.is_active = not row.is_active
        db.commit()
    return RedirectResponse("/masters/warehouses", status_code=303)
