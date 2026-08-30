"""ورود / خروج / بازگشت کالا به انبار + لیست لاگ‌ها و موجودی انبارها."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Product, ProductLog, ProductStock, User
from app.services import BusinessError, apply_stock_movement, lookups
from app.templating import flash, render

router = APIRouter(prefix="/stock", tags=["stock"])


@router.get("/movements")
def movements_form(request: Request, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    ctx = lookups(db)
    ctx["products"] = db.scalars(
        select(Product).where(Product.is_active == True).order_by(Product.name)  # noqa: E712
    ).all()
    logs = db.scalars(select(ProductLog).order_by(ProductLog.created_at.desc()).limit(100)).all()
    return render(request, "stock/movements.html", logs=logs, **ctx)


@router.post("/movements")
def create_movement(
    request: Request,
    product_id: int = Form(...),
    warehouse_id: int = Form(...),
    action_type: str = Form(...),
    quantity: int = Form(...),
    ticket_number: str = Form(""),
    note: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        log = apply_stock_movement(
            db, product_id, warehouse_id, action_type, quantity, user.id,
            note=note, ticket_number=ticket_number or None,
        )
        db.commit()
        labels = {"entry": "ورود", "exit": "خروج", "return": "بازگشت"}
        flash(request, f"✅ {labels.get(action_type, action_type)} {quantity} عدد ثبت شد "
                       f"(موجودی: {log.quantity_before} ← {log.quantity_after})", "success")
    except BusinessError as e:
        db.rollback()
        flash(request, f"❌ {e}", "danger")
    return RedirectResponse("/stock/movements", status_code=303)


@router.get("/levels")
def levels(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(
        select(ProductStock)
        .join(ProductStock.product)
        .join(ProductStock.warehouse)
        .order_by(ProductStock.warehouse_id, ProductStock.product_id)
    ).all()
    return render(request, "stock/levels.html", rows=rows)
