# views/products_dialog.py

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, QComboBox,
    QCheckBox, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox,
    QSpinBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from controllers.product_manager import ProductManager

class ProductsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📦 مدیریت کالاها")
        self.setFixedSize(1100, 650)
        self.setFont(QFont("B Nazanin", 12))
        self.setLayoutDirection(Qt.RightToLeft)
        self.controller = ProductManager(error_handler=self.show_error)
        self.init_ui()

    def show_error(self, message: str):
        QMessageBox.critical(self, "❌ خطا", message)

    def init_ui(self):
        layout = QVBoxLayout()

        # 🔍 جست‌وجو
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("جست‌وجو بر اساس نام، برند یا تگ")
        self.search_input.textChanged.connect(self.filter_products)
        search_layout.addWidget(QLabel("جست‌وجو:"))
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # 📝 فرم ثبت کالا
        form_layout = QHBoxLayout()
        left_form = QFormLayout()
        right_form = QFormLayout()

        self.name_input = QLineEdit()
        self.brand_input = QLineEdit()
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 1000000)
        self.unit_combo = QComboBox()
        self.category_combo = QComboBox()
        self.serial_input = QLineEdit()
        self.serial_input.setMaxLength(30)
        self.valuable_checkbox = QCheckBox("کالای ارزشمند")
        self.asset_input = QLineEdit()
        self.asset_input.setText("فاقد تگ اموال")
        self.asset_input.setEnabled(False)
        self.valuable_checkbox.stateChanged.connect(self.toggle_asset_tag)

        left_form.addRow("نام کالا:", self.name_input)
        left_form.addRow("برند:", self.brand_input)
        left_form.addRow("مقدار:", self.quantity_input)
        left_form.addRow("واحد:", self.unit_combo)
        left_form.addRow("", self.valuable_checkbox)
        left_form.addRow("تگ اموال:", self.asset_input)

        right_form.addRow("سریال‌نامبر:", self.serial_input)
        right_form.addRow("دسته‌بندی:", self.category_combo)

        form_layout.addLayout(left_form)
        form_layout.addLayout(right_form)
        layout.addLayout(form_layout)

        # 🎛 دکمه‌ها
        button_layout = QHBoxLayout()
        self.add_btn = QPushButton("➕ ثبت")
        self.edit_btn = QPushButton("✏️ ویرایش")
        self.delete_btn = QPushButton("🗑️ حذف")
        self.reset_btn = QPushButton("🔄 ریست")

        self.add_btn.clicked.connect(self.add_product)
        self.edit_btn.clicked.connect(self.edit_product)
        self.delete_btn.clicked.connect(self.delete_selected)
        self.reset_btn.clicked.connect(self.clear_form)

        for btn in [self.add_btn, self.edit_btn, self.delete_btn, self.reset_btn]:
            button_layout.addWidget(btn)
        layout.addLayout(button_layout)

        # 📊 جدول کالاها
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "ID", "شناسه", "نام", "برند", "مقدار", "واحد",
            "سریال", "ارزشمند", "دسته‌بندی", "تگ اموال"
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.cellClicked.connect(self.load_selected_product)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_units()
        self.load_categories()
        self.load_products()

    def toggle_asset_tag(self, state):
        if state == Qt.Checked:
            self.asset_input.setEnabled(True)
            self.asset_input.clear()
        else:
            self.asset_input.setEnabled(False)
            self.asset_input.setText("فاقد تگ اموال")

    def load_units(self):
        self.unit_combo.clear()
        for uid, name in self.controller.get_units():
            self.unit_combo.addItem(name, uid)

    def load_categories(self):
        self.category_combo.clear()
        for cid, name, _ in self.controller.get_categories():
            self.category_combo.addItem(name, cid)

    def load_products(self):
        self.table.setRowCount(0)
        products = self.controller.get_all_products()
        for i, p in enumerate(products):
            self.table.insertRow(i)
            for j in range(len(p)):
                item = QTableWidgetItem(str(p[j]) if p[j] is not None else "")
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j, item)

    def clear_form(self):
        self.name_input.clear()
        self.brand_input.clear()
        self.quantity_input.setValue(1)
        self.serial_input.clear()
        self.asset_input.setText("فاقد تگ اموال")
        self.asset_input.setEnabled(False)
        self.valuable_checkbox.setChecked(False)
        self.unit_combo.setCurrentIndex(0)
        self.category_combo.setCurrentIndex(0)

    def add_product(self):
        try:
            name = self.name_input.text().strip()
            brand = self.brand_input.text().strip()
            quantity = self.quantity_input.value()
            unit_id = self.unit_combo.currentData()
            category_id = self.category_combo.currentData()
            serial = self.serial_input.text().strip()
            is_valuable = 1 if self.valuable_checkbox.isChecked() else 0
            asset_tag = self.asset_input.text().strip()

            if not name or not brand or unit_id is None or category_id is None:
                QMessageBox.warning(self, "⚠️ هشدار", "لطفاً همه فیلدها را کامل کنید")
                return

            product_id = self.controller.generate_product_id(category_id)
            product_data = (product_id, name, brand, quantity, unit_id, serial, is_valuable, asset_tag, category_id)
            self.controller.insert_product(product_data)
            self.load_products()
            self.clear_form()
            QMessageBox.information(self, "✅ موفق", f"کالا با شناسه {product_id} ثبت شد")

        except Exception as e:
            self.show_error(f"خطا در ثبت کالا:\n{e}")

    def edit_product(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "⚠️ هشدار", "لطفاً یک ردیف را انتخاب کنید")
            return
        try:
            id = int(self.table.item(row, 0).text())
            product_id = self.table.item(row, 1).text()
            name = self.name_input.text().strip()
            brand = self.brand_input.text().strip()
            quantity = self.quantity_input.value()
            unit_id = self.unit_combo.currentData()
            category_id = self.category_combo.currentData()
            serial = self.serial_input.text().strip()
            is_valuable = 1 if self.valuable_checkbox.isChecked() else 0
            asset_tag = self.asset_input.text().strip()

            if not name or not brand or unit_id is None or category_id is None:
                QMessageBox.warning(self, "⚠️ هشدار", "لطفاً همه فیلدها را کامل کنید")
                return

            self.controller.update_product(
                id, product_id, name, brand, quantity, unit_id,
                serial, is_valuable, asset_tag, category_id
            )
            self.load_products()
            self.clear_form()
            QMessageBox.information(self, "✅ موفق", "اطلاعات کالا با موفقیت ویرایش شد")

        except Exception as e:
            self.show_error(f"خطا در ویرایش کالا:\n{e}")

    def delete_selected(self):
        rows = set(index.row() for index in self.table.selectedIndexes())
        if not rows:
            QMessageBox.warning(self, "⚠️ هشدار", "لطفاً یک یا چند کالا را انتخاب کنید")
            return

        ids = [int(self.table.item(row, 0).text()) for row in rows]
        undeletable = self.controller.delete_products(ids)
        self.load_products()

        if undeletable:
            msg = "\n".join(undeletable)
            QMessageBox.warning(self, "⚠️ هشدار", f"کالاهای زیر قابل حذف نیستند:\n{msg}")
        else:
            QMessageBox.information(self, "✅ موفق", "کالاها با موفقیت حذف شدند")

    def load_selected_product(self, row, column):
        self.name_input.setText(self.table.item(row, 2).text())
        self.brand_input.setText(self.table.item(row, 3).text())
        self.quantity_input.setValue(int(self.table.item(row, 4).text()))
        self.serial_input.setText(self.table.item(row, 6).text())
        self.asset_input.setText(self.table.item(row, 9).text())

        # وضعیت ارزشمند بودن
        is_valuable_text = self.table.item(row, 7).text().strip()
        is_valuable = is_valuable_text == "ارزشمند"
        self.valuable_checkbox.setChecked(is_valuable)
        self.asset_input.setEnabled(is_valuable)

        # انتخاب واحد
        unit_text = self.table.item(row, 5).text()
        unit_index = self.unit_combo.findText(unit_text)
        if unit_index >= 0:
            self.unit_combo.setCurrentIndex(unit_index)

        # انتخاب دسته‌بندی
        category_text = self.table.item(row, 8).text()
        category_index = self.category_combo.findText(category_text)
        if category_index >= 0:
            self.category_combo.setCurrentIndex(category_index)
    def filter_products(self):
        keyword = self.search_input.text().strip()
        filtered = self.controller.search_products(keyword)
        self.table.setRowCount(0)
        for i, p in enumerate(filtered):
            self.table.insertRow(i)
            for j in range(len(p)):
                item = QTableWidgetItem(str(p[j]) if p[j] is not None else "")
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j, item)
