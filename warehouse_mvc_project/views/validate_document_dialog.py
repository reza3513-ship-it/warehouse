from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton, QMessageBox

from controllers.transaction_manager import TransactionManager


class ValidateDocumentDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🛡️ اعتبارسنجی سند تراکنش")
        self.controller = TransactionManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.product_combo = QComboBox()
        self.action_combo = QComboBox()
        self.quantity_input = QLineEdit()

        self.action_combo.addItems(["ورود دائمی", "ورود موقت", "خروج دائمی", "خروج موقت"])

        layout.addWidget(QLabel("کالا"))
        layout.addWidget(self.product_combo)
        layout.addWidget(QLabel("نوع سند"))
        layout.addWidget(self.action_combo)
        layout.addWidget(QLabel("مقدار"))
        layout.addWidget(self.quantity_input)

        validate_btn = QPushButton("🔍 اعتبارسنجی")
        validate_btn.clicked.connect(self.validate)
        layout.addWidget(validate_btn)

        self.setLayout(layout)
        self.load_products()

    def load_products(self):
        self.product_combo.clear()
        for id, name in self.controller.get_products():
            self.product_combo.addItem(name, id)

    def validate(self):
        product_id = self.product_combo.currentData()
        action = self.action_combo.currentText()
        try:
            quantity = int(self.quantity_input.text())
        except ValueError:
            QMessageBox.warning(self, "⚠️ خطا", "مقدار باید عدد صحیح باشد")
            return

        valid, message = self.controller.validate_transaction(product_id, action, quantity)
        if valid:
            QMessageBox.information(self, "✅ معتبر", message)
        else:
            QMessageBox.critical(self, "❌ نامعتبر", message)
