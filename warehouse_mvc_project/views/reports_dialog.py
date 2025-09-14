from PyQt5.QtGui import QTextDocument
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QTableWidget, QTableWidgetItem
)

from controllers.report_manager import ReportManager

from PyQt5.QtWidgets import QMessageBox

class ReportsDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📊 گزارش‌گیری کالاها")
        self.controller = ReportManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # فیلترها
        self.category_combo = QComboBox()
        self.title_input = QLineEdit()
        self.serial_input = QLineEdit()
        self.sd_input = QLineEdit()
        self.tag_input = QLineEdit()

        filter_layout = QHBoxLayout()
        for label, widget in [
            ("گروه کالا", self.category_combo),
            ("عنوان کالا", self.title_input),
            ("سریال", self.serial_input),
            ("شماره درخواست", self.sd_input),
            ("تگ مالی", self.tag_input)
        ]:
            filter_layout.addWidget(QLabel(label))
            filter_layout.addWidget(widget)

        layout.addLayout(filter_layout)

        # دکمه جستجو
        search_btn = QPushButton("🔍 جستجو")
        search_btn.clicked.connect(self.search)
        layout.addWidget(search_btn)

        # جدول نتایج
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "عنوان", "برند", "موجودی", "قیمت", "دسته"])
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_categories()

    def load_categories(self):
        self.category_combo.clear()
        self.category_combo.addItem("همه", None)
        for id, name in self.controller.get_categories():
            self.category_combo.addItem(name, id)

    def search(self):
        filters = {
            "category_id": self.category_combo.currentData(),
            "title": self.title_input.text(),
            "serial": self.serial_input.text(),
            "sd_number": self.sd_input.text(),
            "tag": self.tag_input.text()
        }
        results = self.controller.search_products(filters)
        self.table.setRowCount(0)
        for i, row in enumerate(results):
            self.table.insertRow(i)
            for j in range(6):
                self.table.setItem(i, j, QTableWidgetItem(str(row[j])))
        

        def export_to_pdf(self):
            html = "<html><head><style>table, th, td { border: 1px solid black; border-collapse: collapse; }</style></head><body>"
            html += "<table><tr>"
            for c in range(self.table.columnCount()):
                html += f"<th>{self.table.horizontalHeaderItem(c).text()}</th>"
            html += "</tr>"

            for r in range(self.table.rowCount()):
                html += "<tr>"
                for c in range(self.table.columnCount()):
                    item = self.table.item(r, c)
                    html += f"<td>{item.text() if item else ''}</td>"
                html += "</tr>"
            html += "</table></body></html>"

            doc = QTextDocument()
            doc.setHtml(html)

            printer = QPrinter()
            printer.setOutputFormat(QPrinter.PdfFormat)
            printer.setOutputFileName("report_output.pdf")
            doc.print_(printer)
            QMessageBox.information(self, "✅ خروجی", "گزارش با موفقیت به PDF تبدیل شد")
