# views/excel_import_dialog.py

import sqlite3
import pandas as pd
from pathlib import Path
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QPushButton, QFileDialog,
    QTableWidget, QTableWidgetItem, QMessageBox, QLabel
)
from PyQt5.QtGui import QColor
from datetime import datetime

COLUMN_ALIASES = {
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

class ExcelImportDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ورود هوشمند اکسل")
        self.setFixedSize(850, 600)

        self.db_path = Path(__file__).resolve().parent.parent / "warehouse.db"
        self.excel_path = None
        self.mapped_columns = {}

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("📁 لطفاً فایل اکسل را انتخاب کنید")
        self.layout.addWidget(self.label)

        self.select_btn = QPushButton("انتخاب فایل اکسل")
        self.select_btn.clicked.connect(self.select_file)
        self.layout.addWidget(self.select_btn)

        self.table = QTableWidget()
        self.layout.addWidget(self.table)

        self.import_btn = QPushButton("✅ ورود به دیتابیس")
        self.import_btn.clicked.connect(self.import_data)
        self.layout.addWidget(self.import_btn)

    def select_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "انتخاب فایل", ".", "Excel Files (*.xlsx *.xls)")
        if path:
            self.excel_path = path
            self.label.setText(f"📄 فایل انتخاب‌شده:\n{path}")
            self.load_excel()

    def map_columns(self, df):
        mapped = {}
        for key, aliases in COLUMN_ALIASES.items():
            for alias in aliases:
                if alias in df.columns:
                    mapped[key] = alias
                    break
        return mapped

    def load_excel(self):
        df = pd.read_excel(self.excel_path)
        self.mapped_columns = self.map_columns(df)

        self.table.setRowCount(len(df))
        self.table.setColumnCount(len(df.columns))
        self.table.setHorizontalHeaderLabels(df.columns)

        for i in range(len(df)):
            valid = True
            for field in ["name", "serial_number"]:
                col = self.mapped_columns.get(field)
                if not col or pd.isna(df.iloc[i][col]):
                    valid = False
                    break

            for j, col_name in enumerate(df.columns):
                item = QTableWidgetItem(str(df.iloc[i][col_name]))
                item.setBackground(QColor("#d4fcd4") if valid else QColor("#ffd6d6"))
                self.table.setItem(i, j, item)

    def get_user_id(self, cursor, name):
        cursor.execute("SELECT id FROM users WHERE full_name=?", (name,))
        result = cursor.fetchone()
        return result[0] if result else None

    def get_product_id(self, cursor, name, brand, serial):
        cursor.execute("""
            SELECT id FROM products
            WHERE name=? AND brand=? AND serial_number=?
        """, (name, brand, serial))
        result = cursor.fetchone()
        return result[0] if result else None

    def import_data(self):
        try:
            df = pd.read_excel(self.excel_path)
            mapped = self.mapped_columns
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            success, failed = 0, 0
            log_lines = []

            for index, row in df.iterrows():
                errors = []

                name = row.get(mapped.get("name"), "")
                serial = row.get(mapped.get("serial_number"), "")
                product_id = self.get_product_id(cursor, name, row.get(mapped.get("brand"), ""), serial)
                if not product_id:
                    errors.append(f"کالا با سریال '{serial}' یافت نشد")

                user_id = self.get_user_id(cursor, row.get(mapped.get("user_name"), ""))
                if not user_id:
                    errors.append(f"کاربر تحویل‌دهنده '{row.get(mapped.get('user_name'), '')}' یافت نشد")

                receiver_id = self.get_user_id(cursor, row.get(mapped.get("receiver_name"), ""))

                if errors:
                    failed += 1
                    log_lines.append(f"- ردیف {index + 2}: " + " | ".join(errors))
                    continue

                cursor.execute("""
                    INSERT INTO deliveries (
                        product_id, sd_number, user_id, receiver_id,
                        delivery_date, description
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    product_id,
                    row.get(mapped.get("sd_number"), ""),
                    user_id,
                    receiver_id,
                    row.get(mapped.get("delivery_date"), ""),
                    row.get(mapped.get("description"), "")
                ))
                success += 1

            conn.commit()
            conn.close()

            report = f"""📄 گزارش ورود اکسل - {datetime.now().strftime('%Y/%m/%d')}

✅ ورود موفق: {success} ردیف
❌ ردشده: {failed} ردیف

🔍 جزئیات ردشده:
""" + "\n".join(log_lines)

            Path("logs").mkdir(exist_ok=True)
            with open("logs/import_log.txt", "w", encoding="utf-8") as f:
                f.write(report)

            QMessageBox.information(self, "گزارش ورود", report)

        except Exception as e:
            QMessageBox.critical(self, "خطا", f"❌ خطا در ورود داده‌ها:\n{str(e)}")
