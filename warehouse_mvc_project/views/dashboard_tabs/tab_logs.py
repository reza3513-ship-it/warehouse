from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableView, QHeaderView
from PyQt5.QtGui import QStandardItemModel, QStandardItem
from controllers.transaction_manager import TransactionManager

class LogsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.trans = TransactionManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("🔄 آخرین تراکنش‌ها"))

        self.table = QTableView()
        self.model = QStandardItemModel()
        self.table.setModel(self.model)
        self.table.horizontalHeader().setStretchLastSection(True) # pyright: ignore[reportOptionalMemberAccess]
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch) # pyright: ignore[reportOptionalMemberAccess]
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("alternate-background-color: #f0f0f0; background-color: #ffffff;")


        layout.addWidget(self.table)
        self.setLayout(layout)
        self.load_logs()

    def load_logs(self):
        logs = self.trans.get_recent_logs(limit=50)  # متدی که باید در TransactionManager باشه
        headers = ["کالا", "نوع عملیات", "تعداد", "شماره سند", "کاربر", "تاریخ"]
        self.model.setColumnCount(len(headers))
        self.model.setHorizontalHeaderLabels(headers)

        for row in logs:
            items = [QStandardItem(str(cell)) for cell in row]
            self.model.appendRow(items)
