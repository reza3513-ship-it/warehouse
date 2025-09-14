import sys
from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QTimer

from init_db import initialize_database
from config.config import DB_PATH, BASE_DIR
from config.theme_manager import apply_global_style
from views.login_dialog import LoginDialog
from views.central_dashboard import CentralDashboard

def show_message(title, message, icon=QMessageBox.Information):
    msg = QMessageBox()
    msg.setIcon(icon)
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.exec_()

def load_stylesheet(app):
    qss_path = BASE_DIR / "config" / "style.qss"
    if qss_path.exists():
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())

def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("B Nazanin", 13))
    app.setLayoutDirection(Qt.RightToLeft) # type: ignore

    # تم مرکزی (سراسری) را فقط اینجا ست کن و در هیچ فرم دیگری تغییر نده
    app.setStyleSheet("")
    from config.theme_manager import apply_light_theme
    apply_light_theme(app)
    load_stylesheet(app)

    # بررسی و ساخت دیتابیس
    try:
        initialize_database(parent=None)
    except Exception as e:
        show_message("❌ خطای بحرانی", f"خطا در آماده‌سازی دیتابیس:\n{e}", QMessageBox.Critical)
        sys.exit(1)

    # اجرای فرم ورود
    try:
        login = LoginDialog(DB_PATH)
        if login.exec_() == QDialog.Accepted:
            user_id = login.user_id
            user_name = login.username_input.text().strip()
            dashboard = CentralDashboard(logged_in_user_id=user_id, user_name=user_name)
            dashboard.show()
            QTimer.singleShot(400, lambda: show_message("🎉 خوش آمدید", f"{user_name} عزیز، ورود موفقیت‌آمیز بود!\nبه سیستم انبار خوش آمدید 💙"))
            sys.exit(app.exec_())
            
        else:
            show_message("👋 خروج", "ورود لغو شد، برنامه بسته می‌شود")
            sys.exit(0)
    except Exception as e:
        show_message("❌ خطای بحرانی", f"خطا در اجرای فرم‌ها:\n{e}", QMessageBox.Critical)
        sys.exit(1)

if __name__ == "__main__":
    main()
    sys.exit(1)
