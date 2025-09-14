import os
import sqlite3
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QCheckBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from config.config import DB_PATH
from config.config import REMEMBER_FILE

class LoginDialog(QDialog):
    def __init__(self, db_path=DB_PATH, parent=None):
        super().__init__(parent)
        self.setFont(QFont("B Nazanin", 12))
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet("""
            QLabel, QLineEdit, QPushButton {
                font-family: 'B Nazanin';
                font-size: 12pt;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 4px;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.setWindowTitle("🔐 ورود به سیستم")
        self.setFixedSize(350, 240)
        self.db_path = db_path
        self.user_id = None  # شناسه عددی کاربر بعد از ورود موفق

        layout = QVBoxLayout()
        self.setLayout(layout)

        title = QLabel("📦 سیستم مدیریت انبار")
        title.setFont(QFont("Arial", 14))
        layout.addWidget(title)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("نام کاربری")
        layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("رمز عبور")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)

        self.remember_check = QCheckBox("🧠 منو به خاطر بسپار")
        layout.addWidget(self.remember_check)

        login_btn = QPushButton("ورود")
        login_btn.clicked.connect(self.check_login)
        layout.addWidget(login_btn)

        self.load_last_user()

    def load_last_user(self):
        if os.path.exists(REMEMBER_FILE):
            with open(REMEMBER_FILE, "r", encoding="utf-8") as f:
                last_user = f.read().strip()
                self.username_input.setText(last_user)
                self.remember_check.setChecked(True)

    def save_last_user(self, username):
        if self.remember_check.isChecked():
            with open(REMEMBER_FILE, "w", encoding="utf-8") as f:
                f.write(username)
        elif os.path.exists(REMEMBER_FILE):
            os.remove(REMEMBER_FILE)

    def check_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "خطا", "❌ لطفاً نام کاربری و رمز عبور را وارد کنید")
            return

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM users WHERE user_id = ? AND password = ?",
                (username, password)
            )
            result = cursor.fetchone()
            conn.close()

            if result:
                self.user_id = result[0]  # ذخیره شناسه عددی کاربر
                self.save_last_user(username)
                self.accept()
            else:
                QMessageBox.critical(self, "ورود ناموفق", "❌ نام کاربری یا رمز عبور اشتباه است")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"❌ خطا در اتصال به دیتابیس:\n{e}")
