import sqlite3
from config.config import DB_PATH

class ProductManager:
    def __init__(self):
        self.db_path = DB_PATH

    def get_all_products(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.id, p.name, p.brand, p.quantity, p.price, p.description,
                   c.name AS category, w.name AS warehouse
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN warehouses w ON p.warehouse_id = w.id
        """)
        products = cursor.fetchall()
        conn.close()
        return products

    def insert_product(self, name, brand, quantity, price, description, category_id, warehouse_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO products (name, brand, quantity, price, description, category_id, warehouse_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, brand, quantity, price, description, category_id, warehouse_id))
        conn.commit()
        conn.close()

    def update_product(self, product_id, name, brand, quantity, price, description, category_id, warehouse_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE products
            SET name = ?, brand = ?, quantity = ?, price = ?, description = ?, category_id = ?, warehouse_id = ?
            WHERE id = ?
        """, (name, brand, quantity, price, description, category_id, warehouse_id, product_id))
        conn.commit()
        conn.close()

    def delete_products(self, product_ids):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.executemany("DELETE FROM products WHERE id = ?", [(pid,) for pid in product_ids])
        conn.commit()
        conn.close()

    def get_categories(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM categories")
        categories = cursor.fetchall()
        conn.close()
        return categories

    def get_warehouses(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM warehouses")
        warehouses = cursor.fetchall()
        conn.close()
        return warehouses
