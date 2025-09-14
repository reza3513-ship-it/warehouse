from pathlib import Path
import os
# مسیر ریشه‌ی پروژه
BASE_DIR = Path(__file__).resolve().parent.parent

# مسیر فایل SQL برای ساخت دیتابیس
SCHEMA_PATH = BASE_DIR /"config"/ "schema.sql"

# مسیر دیتابیس مرکزی پروژه
DB_PATH = BASE_DIR /"config"/ "warehouse.db"

REMEMBER_FILE = os.path.join(BASE_DIR, "last_user.txt")


