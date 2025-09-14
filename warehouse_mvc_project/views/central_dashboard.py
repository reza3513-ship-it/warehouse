from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QGridLayout, QGroupBox, QMessageBox,
    QMenuBar, QAction, QApplication, QFrame, QHBoxLayout
)
from PyQt5.QtGui import QFont, QPainter
from PyQt5.QtCore import Qt
from PyQt5.QtChart import (
    QChart, QChartView, QBarSet, QBarSeries, QBarCategoryAxis, QValueAxis
)
import sqlite3

from views.smart_excel_import_dialog import SmartExcelImportDialog
from views.import_report_dialog import ImportReportDialog
from views.transactions_dialog import TransactionsDialog
from views.fix_report_dialog import FixReportDialog
from views.users_dialog import UsersDialog
from views.products_dialog import ProductsDialog
from config.config import DB_PATH
from config.theme_manager import apply_light_theme, apply_dark_theme
from views.products_recovery_dialog import ProductsRecoveryDialog
from views.product_exit_dialog import ProductExitDialog


class CentralDashboard(QWidget):
    def __init__(self, logged_in_user_id, user_name=None, parent=None):
        super().__init__(parent)
        self.logged_in_user_id = logged_in_user_id
        self.user_name = user_name
        self.db_path = DB_PATH

        # سایز بزرگ شبیه container-fluid بوت‌استرپ
        self.setWindowTitle("📊 داشبورد مرکزی")
        self.setMinimumSize(1400, 850)
        self.setFont(QFont("B Nazanin", 15))
        self.setLayoutDirection(Qt.RightToLeft)

        # لایه اصلی
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(40, 30, 40, 30)
        self.layout.setSpacing(22)
        self.setLayout(self.layout)

        # منوی تغییر تم
        self.menu_bar = QMenuBar()
        theme_menu = self.menu_bar.addMenu("🎨 تم")
        light_action = QAction("🌞 روشن", self)
        dark_action = QAction("🌙 تاریک", self)
        light_action.triggered.connect(self.set_light_theme)
        dark_action.triggered.connect(self.set_dark_theme)
        theme_menu.addAction(light_action)
        theme_menu.addAction(dark_action)
        self.layout.setMenuBar(self.menu_bar)

        # خوش‌آمدگویی
        self.title = QLabel(f"📦 خوش آمدی {self.user_name} عزیز")
        self.title.setFont(QFont("B Nazanin", 26, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.title)

        # خط جداکننده
        line1 = QFrame()
        line1.setFrameShape(QFrame.HLine)
        line1.setFrameShadow(QFrame.Sunken)
        self.layout.addWidget(line1)

        # باکس آمار و دکمه بروزرسانی
        stats_refresh_layout = QHBoxLayout()
        self.stats_box = QGroupBox("📈 آمار کلی")
        self.stats_box.setFont(QFont("B Nazanin", 18, QFont.Bold))
        self.stats_layout = QGridLayout()
        self.stats_layout.setContentsMargins(30, 20, 30, 20)
        self.stats_layout.setHorizontalSpacing(60)
        self.stats_layout.setVerticalSpacing(25)
        self.stats_box.setLayout(self.stats_layout)
        stats_refresh_layout.addWidget(self.stats_box)

        self.refresh_btn = QPushButton("🔄 بروزرسانی")
        self.refresh_btn.setFont(QFont("B Nazanin", 15, QFont.Bold))
        self.refresh_btn.setFixedHeight(48)
        self.refresh_btn.setFixedWidth(180)
        self.refresh_btn.clicked.connect(self.refresh_stats)
        stats_refresh_layout.addWidget(self.refresh_btn)
        stats_refresh_layout.addStretch()
        self.layout.addLayout(stats_refresh_layout)

        # باکس نمودار
        self.chart_box = QGroupBox("نمودار آماری")
        self.chart_box.setFont(QFont("B Nazanin", 16))
        self.chart_layout = QVBoxLayout()
        self.chart_box.setLayout(self.chart_layout)
        self.layout.addWidget(self.chart_box)

        # خط جداکننده
        line2 = QFrame()
        line2.setFrameShape(QFrame.HLine)
        line2.setFrameShadow(QFrame.Sunken)
        self.layout.addWidget(line2)

        # باکس دکمه‌ها
        self.buttons_box = QGroupBox("عملیات سریع")
        self.buttons_box.setFont(QFont("B Nazanin", 18, QFont.Bold))
        self.buttons_grid = QGridLayout()
        self.buttons_grid.setHorizontalSpacing(50)
        self.buttons_grid.setVerticalSpacing(30)
        self.buttons_grid.setContentsMargins(30, 30, 30, 30)
        self.buttons_box.setLayout(self.buttons_grid)
        self.layout.addWidget(self.buttons_box)

        self.refresh_stats()
        self.create_buttons()

        # استایل کلی
        self.setStyleSheet("""
            QWidget {
                background: #f7f7fa;
            }
            QGroupBox {
                border: 2px solid #bdbdbd;
                border-radius: 16px;
                margin-top: 22px;
                background: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top right;
                padding: 0 18px;
                color: #2d2d2d;
                font-size: 22px;
            }
            QLabel {
                font-size: 20px;
            }
            QPushButton {
                padding: 14px 32px;
                font-weight: bold;
                font-size: 20px;
                border-radius: 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #e3f2fd, stop:1 #bbdefb);
                border: 2px solid #90caf9;
                color: #1a237e;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #bbdefb, stop:1 #e3f2fd);
                color: #0d47a1;
            }
        """)

    def refresh_stats(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM products")
            products = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM users")
            users = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM delivery_log")
            deliveries = cursor.fetchone()[0]
            conn.close()
        except Exception as e:
            self.show_notification(f"خطا در اتصال به دیتابیس:\n{e}")
            products = users = deliveries = 0

        # پاکسازی قبلی
        for i in reversed(range(self.stats_layout.count())):
            widget = self.stats_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        self.stats_layout.addWidget(QLabel(f"📦 تعداد کالاها: <b>{products}</b>"), 0, 0)
        self.stats_layout.addWidget(QLabel(f"👤 تعداد کاربران: <b>{users}</b>"), 0, 1)
        self.stats_layout.addWidget(QLabel(f"🚚 تعداد تحویل‌ها: <b>{deliveries}</b>"), 1, 0)

        # حذف نمودار قبلی
        for i in reversed(range(self.chart_layout.count())):
            widget = self.chart_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        # نمودار میله‌ای تعاملی
        bar_set = QBarSet("تعداد")
        bar_set.append([products, users, deliveries])
        bar_set.setColor(Qt.darkCyan)
        bar_set.setLabelColor(Qt.black)

        bar_series = QBarSeries()
        bar_series.append(bar_set)
        bar_series.setLabelsVisible(True)

        chart = QChart()
        chart.addSeries(bar_series)
        chart.setTitle("📊 آمار کلی انبار")
        chart.setAnimationOptions(QChart.SeriesAnimations)
        chart.legend().setVisible(False)

        categories = ["کالاها", "کاربران", "تحویل‌ها"]
        axis_x = QBarCategoryAxis()
        axis_x.append(categories)
        chart.addAxis(axis_x, Qt.AlignBottom)
        bar_series.attachAxis(axis_x)

        axis_y = QValueAxis()
        axis_y.setLabelFormat("%d")
        axis_y.setTitleText("تعداد")
        axis_y.setRange(0, max(products, users, deliveries, 1))
        chart.addAxis(axis_y, Qt.AlignLeft)
        bar_series.attachAxis(axis_y)

        # تعامل: نمایش پیام هنگام کلیک روی هر ستون
        def handle_bar_clicked(index, barset):
            label = categories[index]
            value = barset.at(index)
            self.show_notification(f"{label}: {int(value)}")

        bar_set.clicked.connect(lambda idx: handle_bar_clicked(idx, bar_set))

        self.chart_view = QChartView(chart)
        self.chart_view.setMinimumSize(900, 400)
        self.chart_view.setMaximumHeight(500)
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        self.chart_layout.addWidget(self.chart_view)

    def create_buttons(self):
        buttons = [
            ("📁 ورود اکسل", lambda: SmartExcelImportDialog(self).exec_()),
            ("📄 گزارش ورود", lambda: ImportReportDialog().exec_()),
            ("🚚 تحویل کالا", lambda: TransactionsDialog().exec_()),
            ("🛠 گزارش اصلاح‌شده‌ها", lambda: FixReportDialog().exec_()),
            ("👤 مدیریت کاربران", lambda: UsersDialog().exec_()),
            ("📦 مدیریت کالاها", self.open_products_dialog),
            ("♻️ بازیابی کالاهای غیرفعال", self.open_recovery_dialog),
            ("🚚 خروج کالا از انبار", self.open_exit_dialog),
        ]
        # حذف دکمه‌های قبلی (در صورت رفرش)
        for i in reversed(range(self.buttons_grid.count())):
            widget = self.buttons_grid.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        max_cols = 4
        for idx, (text, slot) in enumerate(buttons):
            btn = QPushButton(text)
            btn.clicked.connect(slot)
            btn.setMinimumHeight(60)
            btn.setMinimumWidth(220)
            row = idx // max_cols
            col = idx % max_cols
            self.buttons_grid.addWidget(btn, row, col)

    def open_products_dialog(self):
        self.products_window = ProductsDialog()
        self.products_window.show()

    def show_notification(self, message):
        QMessageBox.information(self, "اطلاع‌رسانی", message)

    def open_recovery_dialog(self):
        self.recovery_window = ProductsRecoveryDialog(self)
        self.recovery_window.exec_()

    def open_exit_dialog(self):
        self.exit_window = ProductExitDialog(logged_in_user_id=self.logged_in_user_id, parent=self)
        self.exit_window.exec_()

    def set_light_theme(self):
        from PyQt5.QtWidgets import QApplication
        from config.theme_manager import apply_light_theme
        apply_light_theme(QApplication.instance())
        # بارگذاری QSS سفارشی (در صورت وجود)
        try:
            from config.config import BASE_DIR
            qss_path = BASE_DIR / "config" / "style.qss"
            if qss_path.exists():
                with open(qss_path, "r", encoding="utf-8") as f:
                    QApplication.instance().setStyleSheet(f.read())
        except Exception:
            pass

    def set_dark_theme(self):
        from PyQt5.QtWidgets import QApplication
        from config.theme_manager import apply_dark_theme
        apply_dark_theme(QApplication.instance())
        # بارگذاری QSS سفارشی (در صورت وجود)
        try:
            from config.config import BASE_DIR
            qss_path = BASE_DIR / "config" / "style.qss"
            if qss_path.exists():
                with open(qss_path, "r", encoding="utf-8") as f:
                    QApplication.instance().setStyleSheet(f.read())
        except Exception:
            pass


