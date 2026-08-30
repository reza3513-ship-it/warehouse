"""تحویل کالا بین کاربران (همراه با خروج/بازگشت موجودی)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import DeliveryLog, User
from app.services import BusinessError, deliver_product, lookups
from app.templating import flash, render

router = APIRouter(prefix="/deliveries", tags=["deliveries"])


@router.get("")
def list_deliveries(request: Request, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    rows = db.scalars(select(DeliveryLog).order_by(DeliveryLog.created_at.desc()).limit(200)).all()
    ctx = lookups(db)
    return render(request, "deliveries/list.html", deliveries=rows, **ctx)


@router.post("")
def create_delivery(
    request: Request,
    product_id: int = Form(...),
    warehouse_id: int = Form(...),
    quantity: int = Form(...),
    delivered_by: int = Form(...),
    received_by: int = Form(...),
    action: str = Form("deliver"),
    ticket_number: str = Form(""),
    note: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        deliver_product(
            db, product_id, warehouse_id, quantity, delivered_by, received_by,
            action, ticket_number=ticket_number or None, note=note or None,
        )
        db.commit()
        flash(request, "✅ سند تحویل ثبت شد", "success")
    except BusinessError as e:
        db.rollback()
        flash(request, f"❌ {e}", "danger")
    return RedirectResponse("/deliveries", status_code=303)
