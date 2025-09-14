import sqlite3
import os

class DatabaseInitializer:
    def __init__(self, db_path="warehouse.db", schema_path="assets/schema.sql"):
        self.db_path = db_path
        self.schema_path = schema_path

    def check_and_create(self):
        is_new = not os.path.exists(self.db_path)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # فعال‌سازی کلیدهای خارجی
        cursor.execute("PRAGMA foreign_keys = ON")

        if is_new:
            print("📁 دیتابیس جدید ساخته شد. اجرای فایل SQL...")
            with open(self.schema_path, "r", encoding="utf-8") as f:
                sql_script = f.read()
                cursor.executescript(sql_script)
            print("✅ ساختار دیتابیس و داده‌های اولیه اعمال شد.")
        else:
            print("✅ دیتابیس موجود است. نیازی به ساخت مجدد نیست.")

        conn.commit()
        conn.close()
