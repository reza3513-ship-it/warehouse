# run_dashboard.py
from PyQt5.QtWidgets import QApplication
from views.central_dashboard import CentralDashboard

app = QApplication([])
dashboard = CentralDashboard()
dashboard.show()
app.exec_()
