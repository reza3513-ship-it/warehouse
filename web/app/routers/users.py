"""مدیریت کاربران — فقط مدیر سیستم."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin
from app.models import User
from app.security import hash_password
from app.templating import flash, render

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
def list_users(request: Request, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    rows = db.scalars(select(User).order_by(User.id)).all()
    return render(request, "users/list.html", users=rows)


@router.post("")
def create_user(
    request: Request,
    username: str = Form(...),
    full_name: str = Form(...),
    email: str = Form(""),
    password: str = Form(...),
    role: str = Form("operator"),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if len(password) < 4:
        flash(request, "❌ رمز عبور باید حداقل ۴ کاراکتر باشد", "danger")
        return RedirectResponse("/users", status_code=303)
    try:
        db.add(User(
            username=username.strip(),
            full_name=full_name.strip(),
            email=email.strip() or None,
            password_hash=hash_password(password),
            role="admin" if role == "admin" else "operator",
        ))
        db.commit()
        flash(request, "✅ کاربر ساخته شد", "success")
    except IntegrityError:
        db.rollback()
        flash(request, "❌ این نام کاربری قبلاً ثبت شده است", "danger")
    return RedirectResponse("/users", status_code=303)


@router.post("/{user_id}/toggle")
def toggle_user(user_id: int, request: Request, db: Session = Depends(get_db),
                admin: User = Depends(require_admin)):
    user = db.get(User, user_id)
    if user:
        if user.id == admin.id:
            flash(request, "⛔ نمی‌توانید حساب خودتان را غیرفعال کنید", "warning")
        else:
            user.is_active = not user.is_active
            db.commit()
            flash(request, "✅ وضعیت کاربر تغییر کرد", "info")
    return RedirectResponse("/users", status_code=303)


@router.post("/{user_id}/reset-password")
def reset_password(user_id: int, request: Request, new_password: str = Form(...),
                   db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.get(User, user_id)
    if user:
        if len(new_password) < 4:
            flash(request, "❌ رمز عبور باید حداقل ۴ کاراکتر باشد", "danger")
        else:
            user.password_hash = hash_password(new_password)
            db.commit()
            flash(request, "🔑 رمز عبور بازنشانی شد", "success")
    return RedirectResponse("/users", status_code=303)
