from PyQt5.QtWidgets import QDialog, QVBoxLayout, QPushButton, QMessageBox, QTableWidget
from PyQt5.QtWidgets import QTableWidgetItem
import sqlite3

class TransactionsDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🚚 فرم تحویل کالا")
        self.setFixedSize(900, 600)

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.table = QTableWidget()
        self.layout.addWidget(self.table)

        # تعریف مسیر دیتابیس
        from config.config import DB_PATH
        self.db_path = DB_PATH

        self.refresh_data()  # فراخوانی اولیه هنگام باز شدن فرم

    def refresh_data(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            # فرض بر این است که ستون نام کاربر 'name' است
            cursor.execute("""
                SELECT d.id, p.name, p.serial_number, u.name, r.name, d.delivery_date
                FROM delivery_log d
                JOIN products p ON d.product_id = p.id
                JOIN users u ON d.user_id = u.id
                JOIN users r ON d.receiver_id = r.id
                ORDER BY d.delivery_date DESC
            """)
            rows = cursor.fetchall()
            conn.close()

            self.table.setRowCount(len(rows))
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels([
                "کد", "نام کالا", "سریال", "تحویل‌دهنده", "تحویل‌گیرنده", "تاریخ تحویل"
            ])

            for i, row in enumerate(rows):
                for j, value in enumerate(row):
                    item = QTableWidgetItem(str(value))
                    self.table.setItem(i, j, item)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
