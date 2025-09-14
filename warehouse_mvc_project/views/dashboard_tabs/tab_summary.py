from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from controllers.report_manager import ReportManager
from controllers.transaction_manager import TransactionManager

class SummaryTab(QWidget):
    def __init__(self):
        super().__init__()
        self.report = ReportManager()
        self.trans = TransactionManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.lbl_products = QLabel()
        self.lbl_users = QLabel()
        self.lbl_warehouses = QLabel()
        self.lbl_logs = QLabel()
        self.lbl_stock_value = QLabel()

        for lbl in [self.lbl_products, self.lbl_users, self.lbl_warehouses, self.lbl_logs, self.lbl_stock_value]:
            lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #333;")
            layout.addWidget(lbl)

        refresh_btn = QPushButton("🔄 بروزرسانی خلاصه")
        refresh_btn.clicked.connect(self.update_summary)
        layout.addWidget(refresh_btn)

        self.setLayout(layout)
        self.update_summary()

    def update_summary(self):
        total_products = self.report.get_total_product_count()
        total_users = len(self.trans.get_users())
        total_logs = self.report.get_total_transaction_count()
        total_warehouses = len(self.report.get_warehouse_stock_summary())
        total_value = self.report.get_total_stock_value()

        self.lbl_products.setText(f"📦 تعداد کالاها: {total_products}")
        self.lbl_users.setText(f"👤 تعداد کاربران: {total_users}")
        self.lbl_warehouses.setText(f"🏬 تعداد انبارها: {total_warehouses}")
        self.lbl_logs.setText(f"🔄 تعداد تراکنش‌ها: {total_logs}")
        self.lbl_stock_value.setText(f"💰 مجموع ارزش موجودی: {total_value:,.0f} تومان")
