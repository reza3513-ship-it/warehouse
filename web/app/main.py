from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import BASE_DIR, SECRET_KEY, SESSION_COOKIE
from app.seed import init_db
from app.templating import render
from app.routers import (
    auth, dashboard, products, masters, stock, deliveries, users, reports, excel,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ساخت جدول‌ها + داده اولیه روی هر دیتابیسی که در DATABASE_URL تنظیم شده باشد
    init_db()
    yield


app = FastAPI(title="سیستم مدیریت انبار (وب)", lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie=SESSION_COOKIE,
    same_site="lax",
    https_only=False,
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(products.router)
app.include_router(masters.router)
app.include_router(stock.router)
app.include_router(deliveries.router)
app.include_router(users.router)
app.include_router(reports.router)
app.include_router(excel.router)


@app.exception_handler(403)
async def forbidden_handler(request: Request, exc):
    return render(request, "error.html", code=403,
                  title="دسترسی غیرمجاز",
                  message="شما اجازه دسترسی به این بخش را ندارید.",
                  status_code=403)


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return render(request, "error.html", code=404,
                  title="صفحه پیدا نشد",
                  message="آدرس موردنظر وجود ندارد.",
                  status_code=404)
