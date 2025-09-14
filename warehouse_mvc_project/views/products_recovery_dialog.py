from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QMessageBox, QLineEdit, QLabel, QComboBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from controllers.product_manager import ProductManager

class ProductsRecoveryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("♻️ بازیابی کالاهای غیرفعال")
        self.setFixedSize(1000, 600)
        self.setFont(QFont("B Nazanin", 12))
        self.setLayoutDirection(Qt.RightToLeft)
        self.controller = ProductManager(error_handler=self.show_error)
        self.init_ui()

    def show_error(self, message):
        QMessageBox.critical(self, "❌ خطا", message)

    def init_ui(self):
        layout = QVBoxLayout()

        # 🔍 جست‌وجو و فیلتر دسته‌بندی
        filter_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("جست‌وجو بر اساس نام، برند یا دسته‌بندی")
        self.search_input.textChanged.connect(self.filter_products)

        self.category_filter = QComboBox()
        self.category_filter.addItem("همه دسته‌بندی‌ها", None)
        for cid, name, _ in self.controller.get_categories():
            self.category_filter.addItem(name, cid)
        self.category_filter.currentIndexChanged.connect(self.filter_products)

        filter_layout.addWidget(QLabel("جست‌وجو:"))
        filter_layout.addWidget(self.search_input)
        filter_layout.addWidget(QLabel("دسته‌بندی:"))
        filter_layout.addWidget(self.category_filter)
        layout.addLayout(filter_layout)

        # 📊 جدول کالاها
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "شناسه", "نام", "برند", "مقدار", "دسته‌بندی"
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

        # ✅ دکمه بازیابی
        self.restore_btn = QPushButton("✅ بازیابی کالاهای انتخاب‌شده")
        self.restore_btn.clicked.connect(self.restore_selected)
        layout.addWidget(self.restore_btn)

        self.setLayout(layout)
        self.load_inactive_products()

    def load_inactive_products(self):
        self.table.setRowCount(0)
        try:
            products = self.controller.get_inactive_products()
            self.all_products = products  # ذخیره برای فیلتر
            for i, p in enumerate(products):
                self.table.insertRow(i)
                for j in range(len(p)):
                    item = QTableWidgetItem(str(p[j]) if p[j] is not None else "")
                    item.setTextAlignment(Qt.AlignCenter)
                    self.table.setItem(i, j, item)
        except Exception as e:
            self.show_error(f"خطا در بارگذاری کالاهای غیرفعال:\n{e}")

    def filter_products(self):
        keyword = self.search_input.text().strip().lower()
        selected_category = self.category_filter.currentData()

        filtered = []
        for p in self.all_products:
            name, brand, category = p[2].lower(), p[3].lower(), p[5].lower()
            if keyword in name or keyword in brand or keyword in category:
                if selected_category is None or self.category_filter.currentText() == category:
                    filtered.append(p)

        self.table.setRowCount(0)
        for i, p in enumerate(filtered):
            self.table.insertRow(i)
            for j in range(len(p)):
                item = QTableWidgetItem(str(p[j]) if p[j] is not None else "")
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j, item)

    def restore_selected(self):
        rows = set(index.row() for index in self.table.selectedIndexes())
        if not rows:
            QMessageBox.warning(self, "⚠️ هشدار", "لطفاً یک یا چند کالا را انتخاب کنید")
            return
        try:
            selected_ids = [int(self.table.item(row, 0).text()) for row in rows]
            self.controller.reactivate_products(selected_ids)
            self.load_inactive_products()
            QMessageBox.information(self, "✅ موفق", f"{len(selected_ids)} کالا با موفقیت بازیابی شدند")
        except Exception as e:
            self.show_error(f"بازیابی با خطا مواجه شد:\n{e}")
