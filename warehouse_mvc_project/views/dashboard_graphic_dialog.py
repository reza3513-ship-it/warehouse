from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
import arabic_reshaper
from bidi.algorithm import get_display
from controllers.report_manager import ReportManager

# تنظیم فونت فارسی برای matplotlib
matplotlib.rcParams['font.family'] = 'B Nazanin'
matplotlib.rcParams['axes.unicode_minus'] = False

class DashboardGraphicDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📊 داشبورد گرافیکی انبار")
        self.setFixedSize(800, 600)
        self.setLayoutDirection(Qt.RightToLeft)
        self.report = ReportManager()
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()

        # آمار عددی
        stats_layout = QHBoxLayout()
        total_products = QLabel(f"🧺 تعداد کالاها: {self.report.get_total_product_count()}")
        total_transactions = QLabel(f"🔁 تعداد تراکنش‌ها: {self.report.get_total_transaction_count()}")
        total_value = QLabel(f"💰 ارزش کل موجودی: {self.report.get_total_stock_value():,.0f} تومان")

        for lbl in [total_products, total_transactions, total_value]:
            lbl.setFont(QFont("B Nazanin", 14))
            lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            stats_layout.addWidget(lbl)

        main_layout.addLayout(stats_layout)

        # نمودار موجودی انبارها
        canvas = FigureCanvas(Figure(figsize=(5, 3)))
        ax = canvas.figure.subplots()
        data = self.report.get_warehouse_stock_summary()
        warehouses = [get_display(arabic_reshaper.reshape(w[0])) for w in data]
        totals = [w[1] for w in data]

        ax.bar(warehouses, totals, color='orange')
        ax.set_title(get_display(arabic_reshaper.reshape("📦 موجودی کل در هر انبار")))
        ax.set_ylabel(get_display(arabic_reshaper.reshape("تعداد")))
        canvas.setStyleSheet("background-color: white;")
        main_layout.addWidget(canvas)

        # جدول تراکنش‌ها
        table = QTableWidget()
        transactions = self.report.get_recent_transactions()

        if transactions:
            table.setRowCount(len(transactions))
            table.setColumnCount(len(transactions[0]))
            table.setHorizontalHeaderLabels([
                get_display(arabic_reshaper.reshape("شناسه")),
                get_display(arabic_reshaper.reshape("کالا")),
                get_display(arabic_reshaper.reshape("نوع")),
                get_display(arabic_reshaper.reshape("مقدار")),
                get_display(arabic_reshaper.reshape("کاربر")),
                get_display(arabic_reshaper.reshape("تاریخ"))
            ])
            table.setLayoutDirection(Qt.RightToLeft)
            table.setFont(QFont("B Nazanin", 12))

            for row, tx in enumerate(transactions):
                for col, val in enumerate(tx):
                    item = QTableWidgetItem(str(val))
                    item.setTextAlignment(Qt.AlignCenter)
                    table.setItem(row, col, item)
        else:
            self.show_empty_message(table, "📭 هنوز هیچ تراکنشی ثبت نشده. وقتشه شروع کنیم!")

        main_layout.addWidget(table)
        self.setLayout(main_layout)

    def show_empty_message(self, table, message="❌ هیچ تراکنشی ثبت نشده"):
        table.clear()
        table.setRowCount(1)
        table.setColumnCount(1)
        table.setHorizontalHeaderLabels(["پیام"])
        item = QTableWidgetItem(message)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFont(QFont("B Nazanin", 14))
        table.setItem(0, 0, item)
        table.setStyleSheet("color: #555; background-color: #f9f9f9;")
