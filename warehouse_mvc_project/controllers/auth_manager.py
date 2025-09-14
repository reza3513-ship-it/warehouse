import sqlite3
from config.config import DB_PATH

class AuthManager:
    def __init__(self, db_path=DB_PATH):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.ensure_user_table()

    def ensure_user_table(self):
        """ساخت جدول کاربران در صورت عدم وجود"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'user'
            )
        """)
        self.conn.commit()

    def authenticate(self, username: str, password: str) -> bool:
        """بررسی اعتبار نام کاربری و رمز عبور"""
        self.cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        result = self.cursor.fetchone()
        return result is not None

    def create_user(self, username: str, password: str, role: str = "user") -> bool:
        """ایجاد کاربر جدید"""
        try:
            self.cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, password, role))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_user_role(self, username: str) -> str:
        """برگرداندن نقش کاربر"""
        self.cursor.execute("SELECT role FROM users WHERE username=?", (username,))
        result = self.cursor.fetchone()
        return result[0] if result else "user"
