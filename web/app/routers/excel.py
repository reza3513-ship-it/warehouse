"""ورود کالاها از فایل اکسل + دانلود قالب و خروجی اکسل موجودی."""
from __future__ import annotations

import io

from fastapi import APIRouter, Depends, File, Request, UploadFile
from fastapi.responses import RedirectResponse, StreamingResponse
from openpyxl import Workbook, load_workbook
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Category, Product, ProductStock, Unit, User, Warehouse
from app.services import BusinessError, apply_stock_movement, generate_product_code
from app.templating import flash, render

router = APIRouter(prefix="/excel", tags=["excel"])

HEADERS = ["نام کالا", "برند", "نام دسته‌بندی", "تعداد", "نام انبار", "واحد", "شماره سریال", "شماره سند"]


@router.get("/import")
def import_form(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return render(request, "excel/import.html")


@router.get("/template")
def template(user: User = Depends(get_current_user)):
    wb = Workbook()
    ws = wb.active
    ws.title = "کالاها"
    ws.append(HEADERS)
    ws.append(["لپ‌تاپ نمونه", "ASUS", "لپ‌تاپ", 2, "انبار مرکزی", "عدد", "SN-001", "REQ-001"])
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 20

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=warehouse_import_template.xlsx"},
    )


@router.post("/import")
async def import_excel(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    created, skipped, errors = 0, 0, []
    try:
        wb = load_workbook(io.BytesIO(await file.read()), data_only=True)
        ws = wb.active
        for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            name = (str(row[0]).strip() if row and row[0] else "")
            if not name:
                continue
            try:
                brand = str(row[1] or "").strip() or None
                category_name = str(row[2] or "").strip()
                quantity = int(row[3] or 0)
                warehouse_name = str(row[4] or "").strip()
                unit_name = str(row[5] or "").strip() if len(row) > 5 else ""
                serial = str(row[6] or "").strip() or None
                ticket = str(row[7] or "").strip() or None

                category = db.scalar(select(Category).where(Category.name == category_name))
                if not category:
                    raise BusinessError(f"دسته‌بندی «{category_name}» یافت نشد")
                warehouse = db.scalar(select(Warehouse).where(Warehouse.name == warehouse_name))
                if not warehouse:
                    raise BusinessError(f"انبار «{warehouse_name}» یافت نشد")
                unit = db.scalar(select(Unit).where(Unit.name == unit_name)) if unit_name else None

                product = Product(
                    code=generate_product_code(db, category.id),
                    name=name, brand=brand, category_id=category.id,
                    unit_id=unit.id if unit else None,
                    serial_number=serial,
                )
                db.add(product)
                db.flush()
                if quantity > 0:
                    apply_stock_movement(
                        db, product.id, warehouse.id, "entry", quantity, user.id,
                        note="ورود از فایل اکسل", ticket_number=ticket,
                    )
                created += 1
            except Exception as e:  # noqa: BLE001
                skipped += 1
                errors.append(f"ردیف {idx}: {e}")
        db.commit()
        flash(request, f"✅ {created} کالا از اکسل ثبت شد" +
              (f" — {skipped} ردیف رد شد" if skipped else ""),
              "success" if not errors else "warning")
        for err in errors[:10]:
            flash(request, err, "warning")
    except Exception as e:  # noqa: BLE001
        db.rollback()
        flash(request, f"❌ خطا در خواندن فایل اکسل: {e}", "danger")
    return RedirectResponse("/excel/import", status_code=303)


@router.get("/export/stock")
def export_stock(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    wb = Workbook()
    ws = wb.active
    ws.title = "موجودی انبار"
    ws.append(["کد کالا", "نام کالا", "برند", "دسته‌بندی", "انبار", "موجودی", "سریال", "تگ اموال"])
    rows = db.scalars(select(ProductStock).join(ProductStock.product).join(ProductStock.warehouse)).all()
    for s in rows:
        ws.append([
            s.product.code, s.product.name, s.product.brand or "",
            s.product.category.name if s.product.category else "",
            s.warehouse.name, s.quantity,
            s.product.serial_number or "", s.product.asset_tag or "",
        ])
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 22

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=warehouse_stock.xlsx"},
    )
