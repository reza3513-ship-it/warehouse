import subprocess
import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLineEdit,
    QTextEdit, QListWidget, QMessageBox, QHBoxLayout, QLabel
)

class PackageManager(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📦 ابزار مدیریت پکیج‌های پایتون")
        self.setGeometry(300, 300, 700, 500)

        self.layout = QVBoxLayout()
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("🔍 جستجو در پکیج‌ها...")
        self.package_list = QListWidget()
        self.output = QTextEdit()
        self.output.setReadOnly(True)

        # دکمه‌ها
        btn_refresh = QPushButton("🔄 بارگذاری پکیج‌ها")
        btn_install = QPushButton("➕ نصب پکیج")
        btn_uninstall = QPushButton("❌ حذف پکیج")
        btn_update = QPushButton("⬆️ آپدیت پکیج")
        btn_clear_cache = QPushButton("🧹 پاک‌سازی کش")

        # ورودی نصب/حذف
        self.package_input = QLineEdit()
        self.package_input.setPlaceholderText("نام پکیج را وارد کنید...")

        # اتصال دکمه‌ها
        btn_refresh.clicked.connect(self.load_packages)
        btn_install.clicked.connect(self.install_package)
        btn_uninstall.clicked.connect(self.uninstall_package)
        btn_update.clicked.connect(self.update_package)
        btn_clear_cache.clicked.connect(self.clear_cache)
        self.search_bar.textChanged.connect(self.filter_packages)

        # چیدمان
        self.layout.addWidget(QLabel("🔍 جستجو"))
        self.layout.addWidget(self.search_bar)
        self.layout.addWidget(self.package_list)
        self.layout.addWidget(QLabel("📥 نام پکیج"))
        self.layout.addWidget(self.package_input)

        btn_row = QHBoxLayout()
        btn_row.addWidget(btn_install)
        btn_row.addWidget(btn_uninstall)
        btn_row.addWidget(btn_update)
        self.layout.addLayout(btn_row)

        self.layout.addWidget(btn_refresh)
        self.layout.addWidget(btn_clear_cache)
        self.layout.addWidget(QLabel("📄 خروجی عملیات"))
        self.layout.addWidget(self.output)

        self.setLayout(self.layout)
        self.load_packages()

    def run_command(self, command: list[str]):
        try:
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            self.output.append(f"📤 {' '.join(command)}")
            self.output.append(result.stdout)
            if result.stderr:
                self.output.append(f"⚠️ {result.stderr}")
        except Exception as e:
            self.output.append(f"❌ خطا: {e}")

    def load_packages(self):
        self.package_list.clear()
        result = subprocess.run([sys.executable, "-m", "pip", "list"], stdout=subprocess.PIPE, text=True)
        lines = result.stdout.splitlines()[2:]  # حذف header
        for line in lines:
            pkg = line.split()[0]
            self.package_list.addItem(pkg)

    def filter_packages(self, text):
        for i in range(self.package_list.count()):
            item = self.package_list.item(i)
            item.setHidden(text.lower() not in item.text().lower())

    def install_package(self):
        pkg = self.package_input.text().strip()
        if pkg:
            self.run_command([sys.executable, "-m", "pip", "install", pkg])

    def uninstall_package(self):
        pkg = self.package_input.text().strip()
        if pkg:
            self.run_command([sys.executable, "-m", "pip", "uninstall", "-y", pkg])

    def update_package(self):
        pkg = self.package_input.text().strip()
        if pkg:
            self.run_command([sys.executable, "-m", "pip", "install", "--upgrade", pkg])

    def clear_cache(self):
        self.run_command([sys.executable, "-m", "pip", "cache", "purge"])

if __name__ == "__main__":
    app = QApplication([])
    window = PackageManager()
    window.show()
    app.exec_()
