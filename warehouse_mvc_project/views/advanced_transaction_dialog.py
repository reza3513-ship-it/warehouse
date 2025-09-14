from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QComboBox, QLineEdit,
    QPushButton, QLabel, QDateEdit, QMessageBox
)
from PyQt5.QtCore import QDate
from controllers.transaction_manager import TransactionManager

class AdvancedTransactionDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ثبت تراکنش جدید")
        self.setFixedSize(400, 350)
        self.manager = TransactionManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        form = QFormLayout()

        # لیست کشویی کالا
        self.product_combo = QComboBox()
        for pid, name in self.manager.get_products():
            self.product_combo.addItem(name, pid)
        form.addRow("کالا:", self.product_combo)

        # لیست کشویی کاربر
        self.user_combo = QComboBox()
        for uid, name in self.manager.get_users():
            self.user_combo.addItem(name, uid)
        form.addRow("کاربر:", self.user_combo)

        # نوع سند
        self.action_combo = QComboBox()
        self.action_combo.addItems(["ورود دائمی", "ورود موقت", "خروج دائمی", "خروج موقت"])
        form.addRow("نوع سند:", self.action_combo)

        # مقدار
        self.quantity_input = QLineEdit()
        self.quantity_input.setPlaceholderText("مثلاً 5")
        form.addRow("مقدار:", self.quantity_input)

        # شماره سند
        self.sd_input = QLineEdit()
        self.sd_input.setPlaceholderText("شماره سند")
        form.addRow("شماره سند:", self.sd_input)

        # تاریخ
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        form.addRow("تاریخ:", self.date_input)

        layout.addLayout(form)

        # دکمه ثبت
        submit_btn = QPushButton("✅ ثبت تراکنش")
        submit_btn.clicked.connect(self.submit_transaction)
        layout.addWidget(submit_btn)

        self.setLayout(layout)

    def submit_transaction(self):
        product_id = self.product_combo.currentData()
        user_id = self.user_combo.currentData()
        action = self.action_combo.currentText()
        sd_number = self.sd_input.text()
        date = self.date_input.date().toString("yyyy-MM-dd")

        try:
            quantity = int(self.quantity_input.text())
        except ValueError:
            QMessageBox.warning(self, "خطا", "❌ مقدار باید عدد صحیح باشد")
            return

        valid, msg = self.manager.validate_transaction(product_id, action, quantity)
        if not valid:
            QMessageBox.warning(self, "خطا", msg)
            return

        self.manager.insert_transaction(product_id, action, quantity, sd_number, user_id, date)
        QMessageBox.information(self, "ثبت شد", "✅ تراکنش با موفقیت ثبت شد")
        self.close()
