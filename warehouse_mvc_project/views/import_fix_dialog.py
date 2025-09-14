# views/import_fix_dialog.py

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QMessageBox, QLabel
)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt
from pathlib import Path
import sqlite3
import pandas as pd
from datetime import datetime
from views.fix_report_dialog import FixReportDialog

class ImportFixDialog(QDialog):
    def __init__(self, excel_path, mapped_columns, db_path, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🛠 اصلاح داده‌های ردشده")
        self.setFixedSize(900, 600)

        self.excel_path = excel_path
        self.mapped = mapped_columns
        self.db_path = db_path

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("🔧 ردیف‌های قابل اصلاح:")
        self.layout.addWidget(self.label)

        self.table = QTableWidget()
        self.layout.addWidget(self.table)

        self.fix_btn = QPushButton("✅ ثبت اصلاحات")
        self.fix_btn.clicked.connect(self.apply_fixes)
        self.layout.addWidget(self.fix_btn)

        self.load_failed_rows()

    def load_failed_rows(self):
        df = pd.read_excel(self.excel_path)
        failed_rows = []

        for i, row in df.iterrows():
            name = row.get(self.mapped.get("name"), "")
            serial = row.get(self.mapped.get("serial_number"), "")
            if pd.isna(name) or pd.isna(serial):
                failed_rows.append(row)
                continue

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id FROM products
                WHERE name=? AND brand=? AND serial_number=?
            """, (name, row.get(self.mapped.get("brand"), ""), serial))
            product = cursor.fetchone()

            user_name = row.get(self.mapped.get("user_name"), "")
            cursor.execute("SELECT id FROM users WHERE full_name=?", (user_name,))
            user = cursor.fetchone()
            conn.close()

            if not product or not user:
                failed_rows.append(row)

        self.table.setRowCount(len(failed_rows))
        self.table.setColumnCount(len(df.columns))
        self.table.setHorizontalHeaderLabels(df.columns)

        for i, row in enumerate(failed_rows):
            for j, col in enumerate(df.columns):
                item = QTableWidgetItem(str(row[col]))
                item.setBackground(QColor("#fff3cd"))  # زرد برای قابل اصلاح
                self.table.setItem(i, j, item)

    def apply_fixes(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        success = 0
        fix_log = []

        for i in range(self.table.rowCount()):
            row_data = {}
            for j in range(self.table.columnCount()):
                col_name = self.table.horizontalHeaderItem(j).text()
                item = self.table.item(i, j)
                row_data[col_name] = item.text() if item else ""

            name = row_data.get(self.mapped.get("name"), "")
            serial = row_data.get(self.mapped.get("serial_number"), "")
            brand = row_data.get(self.mapped.get("brand"), "")
            product_id = self.get_product_id(cursor, name, brand, serial)
            user_id = self.get_user_id(cursor, row_data.get(self.mapped.get("user_name"), ""))
            receiver_id = self.get_user_id(cursor, row_data.get(self.mapped.get("receiver_name"), ""))

            if product_id and user_id:
                cursor.execute("""
                    INSERT INTO deliveries (
                        product_id, sd_number, user_id, receiver_id,
                        delivery_date, description
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    product_id,
                    row_data.get(self.mapped.get("sd_number"), ""),
                    user_id,
                    receiver_id,
                    row_data.get(self.mapped.get("delivery_date"), ""),
                    row_data.get(self.mapped.get("description"), "")
                ))
                success += 1
                fix_log.append(f"✅ ردیف {i+2}: اصلاح موفق - کالا '{name}' با سریال '{serial}' وارد شد")
            else:
                fix_log.append(f"❌ ردیف {i+2}: اصلاح ناموفق - کالا یا کاربر هنوز یافت نشد")

        conn.commit()
        conn.close()

        # ذخیره گزارش اصلاح‌شده‌ها
        Path("logs").mkdir(exist_ok=True)
        with open("logs/fix_log.txt", "w", encoding="utf-8") as f:
            f.write(f"📄 گزارش اصلاح داده‌ها - {datetime.now().strftime('%Y/%m/%d')}\n\n")
            f.write("\n".join(fix_log))

        QMessageBox.information(self, "ثبت اصلاحات", f"✅ {success} ردیف اصلاح و ثبت شد\n📄 گزارش در logs/fix_log.txt ذخیره شد")

        # رفرش فرم والد (مثل فرم تحویل یا داشبورد)
        if self.parent():
            if hasattr(self.parent(), "refresh_data"):
                self.parent().refresh_data()
            if hasattr(self.parent(), "show_notification"):
                self.parent().show_notification(f"{success} ردیف اصلاح و ثبت شد")

        # نمایش فرم گزارش اصلاح‌شده‌ها
        report_dialog = FixReportDialog()
        report_dialog.exec_()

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
