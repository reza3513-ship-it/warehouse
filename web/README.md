# 📦 سیستم مدیریت انبار — نسخه وب (FastAPI)

بازنویسی نسخه دسکتاپ PyQt5 به‌صورت **وب** با **FastAPI + Jinja2 + Bootstrap 5 RTL** و مهاجرت دیتابیس به **SQL Server** (مدل‌ها با SQLAlchemy نوشته شده‌اند و روی SQLite و SQL Server بدون تغییر کد کار می‌کنند).

## ✨ امکانات
- ورود با رمز هش‌شده (PBKDF2-SHA256)، سشن امن، نقش **مدیر/اپراتور**
- مدیریت کالاها: ثبت/ویرایش/حذف نرم + بازیابی، تولید خودکار کد کالا (`PREFIX-YYYY-NNN`)
- مدیریت دسته‌بندی، واحد شمارش، انبارها
- ورود / خروج / بازگشت کالا به‌صورت **تراکنش اتمیک** با کنترل موجودی منفی
- تحویل کالا بین کاربران + گزارش
- موجودی انبارها، لاگ کامل تراکنش‌ها
- داشبورد و گزارش‌های نموداری (Chart.js) با تاریخ شمسی
- ورود گروهی کالا از اکسل + دانلود قالب + خروجی اکسل موجودی

## 🚀 اجرا

```bash
cd web
python -m venv .venv
# ویندوز: .venv\Scripts\activate   |   لینوکس/مک: source .venv/bin/activate
pip install -r requirements.txt

# حالت توسعه (SQLite — بدون هیچ تنظیمی، جدول‌ها خودکار ساخته می‌شوند):
uvicorn app.main:app --reload
# سپس در مرورگر:  http://127.0.0.1:8000
```

ورود پیش‌فرض: **admin / admin123** (بعد از اولین ورود رمز را عوض کنید).

## 🗄️ اتصال به SQL Server

۱) درایر ODBC 18 را نصب کنید و پکیج درایور را اضافه کنید:
```bash
pip install pyodbc
```

۲) متغیر محیطی `DATABASE_URL` را تنظیم کنید (نمونه‌ها در [`.env.example`](.env.example)):

```powershell
# PowerShell — SQL Server با حساب SQL:
$env:DATABASE_URL = "mssql+pyodbc://sa:PASSWORD@localhost/warehouse?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"

# Windows Authentication / Express:
$env:DATABASE_URL = "mssql+pyodbc://@localhost\SQLEXPRESS/warehouse?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes&trusted_connection=yes"

# LocalDB:
$env:DATABASE_URL = "mssql+pyodbc://@(localdb)\MSSQLLocalDB/warehouse?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
```
```bash
# لینوکس/مک:
export DATABASE_URL="mssql+pyodbc://sa:PASSWORD@db-server:1433/warehouse?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
```

۳) دیتابیس خالی `warehouse` را بسازید؛ اپ در اولین اجرا جدول‌ها و کاربر admin را خودکار ایجاد می‌کند.
برای ساخت دستی توسط DBA اسکریپت [`sqlserver_schema.sql`](sqlserver_schema.sql) آماده است.

## 🧱 ساختار پروژه
```
web/
├── app/
│   ├── main.py            # اپ FastAPI، میدل‌ور سشن، exception handler
│   ├── config.py          # DATABASE_URL از متغیر محیطی
│   ├── database.py        # engine / SessionLocal / get_db
│   ├── models.py          # مدل‌های SQLAlchemy (یک اسکیمای واحد)
│   ├── security.py        # هش و راستی‌آزمایی رمز
│   ├── services.py        # منطق کسب‌وکار (تراکنش انبار، آمار)
│   ├── seed.py            # ساخت جدول + داده اولیه
│   ├── deps.py            # وابستگی‌های احراز هویت
│   ├── templating.py      # قالب‌ها، فیلتر تاریخ شمسی، flash
│   ├── routers/           # auth, dashboard, products, masters, stock,
│   │                      # deliveries, users, reports, excel
│   ├── templates/         # قالب‌های Jinja2 (RTL)
│   └── static/            # CSS
├── sqlserver_schema.sql   # اسکریپت T-SQL (اختیاری)
├── requirements.txt
└── .env.example
```

## 🔄 نگاشت از نسخه قدیمی
| قدیم (PyQt/SQLite) | جدید (وب) |
|---|---|
| `product_log` (ستون‌های ناسازگار) | `product_logs` با `action_type / quantity_before/after` |
| `delivery_log` | `deliveries` با کلیدهای خارجی صحیح |
| رمز plaintext / sha256 ناسازگار | `password_hash` با PBKDF2 یکپارچه |
| `products.quantity` + `product_stock` موازی | فقط جدول `stock` (منبع واحد موجودی) |
| `users(user_id, name, email)` | `users(username, full_name, email, role)` |

نسخه قدیمی در پوشه `warehouse_mvc_project/` دست‌نخورده باقی مانده است.
