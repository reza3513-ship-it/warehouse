from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# بارگذاری متغیرهای محیطی از فایل web/.env (در صورت وجود) — این فایل داخل Git نمی‌رود
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR.parent / ".env")
except ImportError:  # python-dotenv نصب نبود؛ از متغیرهای محیطی سیستم استفاده می‌شود
    pass

# اتصال دیتابیس: متغیر محیطی DATABASE_URL در صورت وجود، وگرنه SQLite کنار پروژه
DEFAULT_SQLITE_URL = f"sqlite:///{BASE_DIR / 'warehouse_web.db'}"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_SQLITE_URL)

IS_SQL_SERVER = DATABASE_URL.startswith("mssql")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me-in-production")
SESSION_COOKIE = "warehouse_session"
