-- 🗂 دسته‌بندی کالاها
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    prefix TEXT NOT NULL
);

INSERT INTO categories (name, prefix) VALUES
('لپ‌تاپ', 'LAP'),
('مانیتور', 'MON'),
('موس و کیبورد', 'PER'),
('هارد اکسترنال', 'HDD'),
('کارت شبکه', 'NIC');

-- 📏 واحدهای اندازه‌گیری
CREATE TABLE IF NOT EXISTS units (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

INSERT INTO units (name) VALUES
('عدد'), ('بسته'), ('جفت'), ('کیلوگرم'), ('گیگابایت');

-- 🏬 انبارها
CREATE TABLE IF NOT EXISTS warehouses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    location TEXT
);

INSERT INTO warehouses (name, location) VALUES
('انبار مرکزی', 'تهران'),
('انبار پشتیبان', 'اصفهان');

-- 📦 کالاها
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    brand TEXT,
    quantity INTEGER DEFAULT 1,
    unit_id INTEGER,
    serial_number TEXT,
    is_valuable INTEGER DEFAULT 0,
    asset_tag TEXT DEFAULT 'فاقد تگ اموال',
    category_id INTEGER,
    is_active INTEGER DEFAULT 1,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    financial_tag TEXT DEFAULT '',
    FOREIGN KEY (unit_id) REFERENCES units(id),
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

INSERT INTO products (
    product_id, name, brand, quantity, unit_id,
    serial_number, is_valuable, asset_tag, category_id, financial_tag
) VALUES
('LAP-1404-001', 'لپ‌تاپ ASUS VivoBook', 'ASUS', 1, 1, 'SN-ASUS-001', 1, 'TAG-001', 1, 'FIN-001'),
('MON-1404-002', 'مانیتور LG 24"', 'LG', 2, 1, 'SN-LG-002', 1, 'TAG-002', 2, 'FIN-002'),
('PER-1404-003', 'کیبورد Logitech K120', 'Logitech', 5, 1, '', 0, '', 3, 'FIN-003'),
('HDD-1404-004', 'هارد اکسترنال WD 2TB', 'Western Digital', 3, 5, 'SN-WD-004', 1, 'TAG-004', 4, 'FIN-004'),
('NIC-1404-005', 'کارت شبکه Intel Gigabit', 'Intel', 10, 1, '', 0, '', 5, 'FIN-005');

-- 📍 موجودی کالاها در انبارها
CREATE TABLE IF NOT EXISTS product_stock (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    warehouse_id INTEGER NOT NULL,
    quantity INTEGER DEFAULT 0,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(id)
);

INSERT INTO product_stock (product_id, warehouse_id, quantity) VALUES
('LAP-1404-001', 1, 1),
('MON-1404-002', 1, 2),
('PER-1404-003', 2, 5),
('HDD-1404-004', 1, 3),
('NIC-1404-005', 2, 10);

-- 📋 لاگ عملیات روی کالاها
CREATE TABLE IF NOT EXISTS product_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL,
    warehouse_id INTEGER NOT NULL,
    action_type TEXT NOT NULL,               -- entry, edit, exit, return
    quantity_before INTEGER,
    quantity_after INTEGER,
    note TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    ticket_number TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(id)
);

INSERT INTO product_log (
    product_id, warehouse_id, action_type,
    quantity_before, quantity_after, note, ticket_number
) VALUES
('LAP-1404-001', 1, 'entry', 0, 1, 'ورود اولیه لپ‌تاپ', 'REQ-001'),
('MON-1404-002', 1, 'entry', 0, 2, 'ورود اولیه مانیتور', 'REQ-002'),
('PER-1404-003', 2, 'entry', 0, 5, 'ورود اولیه کیبورد', 'REQ-003'),
('HDD-1404-004', 1, 'entry', 0, 3, 'ورود اولیه هارد', 'REQ-004'),
('NIC-1404-005', 2, 'entry', 0, 10, 'ورود اولیه کارت شبکه', 'REQ-005');

-- 👤 کاربران
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    password TEXT NOT NULL
);

INSERT INTO users (user_id, name, email, password)
VALUES 
('admin', 'مدیر سیستم', 'admin@example.com', '1234'),
('user01', 'کاربر اول', 'user01@example.com', 'pass01'),
('user02', 'کاربر دوم', 'user02@example.com', 'pass02');

-- 🛠 نقش‌ها
CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

INSERT INTO roles (name) VALUES ('مدیر'), ('اپراتور');

-- 🔗 ارتباط نقش با کاربر
CREATE TABLE IF NOT EXISTS user_roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    role_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (role_id) REFERENCES roles(id)
);

INSERT INTO user_roles (user_id, role_id)
VALUES 
((SELECT id FROM users WHERE user_id = 'admin'), (SELECT id FROM roles WHERE name = 'مدیر')),
((SELECT id FROM users WHERE user_id = 'user01'), (SELECT id FROM roles WHERE name = 'اپراتور')),
((SELECT id FROM users WHERE user_id = 'user02'), (SELECT id FROM roles WHERE name = 'اپراتور'));

-- 🚚 لاگ تحویل کالاها
CREATE TABLE IF NOT EXISTS delivery_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    delivered_by INTEGER NOT NULL,
    received_by INTEGER NOT NULL,
    ticket_number TEXT,
    FOREIGN KEY (delivered_by) REFERENCES users(id),
    FOREIGN KEY (received_by) REFERENCES users(id)
);

INSERT INTO delivery_log (action, delivered_by, received_by, ticket_number)
VALUES 
('تحویل لپ‌تاپ به کاربر اول', 
 (SELECT id FROM users WHERE user_id = 'admin'), 
 (SELECT id FROM users WHERE user_id = 'user01'),
 'REQ-001'),

('تحویل مانیتور به کاربر دوم', 
 (SELECT id FROM users WHERE user_id = 'admin'), 
 (SELECT id FROM users WHERE user_id = 'user02'),
 'REQ-002'),

('بازگشت کیبورد از کاربر اول', 
 (SELECT id FROM users WHERE user_id = 'user01'), 
 (SELECT id FROM users WHERE user_id = 'admin'),
 'REQ-003');

-- 🔍 ایندکس‌ها برای عملکرد بهتر
CREATE INDEX IF NOT EXISTS idx_products_product_id ON products(product_id);
CREATE INDEX IF NOT EXISTS idx_products_category_id ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_products_unit_id ON products(unit_id);
CREATE INDEX IF NOT EXISTS idx_products_is_active ON products(is_active);
CREATE INDEX IF NOT EXISTS idx_product_stock_product_id ON product_stock(product_id);
CREATE INDEX IF NOT EXISTS idx_product_stock_warehouse_id ON product_stock(warehouse_id);
CREATE INDEX IF NOT EXISTS idx_product_log_product_id ON product_log(product_id);
CREATE INDEX IF NOT EXISTS idx_product_log_warehouse_id ON product_log(warehouse_id);
CREATE INDEX IF NOT EXISTS idx_users_user_id ON users(user_id);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_user_roles_user_id ON user_roles(user_id);
CREATE INDEX IF NOT EXISTS idx_user_roles_role_id ON user_roles(role_id);
CREATE INDEX IF NOT EXISTS idx_delivery_log_delivered_by ON delivery_log(delivered_by);
CREATE INDEX IF NOT EXISTS idx_delivery_log_received_by ON delivery_log(received_by);
CREATE INDEX IF NOT EXISTS idx_product_log_ticket_number ON product_log(ticket_number);
CREATE INDEX IF NOT EXISTS idx_delivery_log_ticket_number ON delivery_log(ticket_number);
