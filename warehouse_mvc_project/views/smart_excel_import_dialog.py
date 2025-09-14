# views/smart_excel_import_dialog.py

from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton

class SmartExcelImportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📁 ورود اکسل")
        self.setFixedSize(300, 150)

        layout = QVBoxLayout()
        self.setLayout(layout)

        label = QLabel("✅ فرم ورود اکسل آماده‌ست")
        layout.addWidget(label)

        close_btn = QPushButton("بستن")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
