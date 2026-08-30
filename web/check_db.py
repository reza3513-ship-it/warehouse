"""اسکریپت تست اتصال دیتابیس — قبل از اجرای اپ، سلامت اتصال را بررسی می‌کند.

طرز استفاده:
    1) فایل .env را کنار این اسکریپت بساز و DATABASE_URL را در آن تنظیم کن
       (نمونه در .env.example). برای SQL Server باید `pip install pyodbc` و
       ODBC Driver 18 نصب باشد.
    2) اجرا کن:   python check_db.py

خروجی: وضعیت اتصال، نوع دیتابیس و لیست جدول‌ها (یا پیام خطای فارسی + راهنما).
"""
from __future__ import annotations

import sys

from sqlalchemy import create_engine, inspect, text

from app.config import DATABASE_URL, IS_SQL_SERVER


def _hint(exc: Exception) -> str:
    msg = str(exc)
    low = msg.lower()
    if "can't open lib" in low or "odbc driver" in low:
        return ("درایور ODBC نصب نیست یا نسخه آن فرق دارد.\n"
                "   • ویندوز: «ODBC Driver 18 for SQL Server» را از مایکروسافت نصب کن.\n"
                "   • اگر نسخه دیگری داری، نام درایور را در connection string عوض کن، "
                "مثلاً: driver=ODBC+Driver+17+for+SQL+Server")
    if "login failed" in low or "login timeout" in low or "cannot open database" in low:
        return ("نام کاربری/رمز یا نام دیتابیس اشتباه است، یا دیتابیس ساخته نشده.\n"
                "   • اول یک دیتابیس خالی بساز (مثلاً: CREATE DATABASE warehouse;)\n"
                "   • یوزر/پسورد و نام سرور (و نام نمونه مثل \\SQLEXPRESS) را چک کن.")
    if "network-related" in low or "could not open a connection" in low or "timeout" in low:
        return ("به سرور دسترسی نیست. نشانی سرور/پورت، فایروال و روشن‌بودن سرویس SQL Server را چک کن.\n"
                "   • برای سرور محلی نام نمونه را درست بنویس: localhost\\SQLEXPRESS یا (localdb)\\MSSQLLocalDB\n"
                "   • اگر سرور روی کامپیوتر دیگری است، باید «TCP/IP» در SQL Server Configuration Manager فعال باشد و پورت 1433 باز باشد.")
    if "no module named" in low and "pyodbc" in low:
        return "پکیج pyodbc نصب نیست:  pip install pyodbc"
    return "برای جزئیات بیشتر متن خطا بالا را بررسی کن."


def main() -> int:
    masked = DATABASE_URL.split("@")[-1] if "@" in DATABASE_URL else DATABASE_URL
    print(f"🔌 در حال اتصال به: ...{masked}")
    print(f"📦 نوع دیتابیس: {'SQL Server' if IS_SQL_SERVER else 'SQLite'}")
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            version = conn.execute(text("SELECT @@VERSION" if IS_SQL_SERVER else "SELECT sqlite_version()")).scalar()
            tables = inspect(engine).get_table_names()
        print(f"✅ اتصال موفق!\n   نسخه: {str(version).splitlines()[0]}")
        if tables:
            print(f"🗂  جدول‌های موجود ({len(tables)}): {', '.join(sorted(tables))}")
        else:
            print("🗂  هنوز جدولی ساخته نشده — با اولین اجرای اپلیکیشن خودکار ساخته می‌شود (init_db).")
        print("\n🎉 همه‌چیز آماده است. حالا سرور را اجرا کن:  uvicorn app.main:app --reload")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"❌ اتصال برقرار نشد:\n   {exc}\n")
        print("💡 راهنما: " + _hint(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
