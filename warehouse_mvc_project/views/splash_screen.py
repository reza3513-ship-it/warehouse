from PyQt5.QtWidgets import QSplashScreen
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt

def create_splash():
    # بارگذاری تصویر لوگو
    pixmap = QPixmap("assets/logo.png")
    if pixmap.isNull():
        raise FileNotFoundError("❌ تصویر logo.png پیدا نشد در مسیر assets/")

    # ساخت splash با فلگ‌های مناسب
    splash = QSplashScreen(pixmap)
    splash.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint) # pyright: ignore[reportAttributeAccessIssue]
    splash.setWindowOpacity(0.95)
    splash.show()

    return splash
