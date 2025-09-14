import sqlite3
from config.config import DB_PATH  # مسیر دیتابیس رو از تنظیمات بخون

class UnitModel:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.cursor = self.conn.cursor()

    def get_all_units(self):
        try:
            self.cursor.execute("SELECT id, name FROM units WHERE is_active = 1")
            rows = self.cursor.fetchall()
            return [{"id": row[0], "name": row[1]} for row in rows]
        except Exception as e:
            print(f"خطا در دریافت واحدها: {e}")
            return []

    def get_unit_name_by_id(self, unit_id):
        self.cursor.execute("SELECT name FROM units WHERE id = ?", (unit_id,))
        result = self.cursor.fetchone()
        return result[0] if result else "نامشخص"

    def close(self):
        self.conn.close()
