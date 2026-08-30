from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security import verify_password
from app.templating import flash, render

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/login")
def login_form(request: Request):
    if request.session.get("user_id"):
        return RedirectResponse("/", status_code=303)
    return render(request, "auth/login.html", last_user=request.cookies.get("last_username", ""))


@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    remember: str | None = Form(None),
    db: Session = Depends(get_db),
):
    user = db.scalar(select(User).where(User.username == username.strip()))
    if not user or not verify_password(password, user.password_hash):
        flash(request, "❌ نام کاربری یا رمز عبور اشتباه است", "danger")
        return RedirectResponse("/auth/login", status_code=303)
    if not user.is_active:
        flash(request, "⛔ حساب کاربری شما غیرفعال است", "danger")
        return RedirectResponse("/auth/login", status_code=303)

    request.session["user_id"] = user.id
    request.session["user"] = {
        "id": user.id,
        "username": user.username,
        "full_name": user.full_name,
        "role": user.role,
    }
    resp = RedirectResponse("/", status_code=303)
    if remember:
        resp.set_cookie("last_username", user.username, max_age=60 * 60 * 24 * 30)
    else:
        resp.delete_cookie("last_username")
    flash(request, f"🎉 خوش آمدید {user.full_name} عزیز", "success")
    return resp


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/auth/login", status_code=303)
