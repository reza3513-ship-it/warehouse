-- =====================================================================
--  اسکیمای SQL Server برای سیستم مدیریت انبار (نسخه وب)
--  پایگاه‌داده: warehouse  |  سازگار با مدل‌های SQLAlchemy پروژه
--  نکته: اپلیکیشن FastAPI در اولین اجرا خودش جدول‌ها را می‌سازد (create_all).
--        این فایل برای ساخت دستی / کنترل DBA است.
-- =====================================================================

-- CREATE DATABASE warehouse;
-- GO
-- USE warehouse;
-- GO

-- ---------- دسته‌بندی ----------
CREATE TABLE dbo.categories (
    id         INT IDENTITY(1,1) PRIMARY KEY,
    name       NVARCHAR(100) NOT NULL UNIQUE,
    prefix     NVARCHAR(10)  NOT NULL,
    is_active  BIT NOT NULL CONSTRAINT DF_categories_active DEFAULT(1)
);

-- ---------- واحد شمارش ----------
CREATE TABLE dbo.units (
    id         INT IDENTITY(1,1) PRIMARY KEY,
    name       NVARCHAR(50) NOT NULL UNIQUE,
    is_active  BIT NOT NULL CONSTRAINT DF_units_active DEFAULT(1)
);

-- ---------- انبارها ----------
CREATE TABLE dbo.warehouses (
    id         INT IDENTITY(1,1) PRIMARY KEY,
    name       NVARCHAR(100) NOT NULL UNIQUE,
    location   NVARCHAR(200) NULL,
    is_active  BIT NOT NULL CONSTRAINT DF_warehouses_active DEFAULT(1)
);

-- ---------- کالاها ----------
CREATE TABLE dbo.products (
    id            INT IDENTITY(1,1) PRIMARY KEY,
    code          NVARCHAR(30)  NOT NULL UNIQUE,
    name          NVARCHAR(200) NOT NULL,
    brand         NVARCHAR(100) NULL,
    unit_id       INT NULL REFERENCES dbo.units(id),
    serial_number NVARCHAR(100) NULL,
    is_valuable   BIT NOT NULL CONSTRAINT DF_products_valuable DEFAULT(0),
    asset_tag     NVARCHAR(50)  NOT NULL CONSTRAINT DF_products_asset DEFAULT(N''),
    financial_tag NVARCHAR(50)  NOT NULL CONSTRAINT DF_products_fin DEFAULT(N''),
    category_id   INT NULL REFERENCES dbo.categories(id),
    is_active     BIT NOT NULL CONSTRAINT DF_products_active DEFAULT(1),
    created_at    DATETIME2 NOT NULL CONSTRAINT DF_products_created DEFAULT(SYSUTCDATETIME())
);
CREATE INDEX IX_products_code ON dbo.products(code);
CREATE INDEX IX_products_name ON dbo.products(name);
CREATE INDEX IX_products_is_active ON dbo.products(is_active);

-- ---------- موجودی کالا در هر انبار ----------
CREATE TABLE dbo.stock (
    id           INT IDENTITY(1,1) PRIMARY KEY,
    product_id   INT NOT NULL REFERENCES dbo.products(id),
    warehouse_id INT NOT NULL REFERENCES dbo.warehouses(id),
    quantity     INT NOT NULL CONSTRAINT DF_stock_qty DEFAULT(0)
                 CONSTRAINT CK_stock_qty CHECK (quantity >= 0),
    updated_at   DATETIME2 NOT NULL CONSTRAINT DF_stock_updated DEFAULT(SYSUTCDATETIME()),
    CONSTRAINT UQ_stock UNIQUE (product_id, warehouse_id)
);
CREATE INDEX IX_stock_product ON dbo.stock(product_id);
CREATE INDEX IX_stock_warehouse ON dbo.stock(warehouse_id);

