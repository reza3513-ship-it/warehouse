from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTabWidget
from views.dashboard_tabs.tab_charts import ChartsTab
from views.dashboard_tabs.tab_summary import SummaryTab
from views.dashboard_tabs.tab_logs import LogsTab
from views.dashboard_tabs.tab_settings import SettingsTab

class DashboardDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📊 داشبورد مدیریتی تب‌دار")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.tabs = QTabWidget()

        self.tabs.addTab(SummaryTab(), "📋 خلاصه")
        self.tabs.addTab(ChartsTab(), "📈 نمودارها")
        self.tabs.addTab(LogsTab(), "🔄 تراکنش‌ها")
        self.tabs.addTab(SettingsTab(), "⚙️ تنظیمات")

        layout.addWidget(self.tabs)
        self.setLayout(layout)
