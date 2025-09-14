import os

BASE_DIR = "warehouse_mvc_project"

folders = [
    "data",
    "config",
    "models",
    "controllers",
    "views",
    "tools"
]

files = {
    "main.py": """from PyQt5.QtWidgets import QApplication
from views.products_dialog import ProductsDialog
import sys

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ProductsDialog()
    window.show()
    sys.exit(app.exec_())
""",

    "config/db_connector.py": """import sqlite3, json, os

CONFIG_PATH = os.path.join("data", "db_config.json")

class UniversalDBConnector:
    def __init__(self):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            config = json.load(f)
        self.conn = sqlite3.connect(config["path"])
        self.cursor = self.conn.cursor()

    def execute(self, query, params=None):
        self.cursor.execute(query, params or ())
        self.conn.commit()

    def fetchall(self):
        return self.cursor.fetchall()

    def fetchone(self):
        return self.cursor.fetchone()

    def close(self):
        self.conn.close()
""",

    "data/db_config.json": """{
  "type": "SQLite",
  "path": "data/warehouse.db"
}
""",

    "models/product_model.py": """from config.db_connector import UniversalDBConnector

class ProductModel:
    def __init__(self):
        self.db = UniversalDBConnector()

    def fetch_all(self):
        self.db.execute("SELECT * FROM products")
        return self.db.fetchall()
""",

    "controllers/product_manager.py": """from models.product_model import ProductModel

class ProductManager:
    def __init__(self):
        self.model = ProductModel()

    def get_all_products(self):
        return self.model.fetch_all()
""",

    "views/products_dialog.py": """from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem
from controllers.product_manager import ProductManager

class ProductsDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📦 لیست کالاها")
        self.controller = ProductManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "نام", "برند", "موجودی", "قیمت"])
        layout.addWidget(self.table)
        self.setLayout(layout)
        self.load_products()

    def load_products(self):
        products = self.controller.get_all_products()
        self.table.setRowCount(len(products))
        for i, p in enumerate(products):
            self.table.setItem(i, 0, QTableWidgetItem(str(p[0])))
            self.table.setItem(i, 1, QTableWidgetItem(p[1]))
            self.table.setItem(i, 2, QTableWidgetItem(p[2]))
            self.table.setItem(i, 3, QTableWidgetItem(str(p[3])))
            self.table.setItem(i, 4, QTableWidgetItem(str(p[4])))
"""
}

# ساخت پوشه‌ها
for folder in folders:
    os.makedirs(os.path.join(BASE_DIR, folder), exist_ok=True)

# ساخت فایل‌ها
for path, content in files.items():
    full_path = os.path.join(BASE_DIR, path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)

print("✅ ساختار پروژه با موفقیت ساخته شد")
