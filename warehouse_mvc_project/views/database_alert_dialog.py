from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
from init_db import init_database, database_exists
from config.db_path import DB_PATH

class DatabaseAlertDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🛠️ بررسی دیتابیس")
        self.setWindowModality(Qt.ApplicationModal) # pyright: ignore[reportAttributeAccessIssue]
        self.resize(400, 150)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.label = QLabel("❗ دیتابیس پروژه یافت نشد.\nآیا مایل به ساخت دیتابیس جدید هستید؟")
        self.label.setAlignment(Qt.AlignCenter) # pyright: ignore[reportAttributeAccessIssue]
        layout.addWidget(self.label)

        btn_create = QPushButton("✅ ساخت دیتابیس")
        btn_create.clicked.connect(self.create_database)
        layout.addWidget(btn_create)

        btn_cancel = QPushButton("❌ خروج از برنامه")
        btn_cancel.clicked.connect(self.reject)
        layout.addWidget(btn_cancel)

        self.setLayout(layout)

    def create_database(self):
        init_database()
        QMessageBox.information(self, "✅ موفق", "دیتابیس با موفقیت ساخته شد")
        self.accept()
