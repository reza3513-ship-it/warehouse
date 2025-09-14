from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QGridLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from controllers.report_manager import ReportManager
from collections import defaultdict

class ChartsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.report = ReportManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        grid = QGridLayout()

        # نمودار دسته‌بندی کالاها
        self.canvas_cat = FigureCanvas(Figure(figsize=(4, 3)))
        grid.addWidget(QLabel("📊 کالاها بر اساس دسته‌بندی"), 0, 0)
        grid.addWidget(self.canvas_cat, 1, 0)

        # نمودار موجودی انبارها
        self.canvas_wh = FigureCanvas(Figure(figsize=(4, 3)))
        grid.addWidget(QLabel("📦 موجودی انبارها"), 0, 1)
        grid.addWidget(self.canvas_wh, 1, 1)

        # نمودار روند ورود/خروج
        self.canvas_time = FigureCanvas(Figure(figsize=(8, 3)))
        grid.addWidget(QLabel("⏳ روند ورود/خروج کالاها"), 2, 0, 1, 2)
        grid.addWidget(self.canvas_time, 3, 0, 1, 2)

        layout.addLayout(grid)
        self.setLayout(layout)
        self.refresh_charts()

    def refresh_charts(self):
        self.plot_category_chart()
        self.plot_warehouse_chart()
        self.plot_timeline_chart()

    def plot_category_chart(self):
        data = self.report.get_top_categories()
        labels = [d[0] for d in data]
        values = [d[1] for d in data]
        ax = self.canvas_cat.figure.subplots()
        ax.clear()
        ax.pie(values, labels=labels, autopct='%1.1f%%')
        ax.set_title("توزیع کالاها")
        self.canvas_cat.draw()

    def plot_warehouse_chart(self):
        data = self.report.get_warehouse_stock_summary()
        labels = [d[0] for d in data]
        values = [d[1] for d in data]
        ax = self.canvas_wh.figure.subplots()
        ax.clear()
        ax.bar(labels, values, color='orange')
        ax.set_title("موجودی انبارها")
        self.canvas_wh.draw()

    def plot_timeline_chart(self):
        logs = self.report.get_daily_log_summary()
        daily_in = defaultdict(int)
        daily_out = defaultdict(int)
        for date, action, qty in logs:
            if "ورود" in action:
                daily_in[date] += qty
            else:
                daily_out[date] += qty
        dates = sorted(set(daily_in.keys()) | set(daily_out.keys()))
        in_vals = [daily_in[d] for d in dates]
        out_vals = [daily_out[d] for d in dates]
        ax = self.canvas_time.figure.subplots()
        ax.clear()
        ax.plot(dates, in_vals, label="ورود", color="green")
        ax.plot(dates, out_vals, label="خروج", color="red")
        ax.set_title("روند تراکنش‌ها")
        ax.legend()
        self.canvas_time.draw()
