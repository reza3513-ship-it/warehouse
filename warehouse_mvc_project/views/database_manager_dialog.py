import sqlite3
import os
import shutil

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QListWidget, QMessageBox,
    QTableWidget, QTableWidgetItem, QFileDialog, QComboBox
)

from config.db_path import DB_PATH
from init_db import init_database, database_exists


class DatabaseManagerDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🛠️ مدیریت پیشرفته دیتابیس")
        self.resize(600, 500)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.env_selector = QComboBox()
        self.env_selector.addItems(["dev", "test", "prod"])
        self.env_selector.currentTextChanged.connect(self.change_env)
        layout.addWidget(QLabel("🌐 محیط فعال:"))
        layout.addWidget(self.env_selector)

        self.path_label = QLabel(f"📁 مسیر دیتابیس:\n{DB_PATH}")
        self.path_label.setWordWrap(True)
        layout.addWidget(self.path_label)

        self.table_list = QListWidget()
        self.table_list.itemClicked.connect(self.load_table_data)
        layout.addWidget(self.table_list)

        self.table_data = QTableWidget()
        layout.addWidget(self.table_data)

        btn_layout = QVBoxLayout()
        for text, handler in [
            ("🔄 بارگذاری جدول‌ها", self.load_tables),
            ("🧱 ساخت دیتابیس جدید", self.create_database),
            ("🛡️ بک‌آپ‌گیری", self.backup_database),
            ("🧹 ریست کامل دیتابیس", self.reset_database),
            ("📂 انتخاب مسیر سفارشی", self.select_custom_path)
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(handler)
            btn_layout.addWidget(btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)
        self.load_tables()

    def change_env(self, env):
        os.environ["WAREHOUSE_ENV"] = env
        from config.db_path import DB_PATH as updated_path
        global DB_PATH
        DB_PATH = updated_path
        self.path_label.setText(f"📁 مسیر دیتابیس:\n{DB_PATH}")
        self.load_tables()

    def load_tables(self):
        self.table_list.clear()
        self.table_data.clear()
        if not database_exists(DB_PATH):
            QMessageBox.warning(self, "هشدار", "دیتابیس وجود ندارد")
            return
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            for t in tables:
                self.table_list.addItem(t[0])
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری جدول‌ها:\n{e}")

    def load_table_data(self, item):
        table_name = item.text()
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            headers = [description[0] for description in cursor.description]
            self.table_data.setColumnCount(len(headers))
            self.table_data.setRowCount(len(rows))
            self.table_data.setHorizontalHeaderLabels(headers)
            for i, row in enumerate(rows):
                for j, value in enumerate(row):
                    self.table_data.setItem(i, j, QTableWidgetItem(str(value)))
            conn.close()
        except Exception as e:
            QMessageBox.critical(
                self, "خطا", f"خطا در بارگذاری داده‌های جدول:\n{e}")

    def create_database(self):
        init_database()
        QMessageBox.information(self, "موفق", "✅ دیتابیس ساخته شد")
        self.load_tables()

    def backup_database(self):
        if not database_exists(DB_PATH):
            QMessageBox.warning(self, "هشدار", "دیتابیس وجود ندارد")
            return
        try:
            timestamp = __import__(
                'datetime').datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"{DB_PATH}_backup_{timestamp}.sqlite"
            shutil.copy(DB_PATH, backup_path)
            QMessageBox.information(
                self, "بک‌آپ", f"✅ بک‌آپ گرفته شد:\n{backup_path}")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بک‌آپ‌گیری:\n{e}")

    def reset_database(self):
        if database_exists(DB_PATH):
            os.remove(DB_PATH)
        init_database()
        QMessageBox.information(self, "ریست", "✅ دیتابیس ریست شد")
        self.load_tables()

    def select_custom_path(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "انتخاب فایل دیتابیس", "", "SQLite Files (*.db *.sqlite)")
        if path:
            global DB_PATH
            DB_PATH = path
            self.path_label.setText(f"📁 مسیر دیتابیس:\n{DB_PATH}")
            self.load_tables()
