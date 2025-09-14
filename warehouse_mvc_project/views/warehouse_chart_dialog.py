from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from controllers.report_manager import ReportManager


class WarehouseChartDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📦 نمودار موجودی انبارها")
        self.controller = ReportManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.canvas = FigureCanvas(Figure(figsize=(6, 4)))
        layout.addWidget(self.canvas)

        btn = QPushButton("📊 نمایش نمودار")
        btn.clicked.connect(self.plot_chart)
        layout.addWidget(btn)

        self.setLayout(layout)

    def plot_chart(self):
        data = self.controller.get_warehouse_summary()
        warehouses = [item[0] for item in data]
        totals = [item[1] for item in data]

        ax = self.canvas.figure.subplots()
        ax.clear()
        ax.bar(warehouses, totals, color='orange')
        ax.set_title("موجودی کل در هر انبار")
        ax.set_xlabel("انبار")
        ax.set_ylabel("مجموع موجودی")
        self.canvas.draw()
