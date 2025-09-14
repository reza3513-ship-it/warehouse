# controllers/product_manager.py

import sqlite3
import jdatetime
from config.config import DB_PATH

class ProductManager:
    def __init__(self, error_handler=None):
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.error_handler = error_handler
        
    def generate_product_id(self, category_id):
        year = jdatetime.date.today().year
        self.cursor.execute("SELECT prefix FROM categories WHERE id = ?", (category_id,))
        result = self.cursor.fetchone()
        prefix = result[0] if result and result[0] else "GEN"
        self.cursor.execute("SELECT COUNT(*) FROM products WHERE category_id = ?", (category_id,))
        count = self.cursor.fetchone()[0] + 1
        return f"{prefix}-{year}-{count:03}"

    def has_stock_or_log(self, product_id):
        self.cursor.execute("SELECT COUNT(*) FROM product_stock WHERE product_id = ?", (product_id,))
        stock_count = self.cursor.fetchone()[0]
        self.cursor.execute("SELECT COUNT(*) FROM product_log WHERE product_id = ?", (product_id,))
        log_count = self.cursor.fetchone()[0]
        return stock_count > 0 or log_count > 0

    def insert_product(self, product_data):
        try:
            product_id, name, brand, quantity, unit_id, serial, is_valuable, asset_tag, category_id = product_data
            asset_tag = asset_tag.strip() if is_valuable else "فاقد تگ اموال"
            with self.conn:
                self.cursor.execute("""
                    INSERT INTO products (
                        product_id, name, brand, quantity, unit_id,
                        serial_number, is_valuable, asset_tag, category_id, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """, (product_id, name, brand, quantity, unit_id,
                      serial, is_valuable, asset_tag, category_id))
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در ثبت کالا:\n{e}")

    def update_product(self, id, product_id, name, brand, quantity, unit_id,
                   serial, is_valuable, asset_tag, category_id):
        try:
            self.cursor.execute("SELECT product_id, name, category_id FROM products WHERE id = ?", (id,))
            result = self.cursor.fetchone()
            if not result:
                if self.error_handler:
                    self.error_handler("کالا یافت نشد")
                return

            old_product_id, old_name, old_category_id = result

            if self.has_stock_or_log(old_product_id):
                if product_id != old_product_id or name != old_name or category_id != old_category_id:
                    if self.error_handler:
                        self.error_handler("❌ تغییر شناسه، نام یا دسته‌بندی مجاز نیست: کالا دارای سابقه ورود/خروج است")
                    return
            else:
                # اگر دسته‌بندی تغییر کرده و سابقه ندارد، شناسه جدید تولید شود
                if category_id != old_category_id:
                    product_id = self.generate_product_id(category_id)

            asset_tag = asset_tag.strip() if is_valuable else "فاقد تگ اموال"
            with self.conn:
                self.cursor.execute("""
                    UPDATE products SET
                        product_id = ?, name = ?, brand = ?, quantity = ?, unit_id = ?,
                        serial_number = ?, is_valuable = ?, asset_tag = ?, category_id = ?
                    WHERE id = ?
                """, (product_id, name, brand, quantity, unit_id,
                    serial, is_valuable, asset_tag, category_id, id))
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در ویرایش کالا:\n{e}")


    def can_delete_product(self, product_id):
        self.cursor.execute("SELECT quantity FROM product_stock WHERE product_id = ?", (product_id,))
        stock = self.cursor.fetchone()
        if stock and stock[0] > 0:
            return False
        self.cursor.execute("SELECT COUNT(*) FROM product_log WHERE product_id = ?", (product_id,))
        log_count = self.cursor.fetchone()[0]
        return log_count == 0

    def delete_products(self, ids):
        undeletable = []
        deletable = []

        for id in ids:
            self.cursor.execute("SELECT product_id FROM products WHERE id = ?", (id,))
            result = self.cursor.fetchone()
            if not result:
                continue
            product_id = result[0]
            if self.can_delete_product(product_id):
                deletable.append(id)
            else:
                undeletable.append(product_id)

        if deletable:
            placeholders = ",".join("?" for _ in deletable)
            query = f"UPDATE products SET is_active = 0 WHERE id IN ({placeholders})"
            with self.conn:
                self.cursor.execute(query, deletable)

        return undeletable

    def get_all_products(self):
        self.cursor.execute("""
            SELECT 
                p.id, p.product_id, p.name, p.brand, p.quantity,
                u.name AS unit_name,
                p.serial_number,
                CASE WHEN p.is_valuable = 1 THEN 'ارزشمند' ELSE 'معمولی' END,
                c.name AS category_name,
                p.asset_tag
            FROM products p
            LEFT JOIN units u ON p.unit_id = u.id
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.is_active = 1
            ORDER BY p.id DESC
        """)
        return self.cursor.fetchall()

    def search_products(self, keyword):
        like = f"%{keyword}%"
        self.cursor.execute("""
            SELECT 
                p.id, p.product_id, p.name, p.brand, p.quantity,
                u.name AS unit_name,
                p.serial_number,
                CASE WHEN p.is_valuable = 1 THEN 'ارزشمند' ELSE 'معمولی' END,
                c.name AS category_name,
                p.asset_tag
            FROM products p
            LEFT JOIN units u ON p.unit_id = u.id
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.is_active = 1 AND (
                p.name LIKE ? OR p.brand LIKE ? OR
                p.serial_number LIKE ? OR p.asset_tag LIKE ? OR
                c.name LIKE ?
            )
            ORDER BY p.id DESC
        """, (like, like, like, like, like))
        return self.cursor.fetchall()

    def get_units(self):
        self.cursor.execute("SELECT id, name FROM units ORDER BY name")
        return self.cursor.fetchall()

    def get_categories(self):
        self.cursor.execute("SELECT id, name, prefix FROM categories ORDER BY name")
        return self.cursor.fetchall()

    def close(self):
        if self.conn:
            self.conn.close()

    def get_inactive_products(self):
        self.cursor.execute("""
            SELECT 
                p.id, p.product_id, p.name, p.brand, p.quantity,
                u.name AS unit_name,
                p.serial_number,
                CASE WHEN p.is_valuable = 1 THEN 'ارزشمند' ELSE 'معمولی' END,
                c.name AS category_name,
                p.asset_tag
            FROM products p
            LEFT JOIN units u ON p.unit_id = u.id
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.is_active = 0
            ORDER BY p.id DESC
        """)
        return self.cursor.fetchall()

    def reactivate_products(self, ids):
        if not ids:
            return

        placeholders = ",".join("?" for _ in ids)
        query = f"UPDATE products SET is_active = 1 WHERE id IN ({placeholders})"
        with self.conn:
            self.cursor.execute(query, ids)
    def get_user_ids(self):
        try:
            self.cursor.execute("SELECT id, full_name FROM users WHERE is_active = 1 ORDER BY full_name")
            return self.cursor.fetchall()  # [(1, 'محمدرضا جبروتی'), (2, 'علی رضایی'), ...]
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در دریافت لیست کاربران:\n{e}")
            return []
        
    

    def get_user_id_by_code(self, code):
        try:
            self.cursor.execute("SELECT id FROM users WHERE code = ?", (code,))
            result = self.cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در دریافت شناسه کاربر:\n{e}")
            return None

    def get_warehouse_names(self):
        try:
            self.cursor.execute("SELECT name FROM warehouses WHERE is_active = 1 ORDER BY name")
            return [row[0] for row in self.cursor.fetchall()]
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در دریافت نام انبارها:\n{e}")
            return []

    def get_warehouse_id_by_name(self, name):
        try:
            self.cursor.execute("SELECT id FROM warehouses WHERE name = ?", (name,))
            result = self.cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در دریافت شناسه انبار:\n{e}")
            return None

    def get_products_in_warehouse(self, warehouse_id):
        try:
            self.cursor.execute("""
                SELECT p.product_id, p.name, p.brand, s.quantity, p.asset_tag
                FROM product_stock s
                JOIN products p ON s.product_id = p.id
                WHERE s.warehouse_id = ? AND s.quantity > 0
                ORDER BY p.name
            """, (warehouse_id,))
            return self.cursor.fetchall()
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در دریافت کالاهای انبار:\n{e}")
            return []

    def search_products_in_warehouse(self, warehouse_id, keyword):
        try:
            keyword = f"%{keyword}%"
            self.cursor.execute("""
                SELECT p.product_id, p.name, p.brand, s.quantity, p.asset_tag
                FROM product_stock s
                JOIN products p ON s.product_id = p.id
                WHERE s.warehouse_id = ? AND s.quantity > 0
                AND (p.name LIKE ? OR p.asset_tag LIKE ?)
                ORDER BY p.name
            """, (warehouse_id, keyword, keyword))
            return self.cursor.fetchall()
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در جست‌وجوی کالا:\n{e}")
            return []

    def get_stock(self, product_id, warehouse_id):
        try:
            self.cursor.execute("""
                SELECT quantity FROM product_stock
                WHERE product_id = ? AND warehouse_id = ?
            """, (product_id, warehouse_id))
            result = self.cursor.fetchone()
            return result[0] if result else 0
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در دریافت موجودی:\n{e}")
            return 0

    def exit_product_full(self, product_id, warehouse_id, quantity, note, date, delivered_by, received_by, ticket_number):
        try:
            with self.conn:
                # ثبت خروج در لاگ
                self.cursor.execute("""
                    INSERT INTO product_log (
                        product_id, warehouse_id, quantity, note, log_date,
                        delivered_by, received_by, ticket_number, action_type
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'خروج')
                """, (
                    product_id, warehouse_id, quantity, note, date,
                    delivered_by, received_by, ticket_number
                ))

                # کاهش موجودی
                self.cursor.execute("""
                    UPDATE product_stock SET quantity = quantity - ?
                    WHERE product_id = ? AND warehouse_id = ?
                """, (quantity, product_id, warehouse_id))
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در ثبت خروج کالا:\n{e}")
            raise
    
    def get_user_code_by_id(self, user_id):
        try:
            self.cursor.execute("SELECT code FROM users WHERE id = ?", (user_id,))
            result = self.cursor.fetchone()
            return result[0] if result else ""
        except Exception as e:
            if self.error_handler:
                self.error_handler(f"خطا در دریافت کد کاربر:\n{e}")
            return ""
