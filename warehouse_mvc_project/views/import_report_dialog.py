# views/import_report_dialog.py

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit,
    QTableWidget, QTableWidgetItem, QPushButton
)
from PyQt5.QtGui import QColor
from pathlib import Path
import pandas as pd

class ImportReportDialog(QDialog):
    def __init__(self, report_path="logs/import_log.txt"):
        super().__init__()
        self.setWindowTitle("📄 گزارش ورود اکسل")
        self.setFixedSize(850, 600)

        self.report_path = Path(report_path)
        self.db_path = Path(__file__).resolve().parent.parent / "warehouse.db"
        self.excel_path = Path(__file__).resolve().parent.parent / "incoming_excels/file.xlsx"

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("🔍 جزئیات ردیف‌های ردشده:")
        self.layout.addWidget(self.label)

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("جستجو در شرح خطاها...")
        self.search_bar.textChanged.connect(self.filter_rows)
        self.layout.addWidget(self.search_bar)

        self.table = QTableWidget()
        self.layout.addWidget(self.table)

        self.fix_btn = QPushButton("🛠 اصلاح داده‌های ردشده")
        self.fix_btn.clicked.connect(self.open_fix_dialog)
        self.layout.addWidget(self.fix_btn)

        self.close_btn = QPushButton("بستن")
        self.close_btn.clicked.connect(self.close)
        self.layout.addWidget(self.close_btn)

        self.load_report()

    def load_report(self):
        if not self.report_path.exists():
            self.label.setText("⚠️ فایل گزارش یافت نشد")
            return

        with open(self.report_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        error_lines = [line.strip() for line in lines if line.startswith("- ردیف")]
        self.table.setRowCount(len(error_lines))
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["ردیف", "شرح خطا"])

        for i, line in enumerate(error_lines):
            parts = line.split(": ", 1)
            row_num = parts[0].replace("- ردیف ", "")
            error_text = parts[1] if len(parts) > 1 else "نامشخص"

            item_row = QTableWidgetItem(row_num)
            item_error = QTableWidgetItem(error_text)
            item_error.setBackground(QColor("#ffe0e0"))  # قرمز روشن

            self.table.setItem(i, 0, item_row)
            self.table.setItem(i, 1, item_error)

    def filter_rows(self, text):
        for i in range(self.table.rowCount()):
            match = False
            for j in range(self.table.columnCount()):
                item = self.table.item(i, j)
                if item and text.lower() in item.text().lower():
                    match = True
            self.table.setRowHidden(i, not match)

    def open_fix_dialog(self):
        from views.import_fix_dialog import ImportFixDialog
        mapped_columns = self.get_mapped_columns(self.excel_path)

        fix_dialog = ImportFixDialog(self.excel_path, mapped_columns, self.db_path)
        fix_dialog.exec_()

    def get_mapped_columns(self, excel_path):
        df = pd.read_excel(excel_path)
        aliases = {
            "name": ["نام کالا", "کالا", "محصول"],
            "brand": ["برند", "مارک"],
            "serial_number": ["سریال", "شماره سریال"],
            "financial_tag": ["تگ مالی", "شماره اموال"],
            "sd_number": ["شماره SD", "درخواست"],
            "user_name": ["تحویل دهنده", "کاربر تحویل دهنده"],
            "receiver_name": ["تحویل گیرنده", "کاربر تحویل گیرنده"],
            "delivery_date": ["تاریخ", "تاریخ تحویل"],
            "description": ["توضیحات", "شرح"]
        }
        mapped = {}
        for key, names in aliases.items():
            for name in names:
                if name in df.columns:
                    mapped[key] = name
                    break
        return mapped