-- ---------- کاربران ----------
CREATE TABLE dbo.users (
    id            INT IDENTITY(1,1) PRIMARY KEY,
    username      NVARCHAR(50)  NOT NULL UNIQUE,
    full_name     NVARCHAR(150) NOT NULL,
    email         NVARCHAR(150) NULL,
    password_hash NVARCHAR(255) NOT NULL,   -- pbkdf2_sha256$... (هرگز متن ساده)
    role          NVARCHAR(20)  NOT NULL CONSTRAINT DF_users_role DEFAULT(N'operator'),
    is_active     BIT NOT NULL CONSTRAINT DF_users_active DEFAULT(1),
    created_at    DATETIME2 NOT NULL CONSTRAINT DF_users_created DEFAULT(SYSUTCDATETIME())
);

-- ---------- لاگ ورود/خروج کالا ----------
CREATE TABLE dbo.product_logs (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    product_id      INT NOT NULL REFERENCES dbo.products(id),
    warehouse_id    INT NOT NULL REFERENCES dbo.warehouses(id),
    action_type     NVARCHAR(10) NOT NULL,   -- entry | exit | return
    quantity_before INT NOT NULL DEFAULT(0),
    quantity_after  INT NOT NULL DEFAULT(0),
    quantity        INT NOT NULL,
    note            NVARCHAR(MAX) NULL,
    ticket_number   NVARCHAR(50) NULL,
    user_id         INT NULL REFERENCES dbo.users(id),
    created_at      DATETIME2 NOT NULL CONSTRAINT DF_log_created DEFAULT(SYSUTCDATETIME())
);
CREATE INDEX IX_logs_product ON dbo.product_logs(product_id);
CREATE INDEX IX_logs_warehouse ON dbo.product_logs(warehouse_id);
CREATE INDEX IX_logs_created ON dbo.product_logs(created_at);
CREATE INDEX IX_logs_ticket ON dbo.product_logs(ticket_number);

-- ---------- لاگ تحویل بین کاربران ----------
CREATE TABLE dbo.deliveries (
    id            INT IDENTITY(1,1) PRIMARY KEY,
    product_id    INT NOT NULL REFERENCES dbo.products(id),
    warehouse_id  INT NOT NULL REFERENCES dbo.warehouses(id),
    quantity      INT NOT NULL,
    action        NVARCHAR(20) NOT NULL CONSTRAINT DF_deliveries_action DEFAULT(N'deliver'),
    delivered_by  INT NOT NULL REFERENCES dbo.users(id),
    received_by   INT NOT NULL REFERENCES dbo.users(id),
    ticket_number NVARCHAR(50) NULL,
    note          NVARCHAR(MAX) NULL,
    created_at    DATETIME2 NOT NULL CONSTRAINT DF_deliveries_created DEFAULT(SYSUTCDATETIME())
);
CREATE INDEX IX_deliveries_product ON dbo.deliveries(product_id);
CREATE INDEX IX_deliveries_created ON dbo.deliveries(created_at);

-- =====================================================================
--  داده اولیه
--  ⚠️ رمز admin برابر «admin123» است و بعد از اولین ورود باید عوض شود.
--  مقدار زیر یک hash معتبر pbkdf2 برای همان رمز است؛ در صورت تمایل
--  می‌توانید ردیف admin را حذف کنید تا اپ به‌صورت خودکار آن را بسازد.
-- =====================================================================
INSERT INTO dbo.categories (name, prefix) VALUES
    (N'لپ‌تاپ', N'LAP'), (N'مانیتور', N'MON'), (N'موس و کیبورد', N'PER'),
    (N'هارد اکسترنال', N'HDD'), (N'کارت شبکه', N'NIC');

INSERT INTO dbo.units (name) VALUES
    (N'عدد'), (N'بسته'), (N'جفت'), (N'کیلوگرم');

INSERT INTO dbo.warehouses (name, location) VALUES
    (N'انبار مرکزی', N'تهران'), (N'انبار پشتیبان', N'اصفهان');

INSERT INTO dbo.users (username, full_name, email, password_hash, role) VALUES
    (N'admin', N'مدیر سیستم', N'admin@example.com',
     N'pbkdf2_sha256$200000$00000000000000000000000000000000$0000000000000000000000000000000000000000000000000000000000000000',
     N'admin');
-- توجه: هش بالا جای‌گیر است. بهتر است این ردیف را وارد نکنید و بگذارید
-- خود اپلیکیشن کاربر admin را با hash درست بسازد (init_db).
GO
