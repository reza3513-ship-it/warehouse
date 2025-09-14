from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from controllers.report_manager import ReportManager


class ReportChartDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📈 نمودار گزارش کالاها")
        self.controller = ReportManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.canvas = FigureCanvas(Figure(figsize=(6, 4)))
        layout.addWidget(self.canvas)

        self.plot_btn = QPushButton("📊 نمایش نمودار")
        self.plot_btn.clicked.connect(self.plot_chart)
        layout.addWidget(self.plot_btn)

        self.setLayout(layout)

    def plot_chart(self):
        data = self.controller.get_category_summary()
        categories = [item[0] for item in data]
        counts = [item[1] for item in data]

        ax = self.canvas.figure.subplots()
        ax.clear()
        ax.bar(categories, counts, color='skyblue')
        ax.set_title("تعداد کالاها در هر دسته‌بندی")
        ax.set_xlabel("دسته‌بندی")
        ax.set_ylabel("تعداد کالا")
        self.canvas.draw()
