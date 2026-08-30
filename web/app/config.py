from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# اتصال دیتابیس: متغیر محیطی DATABASE_URL در صورت وجود، وگرنه SQLite کنار پروژه
DEFAULT_SQLITE_URL = f"sqlite:///{BASE_DIR / 'warehouse_web.db'}"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_SQLITE_URL)

IS_SQL_SERVER = DATABASE_URL.startswith("mssql")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me-in-production")
SESSION_COOKIE = "warehouse_session"
