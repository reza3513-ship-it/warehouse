from PyQt5.QtWidgets import QMessageBox
import sqlite3
from config.config import DB_PATH, SCHEMA_PATH

def initialize_database(parent=None):
    if not DB_PATH.exists():
        try:
            conn = sqlite3.connect(DB_PATH)
            with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
                sql_script = f.read()
            conn.executescript(sql_script)
            conn.close()

            QMessageBox.information(
                parent,
                "📦 ساخت دیتابیس",
                "✅ دیتابیس با موفقیت ساخته شد\nمرسی که صبور بودی 💙"
            )
        except Exception as e:
            QMessageBox.critical(
                parent,
                "❌ خطا",
                f"خطا در ساخت دیتابیس:\n{e}"
            )
            raise
    # else:
    #     QMessageBox.information(
    #         parent,
    #         "✅ بررسی دیتابیس",
    #         "دیتابیس از قبل وجود دارد\nمرسی که چک کردی 💙"
    #     )
