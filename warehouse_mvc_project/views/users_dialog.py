from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHBoxLayout, QMessageBox
)
import sqlite3
import hashlib
from config.config import DB_PATH

class UsersDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("👤 مدیریت کاربران")
        self.setFixedSize(600, 450)
        self.db_path = DB_PATH

        layout = QVBoxLayout()
        self.setLayout(layout)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["شناسه", "نام کامل", "ایمیل", "رمز عبور"])
        layout.addWidget(self.table)

        form_layout = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("نام کامل")
        form_layout.addWidget(self.name_input)

        self.user_id_input = QLineEdit()
        self.user_id_input.setPlaceholderText("نام کاربری")
        form_layout.addWidget(self.user_id_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("ایمیل")
        form_layout.addWidget(self.email_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("رمز عبور")
        form_layout.addWidget(self.password_input)

        layout.addLayout(form_layout)

        add_btn = QPushButton("➕ افزودن کاربر")
        add_btn.clicked.connect(self.add_user)
        layout.addWidget(add_btn)

        self.load_users()

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def load_users(self):
        self.table.setRowCount(0)
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT user_id, name, email, password FROM users")
            rows = cursor.fetchall()
            conn.close()

            for row_idx, row_data in enumerate(rows):
                self.table.insertRow(row_idx)
                for col_idx, value in enumerate(row_data):
                    self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"❌ خطا در بارگذاری کاربران:\n{e}")

    def add_user(self):
        name = self.name_input.text().strip()
        user_id = self.user_id_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()

        if not name or not user_id or not email or not password:
            QMessageBox.warning(self, "خطا", "❌ لطفاً همه فیلدها را پر کنید")
            return

        hashed = self.hash_password(password)

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # بررسی تکراری نبودن نام کاربری
            cursor.execute("SELECT id FROM users WHERE user_id = ?", (user_id,))
            if cursor.fetchone():
                QMessageBox.warning(self, "خطا", "❌ نام کاربری قبلاً ثبت شده")
                conn.close()
                return

            cursor.execute(
                "INSERT INTO users (user_id, name, email, password) VALUES (?, ?, ?, ?)",
                (user_id, name, email, hashed)
            )
            conn.commit()
            conn.close()

            self.load_users()
            self.name_input.clear()
            self.user_id_input.clear()
            self.email_input.clear()
            self.password_input.clear()

            QMessageBox.information(self, "موفق", "✅ کاربر با موفقیت اضافه شد")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"❌ خطا در افزودن کاربر:\n{e}")
