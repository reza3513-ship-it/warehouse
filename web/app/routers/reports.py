"""گزارش‌ها: آمار نموداری، لاگ‌های تراکنش، کالاهای کم‌موجودی."""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import DeliveryLog, ProductLog, User
from app.services import dashboard_stats, zero_stock_products
from app.templating import render

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/charts")
def charts(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stats = dashboard_stats(db)
    chart_data = {
        "days": stats["chart_days"],
        "entries": stats["chart_entries"],
        "exits": stats["chart_exits"],
        "category_labels": [row[0] for row in stats["by_category"]],
        "category_values": [int(row[1] or 0) for row in stats["by_category"]],
        "warehouse_labels": [row[0] for row in stats["by_warehouse"]],
        "warehouse_values": [int(row[1] or 0) for row in stats["by_warehouse"]],
    }
    return render(request, "reports/charts.html", chart_json=json.dumps(chart_data, ensure_ascii=False))


@router.get("/logs")
def logs(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(
        select(ProductLog).order_by(ProductLog.created_at.desc()).limit(500)
    ).all()
    return render(request, "reports/logs.html", logs=rows)


@router.get("/deliveries")
def delivery_report(request: Request, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    rows = db.scalars(select(DeliveryLog).order_by(DeliveryLog.created_at.desc())).all()
    return render(request, "reports/deliveries.html", deliveries=rows)


@router.get("/zero-stock")
def zero_stock(request: Request, db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    products = zero_stock_products(db)
    return render(request, "reports/zero_stock.html", products=products)
