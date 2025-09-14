# views/fix_report_dialog.py

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit,
    QTableWidget, QTableWidgetItem, QPushButton
)
from PyQt5.QtGui import QColor
from pathlib import Path

class FixReportDialog(QDialog):
    def __init__(self, report_path="logs/fix_log.txt"):
        super().__init__()
        self.setWindowTitle("📄 گزارش اصلاح‌شده‌ها")
        self.setFixedSize(850, 600)

        self.report_path = Path(report_path)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("✅ ردیف‌های اصلاح‌شده:")
        self.layout.addWidget(self.label)

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("جستجو در شرح اصلاحات...")
        self.search_bar.textChanged.connect(self.filter_rows)
        self.layout.addWidget(self.search_bar)

        self.table = QTableWidget()
        self.layout.addWidget(self.table)

        self.close_btn = QPushButton("بستن")
        self.close_btn.clicked.connect(self.close)
        self.layout.addWidget(self.close_btn)

        self.load_report()

    def load_report(self):
        if not self.report_path.exists():
            self.label.setText("⚠️ فایل گزارش اصلاح‌شده‌ها یافت نشد")
            return

        with open(self.report_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        rows = [line.strip() for line in lines if line.startswith("✅") or line.startswith("❌")]
        self.table.setRowCount(len(rows))
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["وضعیت", "شرح"])

        for i, line in enumerate(rows):
            status = "موفق" if line.startswith("✅") else "ناموفق"
            description = line.split(": ", 1)[1] if ": " in line else "نامشخص"

            item_status = QTableWidgetItem(status)
            item_desc = QTableWidgetItem(description)

            color = QColor("#d4fcd4") if status == "موفق" else QColor("#ffe0e0")
            item_desc.setBackground(color)

            self.table.setItem(i, 0, item_status)
            self.table.setItem(i, 1, item_desc)

    def filter_rows(self, text):
        for i in range(self.table.rowCount()):
            match = False
            for j in range(self.table.columnCount()):
                item = self.table.item(i, j)
                if item and text.lower() in item.text().lower():
                    match = True
            self.table.setRowHidden(i, not match)
