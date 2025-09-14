from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

def apply_global_style(app):
    font = QFont("B Nazanin", 12)
    app.setFont(font)
    app.setLayoutDirection(Qt.RightToLeft)

def apply_light_theme(app):
    app.setStyleSheet("""
        QWidget {
            background-color: #fdfdfd;
            color: #2c3e50;
            font-family: 'B Nazanin';
            font-size: 12pt;
        }
        QPushButton {
            background-color: #3498db;
            color: white;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #2980b9;
        }
    """)

def apply_dark_theme(app):
    app.setStyleSheet("""
        QWidget {
            background-color: #2c3e50;
            color: #ecf0f1;
            font-family: 'B Nazanin';
            font-size: 12pt;
        }
        QPushButton {
            background-color: #2980b9;
            color: white;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #3498db;
        }
    """)
