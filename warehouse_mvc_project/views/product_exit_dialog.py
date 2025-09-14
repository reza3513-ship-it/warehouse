import jdatetime
from persiantools.jdatetime import JalaliDate
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QSpinBox, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QCalendarWidget
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from controllers.product_manager import ProductManager

class ProductExitDialog(QDialog):
    def __init__(self, logged_in_user_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🚚 خروج کالا از انبار")
        self.setFixedSize(900, 700)
        self.setFont(QFont("B Nazanin", 12))
        self.setLayoutDirection(Qt.RightToLeft)
        self.controller = ProductManager()
        self.delivered_by_id = logged_in_user_id
        self.selected_product_id = None
        self.selected_warehouse_id = None
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()

        # 👤 تحویل‌دهنده و دریافت‌کننده در یک سطر
        user_ids = self.controller.get_user_ids()
        logged_in_code = self.controller.get_user_code_by_id(self.delivered_by_id)

        user_row = QHBoxLayout()
        self.delivered_combo = QComboBox()
        self.delivered_combo.addItems(user_ids)
        index = self.delivered_combo.findText(logged_in_code)
        if index >= 0:
            self.delivered_combo.setCurrentIndex(index)
        user_row.addWidget(QLabel("تحویل‌دهنده"))
        user_row.addWidget(self.delivered_combo)

        self.received_combo = QComboBox()
        self.received_combo.addItems(user_ids)
        user_row.addWidget(QLabel("دریافت‌کننده"))
        user_row.addWidget(self.received_combo)
        main_layout.addLayout(user_row)

        # 🏬 انتخاب انبار و 🔍 جست‌وجو در یک سطر
        warehouse_row = QHBoxLayout()
        self.warehouse_combo = QComboBox()
        self.warehouse_combo.addItems(self.controller.get_warehouse_names())
        self.warehouse_combo.currentTextChanged.connect(self.load_products)
        warehouse_row.addWidget(QLabel("انبار"))
        warehouse_row.addWidget(self.warehouse_combo)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("جست‌وجو بر اساس عنوان یا تگ مالی")
        self.search_input.textChanged.connect(self.filter_products)
        warehouse_row.addWidget(self.search_input)
        main_layout.addLayout(warehouse_row)

        # 📋 جدول کالاها با انتخاب فقط یک سطر
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(5)
        self.product_table.setHorizontalHeaderLabels(["شناسه", "نام", "برند", "مقدار", "تگ مالی"])
        self.product_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.product_table.setSelectionMode(QTableWidget.SingleSelection)
        self.product_table.cellClicked.connect(self.select_product)
        main_layout.addWidget(self.product_table)

        # 🎫 شماره درخواست و 📦 مقدار خروج در یک سطر
        ticket_row = QHBoxLayout()
        self.ticket_input = QLineEdit()
        self.ticket_input.setPlaceholderText("شماره درخواست")
        ticket_row.addWidget(QLabel("شماره درخواست"))
        ticket_row.addWidget(self.ticket_input)

        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 1000)
        ticket_row.addWidget(QLabel("مقدار خروج"))
        ticket_row.addWidget(self.quantity_spin)
        main_layout.addLayout(ticket_row)

        # 📝 توضیحات
        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText("توضیحات اختیاری")
        main_layout.addWidget(QLabel("توضیحات"))
        main_layout.addWidget(self.note_input)

        # 📅 تقویم شمسی واقعی با نمایش تاریخ انتخاب‌شده
        self.calendar = QCalendarWidget()
        self.calendar.setGridVisible(True)
        self.calendar.selectionChanged.connect(self.update_jalali_label)
        main_layout.addWidget(QLabel("تاریخ خروج"))
        main_layout.addWidget(self.calendar)

        self.jalali_label = QLabel()
        self.jalali_label.setStyleSheet("color: green; font-weight: bold;")
        main_layout.addWidget(self.jalali_label)
        self.update_jalali_label()

        # ✅ دکمه ثبت
        self.exit_btn = QPushButton("ثبت خروج")
        self.exit_btn.clicked.connect(self.process_exit)
        main_layout.addWidget(self.exit_btn)

        self.setLayout(main_layout)

    def update_jalali_label(self):
        selected_date = self.calendar.selectedDate()
        g_date = jdatetime.date.fromgregorian(
            day=selected_date.day(),
            month=selected_date.month(),
            year=selected_date.year()
        )
        self.jalali_label.setText(f"📅 تاریخ شمسی انتخاب‌شده: {g_date.strftime('%Y/%m/%d')}")

    def load_products(self):
        warehouse_name = self.warehouse_combo.currentText()
        self.selected_warehouse_id = self.controller.get_warehouse_id_by_name(warehouse_name)
        products = self.controller.get_products_in_warehouse(self.selected_warehouse_id)
        self.display_products(products)

    def display_products(self, products):
        self.product_table.setRowCount(0)
        for i, p in enumerate(products):
            self.product_table.insertRow(i)
            for j, val in enumerate(p):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                self.product_table.setItem(i, j, item)

    def filter_products(self, text):
        if self.selected_warehouse_id:
            products = self.controller.search_products_in_warehouse(self.selected_warehouse_id, text)
            self.display_products(products)

    def select_product(self, row, column):
        self.selected_product_id = self.product_table.item(row, 0).text()

    def process_exit(self):
        if not self.selected_product_id or not self.selected_warehouse_id:
            QMessageBox.warning(self, "⚠️ هشدار", "کالا و انبار را انتخاب کنید")
            return

        quantity = self.quantity_spin.value()
        note = self.note_input.text()
        ticket = self.ticket_input.text()

        selected_date = self.calendar.selectedDate()
        date_str = selected_date.toString("yyyy-MM-dd")

        delivered_code = self.delivered_combo.currentText()
        received_code = self.received_combo.currentText()
        delivered_by = self.controller.get_user_id_by_code(delivered_code)
        received_by = self.controller.get_user_id_by_code(received_code)

        current_stock = self.controller.get_stock(self.selected_product_id, self.selected_warehouse_id)
        if quantity > current_stock:
            QMessageBox.warning(self, "⚠️ هشدار", "مقدار خروج بیشتر از موجودی است")
            return

        try:
            self.controller.exit_product_full(
                product_id=self.selected_product_id,
                warehouse_id=self.selected_warehouse_id,
                quantity=quantity,
                note=note,
                date=date_str,
                delivered_by=delivered_by,
                received_by=received_by,
                ticket_number=ticket
            )
            QMessageBox.information(self, "✅ موفق", "خروج کالا ثبت شد")
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "❌ خطا", f"خطا در ثبت خروج:\n{e}")
