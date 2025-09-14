from collections import defaultdict

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from controllers.report_manager import ReportManager


class TimelineChartDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⏳ روند ورود/خروج کالاها")
        self.controller = ReportManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.canvas = FigureCanvas(Figure(figsize=(6, 4)))
        layout.addWidget(self.canvas)

        btn = QPushButton("📈 نمایش نمودار زمانی")
        btn.clicked.connect(self.plot_chart)
        layout.addWidget(btn)

        self.setLayout(layout)

    def plot_chart(self):
        logs = self.controller.get_daily_log_summary()
        daily_in = defaultdict(int)
        daily_out = defaultdict(int)

        for date, action, qty in logs:
            if "ورود" in action:
                daily_in[date] += qty
            else:
                daily_out[date] += qty

        dates = sorted(set(daily_in.keys()) | set(daily_out.keys()))
        in_values = [daily_in[d] for d in dates]
        out_values = [daily_out[d] for d in dates]

        ax = self.canvas.figure.subplots()
        ax.clear()
        ax.plot(dates, in_values, label="ورود", color="green")
        ax.plot(dates, out_values, label="خروج", color="red")
        ax.set_title("روند ورود/خروج کالاها")
        ax.set_xlabel("تاریخ شمسی")
        ax.set_ylabel("تعداد")
        ax.legend()
        self.canvas.draw()
