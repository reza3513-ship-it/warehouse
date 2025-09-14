import sqlite3


class UserModel:
    def __init__(self, db_path="database.db"):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

    def get_id_name_list(self):
        """برگرداندن لیست (id, username) برای لیست کشویی"""
        self.cursor.execute("SELECT id, username FROM users")
        return self.cursor.fetchall()

    def get_user_by_id(self, user_id):
        """گرفتن اطلاعات کامل یک کاربر"""
        self.cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        return self.cursor.fetchone()

    def validate_user(self, username, password):
        """بررسی اعتبار کاربر برای ورود"""
        self.cursor.execute("SELECT id FROM users WHERE username = ? AND password = ?", (username, password))
        result = self.cursor.fetchone()
        return result is not None

    def insert_user(self, username, password, role):
        """ثبت کاربر جدید"""
        self.cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, password, role))
        self.conn.commit()
