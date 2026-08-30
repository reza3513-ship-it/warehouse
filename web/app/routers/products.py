from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Product, User
from app.services import (
    BusinessError, apply_stock_movement, generate_product_code, has_stock_or_logs, lookups,
)
from app.templating import flash, render

router = APIRouter(prefix="/products", tags=["products"])


@router.get("")
def list_products(
    request: Request,
    q: str = "",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = select(Product).where(Product.is_active == True)  # noqa: E712
    if q.strip():
        like = f"%{q.strip()}%"
        stmt = stmt.where(or_(
            Product.name.like(like), Product.brand.like(like),
            Product.code.like(like), Product.serial_number.like(like),
            Product.asset_tag.like(like),
        ))
    products = db.scalars(stmt.order_by(Product.id.desc())).all()
    return render(request, "products/list.html", products=products, q=q)


@router.get("/create")
def create_form(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    ctx = lookups(db)
    return render(request, "products/form.html", product=None, form=None, **ctx)


@router.post("")
def create_product(
    request: Request,
    name: str = Form(...),
    brand: str = Form(""),
    category_id: int = Form(...),
    unit_id: int | None = Form(None),
    serial_number: str = Form(""),
    is_valuable: str | None = Form(None),
    asset_tag: str = Form(""),
    financial_tag: str = Form(""),
    quantity: int = Form(0),
    warehouse_id: int | None = Form(None),
    ticket_number: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    form = dict(name=name, brand=brand, category_id=category_id, unit_id=unit_id,
                serial_number=serial_number, is_valuable=bool(is_valuable),
                asset_tag=asset_tag, financial_tag=financial_tag,
                quantity=quantity, warehouse_id=warehouse_id, ticket_number=ticket_number)
    try:
        code = generate_product_code(db, category_id)
        product = Product(
            code=code,
            name=name.strip(),
            brand=brand.strip() or None,
            category_id=category_id,
            unit_id=unit_id,
            serial_number=serial_number.strip() or None,
            is_valuable=bool(is_valuable),
            asset_tag=(asset_tag.strip() if is_valuable else "فاقد تگ اموال"),
            financial_tag=financial_tag.strip(),
        )
        db.add(product)
        db.flush()
        if quantity and quantity > 0:
            if not warehouse_id:
                raise BusinessError("برای موجودی اولیه، انبار را انتخاب کنید")
            apply_stock_movement(
                db, product.id, warehouse_id, "entry", quantity, user.id,
                note="موجودی اولیه هنگام ثبت کالا", ticket_number=ticket_number or None,
            )
        db.commit()
        flash(request, f"✅ کالا «{product.name}» با کد {product.code} ثبت شد", "success")
    except BusinessError as e:
        db.rollback()
        flash(request, f"❌ {e}", "danger")
        ctx = lookups(db)
        return render(request, "products/form.html", product=None, form=form, **ctx)
    return RedirectResponse("/products", status_code=303)


@router.get("/{product_id}/edit")
def edit_form(product_id: int, request: Request, db: Session = Depends(get_db),
              user: User = Depends(get_current_user)):
    product = db.get(Product, product_id)
    if not product or not product.is_active:
        flash(request, "کالا یافت نشد", "warning")
        return RedirectResponse("/products", status_code=303)
    ctx = lookups(db)
    locked = has_stock_or_logs(db, product.id)
    return render(request, "products/form.html", product=product, form=None, locked=locked, **ctx)


@router.post("/{product_id}")
def update_product(
    product_id: int,
    request: Request,
    name: str = Form(...),
    brand: str = Form(""),
    category_id: int = Form(...),
    unit_id: int | None = Form(None),
    serial_number: str = Form(""),
    is_valuable: str | None = Form(None),
    asset_tag: str = Form(""),
    financial_tag: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    product = db.get(Product, product_id)
    if not product:
        flash(request, "کالا یافت نشد", "warning")
        return RedirectResponse("/products", status_code=303)
    try:
        if has_stock_or_logs(db, product.id):
            # کالای دارای سابقه: کد/نام/دسته ثابت می‌ماند
            if name.strip() != product.name or category_id != product.category_id:
                raise BusinessError("تغییر نام یا دسته‌بندی کالایی که سابقه ورود/خروج دارد مجاز نیست")
        else:
            product.name = name.strip()
            product.category_id = category_id
            if category_id != product.category_id:
                product.code = generate_product_code(db, category_id)

        product.brand = brand.strip() or None
        product.unit_id = unit_id
        product.serial_number = serial_number.strip() or None
        product.is_valuable = bool(is_valuable)
        product.asset_tag = asset_tag.strip() if is_valuable else "فاقد تگ اموال"
        product.financial_tag = financial_tag.strip()
        db.commit()
        flash(request, "✅ تغییرات ذخیره شد", "success")
    except BusinessError as e:
        db.rollback()
        flash(request, f"❌ {e}", "danger")
    return RedirectResponse(f"/products/{product_id}/edit", status_code=303)


@router.post("/{product_id}/deactivate")
def deactivate(product_id: int, request: Request, db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    product = db.get(Product, product_id)
    if product:
        product.is_active = False
        db.commit()
        flash(request, f"♻️ کالا «{product.name}» غیرفعال شد", "info")
    return RedirectResponse("/products", status_code=303)


@router.get("/inactive")
def inactive_list(request: Request, db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    products = db.scalars(
        select(Product).where(Product.is_active == False).order_by(Product.id.desc())  # noqa: E712
    ).all()
    return render(request, "products/inactive.html", products=products)


@router.post("/{product_id}/reactivate")
def reactivate(product_id: int, request: Request, db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    product = db.get(Product, product_id)
    if product:
        product.is_active = True
        db.commit()
        flash(request, f"✅ کالا «{product.name}» بازیابی شد", "success")
    return RedirectResponse("/products/inactive", status_code=303)
