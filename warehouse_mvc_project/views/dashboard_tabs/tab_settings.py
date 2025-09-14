from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QDateEdit, QComboBox, QPushButton, QHBoxLayout
from PyQt5.QtCore import QDate, pyqtSignal
from controllers.report_manager import ReportManager

class SettingsTab(QWidget):
    filters_applied = pyqtSignal(dict)  # سیگنال برای ارسال تنظیمات به تب‌های دیگر

    def __init__(self):
        super().__init__()
        self.report = ReportManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # فیلتر تاریخ
        date_layout = QHBoxLayout()
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addDays(-7))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        date_layout.addWidget(QLabel("از تاریخ:"))
        date_layout.addWidget(self.date_from)
        date_layout.addWidget(QLabel("تا تاریخ:"))
        date_layout.addWidget(self.date_to)
        layout.addLayout(date_layout)

        # فیلتر دسته‌بندی
        self.category_filter = QComboBox()
        self.category_filter.addItem("همه دسته‌ها")
        for cat, _ in self.report.get_top_categories():
            self.category_filter.addItem(cat)
        layout.addWidget(QLabel("دسته‌بندی کالا:"))
        layout.addWidget(self.category_filter)

        # فیلتر نوع تراکنش
        self.action_filter = QComboBox()
        self.action_filter.addItems(["همه", "ورود", "خروج"])
        layout.addWidget(QLabel("نوع تراکنش:"))
        layout.addWidget(self.action_filter)

        # دکمه اعمال تنظیمات
        apply_btn = QPushButton("✅ اعمال تنظیمات")
        apply_btn.clicked.connect(self.apply_filters)
        layout.addWidget(apply_btn)

        self.setLayout(layout)

    def apply_filters(self):
        filters = {
            "from_date": self.date_from.date().toString("yyyy-MM-dd"),
            "to_date": self.date_to.date().toString("yyyy-MM-dd"),
            "category": self.category_filter.currentText(),
            "action": self.action_filter.currentText()
        }
        print(f"📅 فیلترها اعمال شد: {filters}")
        self.filters_applied.emit(filters)  # ارسال تنظیمات به تب‌های دیگر
