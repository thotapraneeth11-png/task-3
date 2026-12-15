-- ============================================================================
-- Data Analyst Internship - Task 3: SQL for Data Analysis
-- Dataset Schema: Olist Brazilian E-Commerce (from uploaded notebook)
-- Database: SQLite (ecommerce.db)
-- Run via:  sqlite3 ecommerce.db < task3_queries.sql
-- ============================================================================

PRAGMA foreign_keys = ON;

-- Clean drop for idempotent re-runs
DROP VIEW IF EXISTS v_olist_order_summary;
DROP INDEX IF EXISTS idx_olist_orders_status_date;
DROP INDEX IF EXISTS idx_olist_orders_customer;
DROP INDEX IF EXISTS idx_olist_items_product;
DROP INDEX IF EXISTS idx_olist_items_seller;
DROP INDEX IF EXISTS idx_olist_customers_state;
DROP TABLE IF EXISTS olist_order_reviews;
DROP TABLE IF EXISTS olist_order_payments;
DROP TABLE IF EXISTS olist_order_items;
DROP TABLE IF EXISTS olist_orders;
DROP TABLE IF EXISTS olist_products_dataset;
DROP TABLE IF EXISTS product_category_name_translation;
DROP TABLE IF EXISTS olist_sellers;
DROP TABLE IF EXISTS olist_customers;

-- ============================================================================
-- 1. SCHEMA CREATION (Exact table & column names from Olist notebook)
-- ============================================================================

-- Customers table (customer_state includes intentional NULLs for NULL-handling analysis)
CREATE TABLE olist_customers (
    customer_id              TEXT PRIMARY KEY,
    customer_unique_id       TEXT NOT NULL,
    customer_zip_code_prefix INTEGER NOT NULL,
    customer_city            TEXT NOT NULL,
    customer_state           TEXT
);

-- Sellers table
CREATE TABLE olist_sellers (
    seller_id              TEXT PRIMARY KEY,
    seller_zip_code_prefix INTEGER NOT NULL,
    seller_city            TEXT NOT NULL,
    seller_state           TEXT NOT NULL
);

-- Portuguese -> English category translation table
CREATE TABLE product_category_name_translation (
    product_category_name         TEXT PRIMARY KEY,
    product_category_name_english TEXT NOT NULL
);

-- Products catalog table (some product_category_name values are NULL)
CREATE TABLE olist_products_dataset (
    product_id                 TEXT PRIMARY KEY,
    product_category_name      TEXT,
    product_name_lenght        INTEGER,
    product_description_lenght INTEGER,
    product_photos_qty         INTEGER,
    product_weight_g           INTEGER,
    product_length_cm          INTEGER,
    product_height_cm          INTEGER,
    product_width_cm           INTEGER
);

-- Orders table (delivery timestamps are NULL for undelivered/canceled orders)
CREATE TABLE olist_orders (
    order_id                      TEXT PRIMARY KEY,
    customer_id                   TEXT NOT NULL,
    order_status                  TEXT NOT NULL,
    order_purchase_timestamp      TEXT NOT NULL,
    order_approved_at             TEXT,
    order_delivered_carrier_date  TEXT,
    order_delivered_customer_date TEXT,
    order_estimated_delivery_date TEXT,
    FOREIGN KEY (customer_id) REFERENCES olist_customers(customer_id)
);

-- Order items line-level table
CREATE TABLE olist_order_items (
    order_id            TEXT NOT NULL,
    order_item_id       INTEGER NOT NULL,
    product_id          TEXT NOT NULL,
    seller_id           TEXT NOT NULL,
    shipping_limit_date TEXT NOT NULL,
    price               REAL NOT NULL CHECK (price >= 0),
    freight_value       REAL NOT NULL CHECK (freight_value >= 0),
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id)   REFERENCES olist_orders(order_id),
    FOREIGN KEY (product_id) REFERENCES olist_products_dataset(product_id),
    FOREIGN KEY (seller_id)  REFERENCES olist_sellers(seller_id)
);

-- Order payments table
CREATE TABLE olist_order_payments (
    order_id             TEXT NOT NULL,
    payment_sequential   INTEGER NOT NULL,
    payment_type         TEXT NOT NULL,
    payment_installments INTEGER NOT NULL,
    payment_value        REAL NOT NULL CHECK (payment_value >= 0),
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES olist_orders(order_id)
);

-- Order reviews table (review comments contain realistic NULLs)
CREATE TABLE olist_order_reviews (
    review_id               TEXT PRIMARY KEY,
    order_id                TEXT NOT NULL,
    review_score            INTEGER NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_comment_title    TEXT,
    review_comment_message  TEXT,
    review_creation_date    TEXT NOT NULL,
    review_answer_timestamp TEXT,
    FOREIGN KEY (order_id) REFERENCES olist_orders(order_id)
);

-- ============================================================================
-- 2. DATA INSERTION (Realistic Olist Brazilian E-Commerce sample dataset)
-- ============================================================================

INSERT INTO product_category_name_translation (product_category_name, product_category_name_english) VALUES
    ('cama_mesa_banho', 'bed_bath_table'),
    ('beleza_saude', 'health_beauty'),
    ('esporte_lazer', 'sports_leisure'),
    ('informatica_acessorios', 'computers_accessories'),
    ('moveis_decoracao', 'furniture_decor'),
    ('utilidades_domesticas', 'housewares'),
    ('relogios_presentes', 'watches_gifts'),
    ('telefonia', 'telephony'),
    ('automotivo', 'auto'),
    ('brinquedos', 'toys');

INSERT INTO olist_customers (customer_id, customer_unique_id, customer_zip_code_prefix, customer_city, customer_state) VALUES
    ('cust00001olist07919', 'uniq00001olist07919', 30137, 'belo horizonte', 'MG'),
    ('cust00002olist15838', 'uniq00002olist15838', 70054, 'brasilia', 'DF'),
    ('cust00003olist23757', 'uniq00003olist23757', 24041, 'niteroi', 'RJ'),
    ('cust00004olist31676', 'uniq00004olist31676', 1338, 'sao paulo', 'SP'),
    ('cust00005olist39595', 'uniq00005olist39595', 1345, 'sao paulo', 'SP'),
    ('cust00006olist47514', 'uniq00006olist47514', 74042, 'goiania', 'GO'),
    ('cust00007olist55433', 'uniq00007olist55433', 30179, 'belo horizonte', 'MG'),
    ('cust00008olist63352', 'uniq00008olist63352', 1366, 'sao paulo', 'SP'),
    ('cust00009olist71271', 'uniq00009olist71271', 20103, 'rio de janeiro', 'RJ'),
    ('cust00010olist79190', 'uniq00010olist79190', 1380, 'sao paulo', NULL),
    ('cust00011olist87109', 'uniq00011olist87109', 90087, 'porto alegre', 'RS'),
    ('cust00012olist95028', 'uniq00012olist95028', 74004, 'goiania', 'GO'),
    ('cust00013olist02948', 'uniq00013olist02948', 1321, 'sao paulo', 'SP'),
    ('cust00014olist10867', 'uniq00014olist10867', 1328, 'sao paulo', 'SP'),
    ('cust00015olist18786', 'uniq00015olist18786', 1335, 'sao paulo', 'SP'),
    ('cust00016olist26705', 'uniq00016olist26705', 24052, 'niteroi', 'RJ'),
    ('cust00017olist34624', 'uniq00017olist34624', 90049, 'porto alegre', 'RS'),
    ('cust00018olist42543', 'uniq00018olist42543', 1356, 'sao paulo', 'SP'),
    ('cust00019olist50462', 'uniq00019olist50462', 1363, 'sao paulo', 'SP'),
    ('cust00020olist58381', 'uniq00020olist58381', 80070, 'curitiba', 'PR'),
    ('cust00021olist66300', 'uniq00021olist66300', 74067, 'goiania', 'GO'),
    ('cust00022olist74219', 'uniq00022olist74219', 50084, 'recife', NULL),
    ('cust00023olist82138', 'uniq00023olist82138', 70041, 'brasilia', 'DF'),
    ('cust00024olist90057', 'uniq00024olist90057', 50018, 'recife', 'PE'),
    ('cust00025olist97976', 'uniq00025olist97976', 20055, 'rio de janeiro', 'RJ'),
    ('cust00026olist05896', 'uniq00026olist05896', 40032, 'salvador', 'BA'),
    ('cust00027olist13815', 'uniq00027olist13815', 30159, 'belo horizonte', 'MG'),
    ('cust00028olist21734', 'uniq00028olist21734', 30166, 'belo horizonte', 'MG'),
    ('cust00029olist29653', 'uniq00029olist29653', 1353, 'sao paulo', 'SP'),
    ('cust00030olist37572', 'uniq00030olist37572', 13060, 'campinas', 'SP'),
    ('cust00031olist45491', 'uniq00031olist45491', 1367, 'sao paulo', 'SP'),
    ('cust00032olist53410', 'uniq00032olist53410', 90074, 'porto alegre', 'RS'),
    ('cust00033olist61329', 'uniq00033olist61329', 30201, 'belo horizonte', 'MG'),
    ('cust00034olist69248', 'uniq00034olist69248', 20118, 'rio de janeiro', 'RJ'),
    ('cust00035olist77167', 'uniq00035olist77167', 74005, 'goiania', NULL),
    ('cust00036olist85086', 'uniq00036olist85086', 20052, 'rio de janeiro', 'RJ'),
    ('cust00037olist93005', 'uniq00037olist93005', 13029, 'campinas', 'SP'),
    ('cust00038olist00925', 'uniq00038olist00925', 90036, 'porto alegre', 'RS'),
    ('cust00039olist08844', 'uniq00039olist08844', 30163, 'belo horizonte', 'MG'),
    ('cust00040olist16763', 'uniq00040olist16763', 88050, 'florianopolis', 'SC'),
    ('cust00041olist24682', 'uniq00041olist24682', 20087, 'rio de janeiro', 'RJ'),
    ('cust00042olist32601', 'uniq00042olist32601', 20094, 'rio de janeiro', 'RJ'),
    ('cust00043olist40520', 'uniq00043olist40520', 90071, 'porto alegre', 'RS'),
    ('cust00044olist48439', 'uniq00044olist48439', 20108, 'rio de janeiro', 'RJ'),
    ('cust00045olist56358', 'uniq00045olist56358', 70115, 'brasilia', 'DF'),
    ('cust00046olist64277', 'uniq00046olist64277', 80012, 'curitiba', 'PR'),
    ('cust00047olist72196', 'uniq00047olist72196', 30139, 'belo horizonte', 'MG'),
    ('cust00048olist80115', 'uniq00048olist80115', 70056, 'brasilia', NULL),
    ('cust00049olist88034', 'uniq00049olist88034', 30153, 'belo horizonte', 'MG'),
    ('cust00050olist95953', 'uniq00050olist95953', 80040, 'curitiba', 'PR'),
    ('cust00051olist03873', 'uniq00051olist03873', 88047, 'florianopolis', 'SC'),
    ('cust00052olist11792', 'uniq00052olist11792', 88054, 'florianopolis', 'SC'),
    ('cust00053olist19711', 'uniq00053olist19711', 20091, 'rio de janeiro', 'RJ'),
    ('cust00054olist27630', 'uniq00054olist27630', 30188, 'belo horizonte', 'MG'),
    ('cust00055olist35549', 'uniq00035olist77167', 30195, 'belo horizonte', 'MG'),
    ('cust00056olist43468', 'uniq00036olist85086', 1382, 'sao paulo', 'SP'),
    ('cust00057olist51387', 'uniq00037olist93005', 13089, 'campinas', 'SP'),
    ('cust00058olist59306', 'uniq00038olist00925', 20046, 'rio de janeiro', 'RJ'),
    ('cust00059olist67225', 'uniq00039olist08844', 20053, 'rio de janeiro', NULL),
    ('cust00060olist75144', 'uniq00040olist16763', 30150, 'belo horizonte', 'MG');

INSERT INTO olist_sellers (seller_id, seller_zip_code_prefix, seller_city, seller_state) VALUES
    ('sell00001olist07919', 1315, 'sao paulo', 'SP'),
    ('sell00002olist15838', 13015, 'campinas', 'SP'),
    ('sell00003olist23757', 20045, 'rio de janeiro', 'RJ'),
    ('sell00004olist31676', 24025, 'niteroi', 'RJ'),
    ('sell00005olist39595', 30135, 'belo horizonte', 'MG'),
    ('sell00006olist47514', 70045, 'brasilia', 'DF'),
    ('sell00007olist55433', 80015, 'curitiba', 'PR'),
    ('sell00008olist63352', 90015, 'porto alegre', 'RS'),
    ('sell00009olist71271', 88015, 'florianopolis', 'SC'),
    ('sell00010olist79190', 40015, 'salvador', 'BA'),
    ('sell00011olist87109', 50015, 'recife', 'PE'),
    ('sell00012olist95028', 74005, 'goiania', 'GO');

INSERT INTO olist_products_dataset (product_id, product_category_name, product_name_lenght, product_description_lenght, product_photos_qty, product_weight_g, product_length_cm, product_height_cm, product_width_cm) VALUES
    ('prod00001olist07919', 'cama_mesa_banho', 45, 1297, 3, 2581, 16, 27, 21),
    ('prod00002olist15838', 'beleza_saude', 60, 965, 3, 4186, 35, 6, 44),
    ('prod00003olist23757', 'esporte_lazer', 54, 247, 2, 3541, 29, 18, 21),
    ('prod00004olist31676', 'informatica_acessorios', 56, 1353, 2, 4384, 48, 5, 18),
    ('prod00005olist39595', 'moveis_decoracao', 55, 580, 2, 2973, 59, 20, 32),
    ('prod00006olist47514', 'utilidades_domesticas', 44, 459, 3, 6103, 25, 30, 26),
    ('prod00007olist55433', 'relogios_presentes', 56, 557, 1, 2660, 31, 31, 32),
    ('prod00008olist63352', 'telefonia', 42, 200, 3, 6004, 39, 38, 42),
    ('prod00009olist71271', 'automotivo', 48, 712, 1, 2596, 35, 37, 41),
    ('prod00010olist79190', 'brinquedos', 55, 1034, 3, 5573, 23, 20, 21),
    ('prod00011olist87109', 'cama_mesa_banho', 44, 412, 3, 3943, 63, 14, 43),
    ('prod00012olist95028', 'beleza_saude', 39, 1232, 1, 1817, 27, 21, 34),
    ('prod00013olist02948', 'esporte_lazer', 31, 194, 5, 2140, 59, 26, 31),
    ('prod00014olist10867', 'informatica_acessorios', 42, 716, 5, 4558, 28, 8, 37),
    ('prod00015olist18786', 'moveis_decoracao', 55, 761, 5, 4506, 58, 25, 24),
    ('prod00016olist26705', 'utilidades_domesticas', 45, 1119, 1, 6008, 17, 39, 41),
    ('prod00017olist34624', NULL, 37, 383, 4, 6700, 38, 31, 15),
    ('prod00018olist42543', NULL, 33, 769, 1, 1788, 49, 32, 43),
    ('prod00019olist50462', 'automotivo', 62, 937, 1, 4301, 23, 26, 35),
    ('prod00020olist58381', 'brinquedos', 61, 236, 2, 7680, 35, 12, 34);

INSERT INTO olist_orders (order_id, customer_id, order_status, order_purchase_timestamp, order_approved_at, order_delivered_carrier_date, order_delivered_customer_date, order_estimated_delivery_date) VALUES
    ('ordr00001olist07919', 'cust00053olist19711', 'delivered', '2017-12-04 15:56:00', '2017-12-05 22:56:00', '2017-12-07 22:56:00', '2017-12-16 22:56:00', '2018-01-02 15:56:00'),
    ('ordr00002olist15838', 'cust00027olist13815', 'delivered', '2018-04-07 18:40:00', '2018-04-08 08:40:00', '2018-04-09 08:40:00', '2018-04-15 08:40:00', '2018-04-27 18:40:00'),
    ('ordr00003olist23757', 'cust00018olist42543', 'delivered', '2018-06-11 08:08:00', '2018-06-11 13:08:00', '2018-06-12 13:08:00', '2018-06-19 13:08:00', '2018-06-29 08:08:00'),
    ('ordr00004olist31676', 'cust00044olist48439', 'delivered', '2017-06-14 11:40:00', '2017-06-15 11:40:00', '2017-06-18 11:40:00', '2017-07-04 11:40:00', '2017-07-02 11:40:00'),
    ('ordr00005olist39595', 'cust00051olist03873', 'delivered', '2017-08-28 13:27:00', '2017-08-28 16:27:00', '2017-08-30 16:27:00', '2017-09-05 16:27:00', '2017-09-16 13:27:00'),
    ('ordr00006olist47514', 'cust00031olist45491', 'delivered', '2017-11-09 18:07:00', '2017-11-10 20:07:00', '2017-11-14 20:07:00', '2017-11-21 20:07:00', '2017-12-03 18:07:00'),
    ('ordr00007olist55433', 'cust00042olist32601', 'delivered', '2017-06-09 18:46:00', '2017-06-10 13:46:00', '2017-06-12 13:46:00', '2017-06-15 13:46:00', '2017-07-03 18:46:00'),
    ('ordr00008olist63352', 'cust00023olist82138', 'shipped', '2018-08-21 13:58:00', '2018-08-23 01:58:00', '2018-08-25 01:58:00', NULL, '2018-09-12 13:58:00'),
    ('ordr00009olist71271', 'cust00056olist43468', 'delivered', '2018-02-06 19:58:00', '2018-02-07 09:58:00', '2018-02-09 09:58:00', '2018-02-25 09:58:00', '2018-03-02 19:58:00'),
    ('ordr00010olist79190', 'cust00038olist00925', 'delivered', '2018-04-22 08:57:00', '2018-04-22 17:57:00', '2018-04-24 17:57:00', '2018-04-30 17:57:00', '2018-05-15 08:57:00'),
    ('ordr00011olist87109', 'cust00004olist31676', 'shipped', '2018-05-28 09:22:00', '2018-05-29 05:22:00', '2018-06-02 05:22:00', NULL, '2018-06-18 09:22:00'),
    ('ordr00012olist95028', 'cust00018olist42543', 'delivered', '2018-08-21 12:02:00', '2018-08-22 02:02:00', '2018-08-26 02:02:00', '2018-09-02 02:02:00', '2018-09-13 12:02:00'),
    ('ordr00013olist02948', 'cust00050olist95953', 'delivered', '2018-05-13 16:10:00', '2018-05-14 23:10:00', '2018-05-18 23:10:00', '2018-05-23 23:10:00', '2018-06-07 16:10:00'),
    ('ordr00014olist10867', 'cust00012olist95028', 'delivered', '2018-02-27 20:22:00', '2018-02-27 21:22:00', '2018-03-03 21:22:00', '2018-03-09 21:22:00', '2018-03-29 20:22:00'),
    ('ordr00015olist18786', 'cust00033olist61329', 'delivered', '2018-05-21 12:15:00', '2018-05-22 22:15:00', '2018-05-23 22:15:00', '2018-06-09 22:15:00', '2018-06-04 12:15:00'),
    ('ordr00016olist26705', 'cust00051olist03873', 'delivered', '2018-04-30 19:43:00', '2018-05-01 04:43:00', '2018-05-03 04:43:00', '2018-05-10 04:43:00', '2018-05-26 19:43:00'),
    ('ordr00017olist34624', 'cust00038olist00925', 'delivered', '2017-10-23 16:58:00', '2017-10-24 08:58:00', '2017-10-26 08:58:00', '2017-11-10 08:58:00', '2017-11-22 16:58:00'),
    ('ordr00018olist42543', 'cust00011olist87109', 'delivered', '2017-01-01 10:52:00', '2017-01-01 13:52:00', '2017-01-02 13:52:00', '2017-01-15 13:52:00', '2017-01-18 10:52:00'),
    ('ordr00019olist50462', 'cust00039olist08844', 'delivered', '2018-07-25 09:35:00', '2018-07-26 04:35:00', '2018-07-29 04:35:00', '2018-08-10 04:35:00', '2018-08-20 09:35:00'),
    ('ordr00020olist58381', 'cust00023olist82138', 'delivered', '2018-03-31 10:48:00', '2018-03-31 19:48:00', '2018-04-01 19:48:00', '2018-04-11 19:48:00', '2018-04-25 10:48:00'),
    ('ordr00021olist66300', 'cust00036olist85086', 'delivered', '2017-04-18 14:57:00', '2017-04-19 19:57:00', '2017-04-23 19:57:00', '2017-05-02 19:57:00', '2017-05-07 14:57:00'),
    ('ordr00022olist74219', 'cust00001olist07919', 'delivered', '2018-07-29 22:21:00', '2018-07-30 07:21:00', '2018-08-02 07:21:00', '2018-08-19 07:21:00', '2018-08-22 22:21:00'),
    ('ordr00023olist82138', 'cust00026olist05896', 'shipped', '2018-03-29 10:38:00', '2018-03-30 14:38:00', '2018-04-03 14:38:00', NULL, '2018-04-17 10:38:00'),
    ('ordr00024olist90057', 'cust00012olist95028', 'delivered', '2018-08-27 18:57:00', '2018-08-28 11:57:00', '2018-08-31 11:57:00', '2018-09-05 11:57:00', '2018-09-22 18:57:00'),
    ('ordr00025olist97976', 'cust00001olist07919', 'delivered', '2017-10-24 19:07:00', '2017-10-25 10:07:00', '2017-10-28 10:07:00', '2017-11-13 10:07:00', '2017-11-08 19:07:00'),
    ('ordr00026olist05896', 'cust00037olist93005', 'shipped', '2017-01-06 11:53:00', '2017-01-07 19:53:00', '2017-01-11 19:53:00', NULL, '2017-02-01 11:53:00'),
    ('ordr00027olist13815', 'cust00027olist13815', 'delivered', '2016-10-09 14:03:00', '2016-10-10 09:03:00', '2016-10-12 09:03:00', '2016-10-20 09:03:00', '2016-11-08 14:03:00'),
    ('ordr00028olist21734', 'cust00014olist10867', 'delivered', '2018-02-12 22:42:00', '2018-02-14 10:42:00', '2018-02-17 10:42:00', '2018-02-20 10:42:00', '2018-03-07 22:42:00'),
    ('ordr00029olist29653', 'cust00021olist66300', 'delivered', '2017-04-01 18:31:00', '2017-04-02 13:31:00', '2017-04-03 13:31:00', '2017-04-15 13:31:00', '2017-04-29 18:31:00'),
    ('ordr00030olist37572', 'cust00040olist16763', 'delivered', '2018-05-17 22:26:00', '2018-05-19 00:26:00', '2018-05-23 00:26:00', '2018-06-05 00:26:00', '2018-06-04 22:26:00'),
    ('ordr00031olist45491', 'cust00014olist10867', 'processing', '2018-08-11 10:25:00', '2018-08-11 22:25:00', NULL, NULL, '2018-08-26 10:25:00'),
    ('ordr00032olist53410', 'cust00033olist61329', 'delivered', '2017-11-08 22:12:00', '2017-11-09 09:12:00', '2017-11-13 09:12:00', '2017-11-20 09:12:00', '2017-12-06 22:12:00'),
    ('ordr00033olist61329', 'cust00053olist19711', 'delivered', '2018-02-24 18:01:00', '2018-02-25 14:01:00', '2018-02-26 14:01:00', '2018-03-11 14:01:00', '2018-03-18 18:01:00'),
    ('ordr00034olist69248', 'cust00010olist79190', 'delivered', '2017-03-23 15:08:00', '2017-03-24 13:08:00', '2017-03-27 13:08:00', '2017-03-30 13:08:00', '2017-04-16 15:08:00'),
    ('ordr00035olist77167', 'cust00025olist97976', 'delivered', '2018-06-29 21:57:00', '2018-06-30 13:57:00', '2018-07-03 13:57:00', '2018-07-10 13:57:00', '2018-07-28 21:57:00'),
    ('ordr00036olist85086', 'cust00056olist43468', 'delivered', '2017-05-23 09:24:00', '2017-05-23 20:24:00', '2017-05-27 20:24:00', '2017-05-30 20:24:00', '2017-06-06 09:24:00'),
    ('ordr00037olist93005', 'cust00033olist61329', 'delivered', '2017-06-20 11:36:00', '2017-06-20 13:36:00', '2017-06-24 13:36:00', '2017-07-02 13:36:00', '2017-07-12 11:36:00'),
    ('ordr00038olist00925', 'cust00021olist66300', 'delivered', '2018-04-27 17:58:00', '2018-04-28 21:58:00', '2018-05-02 21:58:00', '2018-05-14 21:58:00', '2018-05-21 17:58:00'),
    ('ordr00039olist08844', 'cust00034olist69248', 'delivered', '2017-02-11 08:49:00', '2017-02-11 12:49:00', '2017-02-12 12:49:00', '2017-02-24 12:49:00', '2017-03-13 08:49:00'),
    ('ordr00040olist16763', 'cust00049olist88034', 'shipped', '2017-01-30 08:56:00', '2017-01-31 13:56:00', '2017-02-04 13:56:00', NULL, '2017-02-19 08:56:00'),
    ('ordr00041olist24682', 'cust00040olist16763', 'delivered', '2018-07-10 13:14:00', '2018-07-12 01:14:00', '2018-07-15 01:14:00', '2018-07-27 01:14:00', '2018-08-09 13:14:00'),
    ('ordr00042olist32601', 'cust00038olist00925', 'delivered', '2017-03-18 20:28:00', '2017-03-19 16:28:00', '2017-03-20 16:28:00', '2017-04-07 16:28:00', '2017-04-01 20:28:00'),
    ('ordr00043olist40520', 'cust00040olist16763', 'delivered', '2018-05-30 15:49:00', '2018-05-31 14:49:00', '2018-06-02 14:49:00', '2018-06-12 14:49:00', '2018-06-22 15:49:00'),
    ('ordr00044olist48439', 'cust00035olist77167', 'delivered', '2018-07-25 08:07:00', '2018-07-26 02:07:00', '2018-07-30 02:07:00', '2018-08-06 02:07:00', '2018-08-19 08:07:00'),
    ('ordr00045olist56358', 'cust00055olist35549', 'shipped', '2018-03-25 16:16:00', '2018-03-26 21:16:00', '2018-03-29 21:16:00', NULL, '2018-04-09 16:16:00'),
    ('ordr00046olist64277', 'cust00046olist64277', 'processing', '2017-01-20 15:19:00', '2017-01-20 20:19:00', NULL, NULL, '2017-02-03 15:19:00'),
    ('ordr00047olist72196', 'cust00039olist08844', 'delivered', '2018-03-01 18:41:00', '2018-03-01 20:41:00', '2018-03-05 20:41:00', '2018-03-16 20:41:00', '2018-03-15 18:41:00'),
    ('ordr00048olist80115', 'cust00045olist56358', 'delivered', '2016-10-11 09:07:00', '2016-10-12 00:07:00', '2016-10-14 00:07:00', '2016-10-25 00:07:00', '2016-10-30 09:07:00'),
    ('ordr00049olist88034', 'cust00055olist35549', 'delivered', '2018-06-05 14:36:00', '2018-06-05 21:36:00', '2018-06-09 21:36:00', '2018-06-19 21:36:00', '2018-06-29 14:36:00'),
    ('ordr00050olist95953', 'cust00045olist56358', 'shipped', '2017-12-23 18:44:00', '2017-12-24 13:44:00', '2017-12-25 13:44:00', NULL, '2018-01-20 18:44:00'),
    ('ordr00051olist03873', 'cust00022olist74219', 'delivered', '2017-01-06 20:31:00', '2017-01-07 02:31:00', '2017-01-10 02:31:00', '2017-01-17 02:31:00', '2017-01-27 20:31:00'),
    ('ordr00052olist11792', 'cust00046olist64277', 'delivered', '2017-07-29 08:58:00', '2017-07-29 16:58:00', '2017-08-01 16:58:00', '2017-08-12 16:58:00', '2017-08-17 08:58:00'),
    ('ordr00053olist19711', 'cust00036olist85086', 'delivered', '2017-01-06 16:28:00', '2017-01-07 18:28:00', '2017-01-11 18:28:00', '2017-01-22 18:28:00', '2017-02-03 16:28:00'),
    ('ordr00054olist27630', 'cust00048olist80115', 'delivered', '2017-01-30 09:48:00', '2017-01-30 16:48:00', '2017-02-03 16:48:00', '2017-02-14 16:48:00', '2017-02-26 09:48:00'),
    ('ordr00055olist35549', 'cust00022olist74219', 'delivered', '2017-10-06 17:12:00', '2017-10-07 22:12:00', '2017-10-11 22:12:00', '2017-10-17 22:12:00', '2017-10-29 17:12:00'),
    ('ordr00056olist43468', 'cust00046olist64277', 'delivered', '2018-03-26 20:54:00', '2018-03-27 11:54:00', '2018-03-30 11:54:00', '2018-04-11 11:54:00', '2018-04-20 20:54:00'),
    ('ordr00057olist51387', 'cust00032olist53410', 'delivered', '2016-11-04 16:15:00', '2016-11-05 02:15:00', '2016-11-06 02:15:00', '2016-11-21 02:15:00', '2016-11-27 16:15:00'),
    ('ordr00058olist59306', 'cust00027olist13815', 'delivered', '2018-02-03 08:29:00', '2018-02-04 02:29:00', '2018-02-08 02:29:00', '2018-02-25 02:29:00', '2018-02-26 08:29:00'),
    ('ordr00059olist67225', 'cust00006olist47514', 'canceled', '2018-05-22 14:22:00', NULL, NULL, NULL, '2018-06-07 14:22:00'),
    ('ordr00060olist75144', 'cust00032olist53410', 'delivered', '2016-11-23 09:56:00', '2016-11-24 01:56:00', '2016-11-26 01:56:00', '2016-12-11 01:56:00', '2016-12-22 09:56:00'),
    ('ordr00061olist83063', 'cust00025olist97976', 'delivered', '2018-05-11 12:16:00', '2018-05-12 12:16:00', '2018-05-15 12:16:00', '2018-05-19 12:16:00', '2018-06-03 12:16:00'),
    ('ordr00062olist90982', 'cust00013olist02948', 'delivered', '2017-06-09 15:26:00', '2017-06-10 11:26:00', '2017-06-11 11:26:00', '2017-06-28 11:26:00', '2017-06-27 15:26:00'),
    ('ordr00063olist98901', 'cust00037olist93005', 'delivered', '2017-04-04 14:59:00', '2017-04-05 21:59:00', '2017-04-06 21:59:00', '2017-04-16 21:59:00', '2017-05-01 14:59:00'),
    ('ordr00064olist06821', 'cust00046olist64277', 'delivered', '2017-01-04 17:41:00', '2017-01-05 21:41:00', '2017-01-09 21:41:00', '2017-01-14 21:41:00', '2017-02-01 17:41:00'),
    ('ordr00065olist14740', 'cust00007olist55433', 'delivered', '2018-03-20 15:34:00', '2018-03-21 07:34:00', '2018-03-23 07:34:00', '2018-04-05 07:34:00', '2018-04-18 15:34:00'),
    ('ordr00066olist22659', 'cust00053olist19711', 'delivered', '2018-03-13 12:16:00', '2018-03-14 06:16:00', '2018-03-18 06:16:00', '2018-04-01 06:16:00', '2018-04-04 12:16:00'),
    ('ordr00067olist30578', 'cust00006olist47514', 'delivered', '2018-01-08 18:07:00', '2018-01-09 16:07:00', '2018-01-13 16:07:00', '2018-01-16 16:07:00', '2018-02-06 18:07:00'),
    ('ordr00068olist38497', 'cust00008olist63352', 'delivered', '2017-07-09 11:29:00', '2017-07-10 20:29:00', '2017-07-14 20:29:00', '2017-07-28 20:29:00', '2017-07-25 11:29:00'),
    ('ordr00069olist46416', 'cust00036olist85086', 'shipped', '2018-03-03 08:13:00', '2018-03-04 15:13:00', '2018-03-07 15:13:00', NULL, '2018-04-01 08:13:00'),
    ('ordr00070olist54335', 'cust00035olist77167', 'delivered', '2018-03-13 13:27:00', '2018-03-14 17:27:00', '2018-03-17 17:27:00', '2018-03-28 17:27:00', '2018-03-28 13:27:00'),
    ('ordr00071olist62254', 'cust00045olist56358', 'delivered', '2017-02-02 12:45:00', '2017-02-03 15:45:00', '2017-02-06 15:45:00', '2017-02-11 15:45:00', '2017-02-20 12:45:00'),
    ('ordr00072olist70173', 'cust00047olist72196', 'delivered', '2017-10-24 13:58:00', '2017-10-25 10:58:00', '2017-10-27 10:58:00', '2017-11-10 10:58:00', '2017-11-16 13:58:00'),
    ('ordr00073olist78092', 'cust00056olist43468', 'delivered', '2017-03-17 17:02:00', '2017-03-17 22:02:00', '2017-03-19 22:02:00', '2017-03-22 22:02:00', '2017-04-01 17:02:00'),
    ('ordr00074olist86011', 'cust00015olist18786', 'delivered', '2018-07-06 10:56:00', '2018-07-07 19:56:00', '2018-07-08 19:56:00', '2018-07-13 19:56:00', '2018-07-21 10:56:00'),
    ('ordr00075olist93930', 'cust00051olist03873', 'delivered', '2017-04-08 11:09:00', '2017-04-09 16:09:00', '2017-04-10 16:09:00', '2017-04-26 16:09:00', '2017-05-06 11:09:00'),
    ('ordr00076olist01850', 'cust00014olist10867', 'shipped', '2018-04-17 14:31:00', '2018-04-17 23:31:00', '2018-04-19 23:31:00', NULL, '2018-05-05 14:31:00'),
    ('ordr00077olist09769', 'cust00045olist56358', 'delivered', '2018-01-21 15:23:00', '2018-01-21 20:23:00', '2018-01-22 20:23:00', '2018-02-05 20:23:00', '2018-02-06 15:23:00'),
    ('ordr00078olist17688', 'cust00027olist13815', 'delivered', '2017-03-26 10:15:00', '2017-03-27 17:15:00', '2017-03-31 17:15:00', '2017-04-09 17:15:00', '2017-04-24 10:15:00'),
    ('ordr00079olist25607', 'cust00015olist18786', 'processing', '2017-07-01 22:29:00', '2017-07-03 02:29:00', NULL, NULL, '2017-07-16 22:29:00'),
    ('ordr00080olist33526', 'cust00015olist18786', 'delivered', '2017-05-21 12:03:00', '2017-05-21 23:03:00', '2017-05-22 23:03:00', '2017-05-29 23:03:00', '2017-06-15 12:03:00'),
    ('ordr00081olist41445', 'cust00022olist74219', 'delivered', '2018-07-18 17:42:00', '2018-07-19 13:42:00', '2018-07-23 13:42:00', '2018-07-29 13:42:00', '2018-08-12 17:42:00'),
    ('ordr00082olist49364', 'cust00026olist05896', 'delivered', '2017-09-08 21:33:00', '2017-09-09 23:33:00', '2017-09-12 23:33:00', '2017-09-27 23:33:00', '2017-09-22 21:33:00'),
    ('ordr00083olist57283', 'cust00022olist74219', 'delivered', '2018-04-09 17:10:00', '2018-04-10 06:10:00', '2018-04-14 06:10:00', '2018-04-18 06:10:00', '2018-04-29 17:10:00'),
    ('ordr00084olist65202', 'cust00021olist66300', 'processing', '2018-08-27 09:00:00', '2018-08-28 21:00:00', NULL, NULL, '2018-09-18 09:00:00'),
    ('ordr00085olist73121', 'cust00048olist80115', 'delivered', '2017-01-07 18:35:00', '2017-01-08 11:35:00', '2017-01-10 11:35:00', '2017-01-26 11:35:00', '2017-01-25 18:35:00'),
    ('ordr00086olist81040', 'cust00019olist50462', 'invoiced', '2018-05-11 14:08:00', '2018-05-11 23:08:00', NULL, NULL, '2018-05-27 14:08:00'),
    ('ordr00087olist88959', 'cust00053olist19711', 'delivered', '2018-01-19 15:39:00', '2018-01-19 22:39:00', '2018-01-20 22:39:00', '2018-02-03 22:39:00', '2018-02-09 15:39:00'),
    ('ordr00088olist96878', 'cust00052olist11792', 'delivered', '2018-01-10 11:11:00', '2018-01-11 09:11:00', '2018-01-14 09:11:00', '2018-01-26 09:11:00', '2018-01-24 11:11:00'),
    ('ordr00089olist04798', 'cust00053olist19711', 'delivered', '2017-10-01 13:29:00', '2017-10-02 12:29:00', '2017-10-06 12:29:00', '2017-10-23 12:29:00', '2017-10-29 13:29:00'),
    ('ordr00090olist12717', 'cust00023olist82138', 'delivered', '2018-04-12 13:05:00', '2018-04-13 19:05:00', '2018-04-17 19:05:00', '2018-05-02 19:05:00', '2018-04-27 13:05:00'),
    ('ordr00091olist20636', 'cust00027olist13815', 'delivered', '2017-01-22 16:40:00', '2017-01-23 17:40:00', '2017-01-25 17:40:00', '2017-02-11 17:40:00', '2017-02-09 16:40:00'),
    ('ordr00092olist28555', 'cust00012olist95028', 'delivered', '2018-05-05 17:33:00', '2018-05-06 21:33:00', '2018-05-07 21:33:00', '2018-05-23 21:33:00', '2018-05-20 17:33:00'),
    ('ordr00093olist36474', 'cust00013olist02948', 'delivered', '2016-11-21 12:03:00', '2016-11-21 19:03:00', '2016-11-24 19:03:00', '2016-12-08 19:03:00', '2016-12-17 12:03:00'),
    ('ordr00094olist44393', 'cust00016olist26705', 'processing', '2017-05-02 21:22:00', '2017-05-03 11:22:00', NULL, NULL, '2017-05-19 21:22:00'),
    ('ordr00095olist52312', 'cust00030olist37572', 'delivered', '2016-10-31 18:37:00', '2016-11-01 16:37:00', '2016-11-04 16:37:00', '2016-11-20 16:37:00', '2016-11-15 18:37:00'),
    ('ordr00096olist60231', 'cust00056olist43468', 'shipped', '2017-10-01 12:14:00', '2017-10-02 04:14:00', '2017-10-03 04:14:00', NULL, '2017-10-21 12:14:00'),
    ('ordr00097olist68150', 'cust00038olist00925', 'shipped', '2017-08-11 17:34:00', '2017-08-13 02:34:00', '2017-08-16 02:34:00', NULL, '2017-09-06 17:34:00'),
    ('ordr00098olist76069', 'cust00041olist24682', 'delivered', '2017-11-20 15:45:00', '2017-11-21 22:45:00', '2017-11-23 22:45:00', '2017-12-06 22:45:00', '2017-12-09 15:45:00'),
    ('ordr00099olist83988', 'cust00042olist32601', 'delivered', '2018-01-16 13:13:00', '2018-01-16 16:13:00', '2018-01-20 16:13:00', '2018-02-06 16:13:00', '2018-02-06 13:13:00'),
    ('ordr00100olist91907', 'cust00056olist43468', 'delivered', '2017-03-25 10:27:00', '2017-03-26 11:27:00', '2017-03-30 11:27:00', '2017-04-07 11:27:00', '2017-04-20 10:27:00'),
    ('ordr00101olist99826', 'cust00023olist82138', 'delivered', '2018-02-04 15:22:00', '2018-02-05 08:22:00', '2018-02-07 08:22:00', '2018-02-13 08:22:00', '2018-02-27 15:22:00'),
    ('ordr00102olist07746', 'cust00041olist24682', 'delivered', '2017-03-24 09:21:00', '2017-03-25 10:21:00', '2017-03-26 10:21:00', '2017-04-05 10:21:00', '2017-04-19 09:21:00'),
    ('ordr00103olist15665', 'cust00007olist55433', 'delivered', '2018-08-18 08:06:00', '2018-08-19 04:06:00', '2018-08-21 04:06:00', '2018-09-02 04:06:00', '2018-09-12 08:06:00'),
    ('ordr00104olist23584', 'cust00056olist43468', 'delivered', '2018-03-28 20:50:00', '2018-03-29 06:50:00', '2018-03-31 06:50:00', '2018-04-06 06:50:00', '2018-04-24 20:50:00'),
    ('ordr00105olist31503', 'cust00039olist08844', 'delivered', '2018-01-30 22:29:00', '2018-02-01 05:29:00', '2018-02-04 05:29:00', '2018-02-19 05:29:00', '2018-02-28 22:29:00'),
    ('ordr00106olist39422', 'cust00014olist10867', 'shipped', '2018-07-08 09:08:00', '2018-07-08 11:08:00', '2018-07-11 11:08:00', NULL, '2018-07-22 09:08:00'),
    ('ordr00107olist47341', 'cust00008olist63352', 'delivered', '2017-12-29 21:10:00', '2017-12-30 19:10:00', '2018-01-01 19:10:00', '2018-01-06 19:10:00', '2018-01-20 21:10:00'),
    ('ordr00108olist55260', 'cust00029olist29653', 'delivered', '2018-01-16 12:25:00', '2018-01-17 13:25:00', '2018-01-19 13:25:00', '2018-01-30 13:25:00', '2018-01-31 12:25:00'),
    ('ordr00109olist63179', 'cust00001olist07919', 'delivered', '2018-02-01 18:20:00', '2018-02-02 11:20:00', '2018-02-04 11:20:00', '2018-02-07 11:20:00', '2018-03-02 18:20:00'),
    ('ordr00110olist71098', 'cust00010olist79190', 'delivered', '2018-07-12 19:28:00', '2018-07-13 20:28:00', '2018-07-16 20:28:00', '2018-07-30 20:28:00', '2018-07-26 19:28:00'),
    ('ordr00111olist79017', 'cust00047olist72196', 'delivered', '2017-06-22 12:03:00', '2017-06-22 23:03:00', '2017-06-26 23:03:00', '2017-06-29 23:03:00', '2017-07-22 12:03:00'),
    ('ordr00112olist86936', 'cust00004olist31676', 'processing', '2018-08-01 21:42:00', '2018-08-03 05:42:00', NULL, NULL, '2018-08-27 21:42:00'),
    ('ordr00113olist94855', 'cust00046olist64277', 'delivered', '2017-03-24 20:36:00', '2017-03-25 06:36:00', '2017-03-26 06:36:00', '2017-04-03 06:36:00', '2017-04-17 20:36:00'),
    ('ordr00114olist02775', 'cust00051olist03873', 'delivered', '2018-02-20 10:16:00', '2018-02-21 18:16:00', '2018-02-23 18:16:00', '2018-02-27 18:16:00', '2018-03-10 10:16:00'),
    ('ordr00115olist10694', 'cust00048olist80115', 'delivered', '2017-06-24 10:08:00', '2017-06-24 17:08:00', '2017-06-28 17:08:00', '2017-07-14 17:08:00', '2017-07-11 10:08:00'),
    ('ordr00116olist18613', 'cust00009olist71271', 'delivered', '2018-02-18 19:22:00', '2018-02-19 20:22:00', '2018-02-20 20:22:00', '2018-02-23 20:22:00', '2018-03-08 19:22:00'),
    ('ordr00117olist26532', 'cust00051olist03873', 'delivered', '2017-06-08 13:20:00', '2017-06-09 04:20:00', '2017-06-10 04:20:00', '2017-06-20 04:20:00', '2017-06-22 13:20:00'),
    ('ordr00118olist34451', 'cust00032olist53410', 'shipped', '2017-06-27 11:17:00', '2017-06-28 07:17:00', '2017-06-29 07:17:00', NULL, '2017-07-27 11:17:00'),
    ('ordr00119olist42370', 'cust00037olist93005', 'delivered', '2017-02-21 12:59:00', '2017-02-22 18:59:00', '2017-02-24 18:59:00', '2017-03-07 18:59:00', '2017-03-19 12:59:00'),
    ('ordr00120olist50289', 'cust00020olist58381', 'delivered', '2016-11-11 10:48:00', '2016-11-11 16:48:00', '2016-11-15 16:48:00', '2016-11-20 16:48:00', '2016-12-06 10:48:00'),
    ('ordr00121olist58208', 'cust00012olist95028', 'delivered', '2018-05-26 12:13:00', '2018-05-28 00:13:00', '2018-05-30 00:13:00', '2018-06-10 00:13:00', '2018-06-11 12:13:00'),
    ('ordr00122olist66127', 'cust00038olist00925', 'canceled', '2017-07-23 22:18:00', NULL, NULL, NULL, '2017-08-13 22:18:00'),
    ('ordr00123olist74046', 'cust00017olist34624', 'delivered', '2017-02-06 21:15:00', '2017-02-07 11:15:00', '2017-02-08 11:15:00', '2017-02-17 11:15:00', '2017-02-22 21:15:00'),
    ('ordr00124olist81965', 'cust00047olist72196', 'processing', '2018-01-03 09:59:00', '2018-01-04 10:59:00', NULL, NULL, '2018-01-17 09:59:00'),
    ('ordr00125olist89884', 'cust00045olist56358', 'delivered', '2017-12-07 22:37:00', '2017-12-08 14:37:00', '2017-12-10 14:37:00', '2017-12-20 14:37:00', '2017-12-24 22:37:00'),
    ('ordr00126olist97803', 'cust00037olist93005', 'delivered', '2017-07-03 18:27:00', '2017-07-03 21:27:00', '2017-07-05 21:27:00', '2017-07-11 21:27:00', '2017-07-29 18:27:00'),
    ('ordr00127olist05723', 'cust00045olist56358', 'delivered', '2018-02-02 15:05:00', '2018-02-02 22:05:00', '2018-02-06 22:05:00', '2018-02-22 22:05:00', '2018-03-03 15:05:00'),
    ('ordr00128olist13642', 'cust00034olist69248', 'delivered', '2018-06-01 21:28:00', '2018-06-02 19:28:00', '2018-06-04 19:28:00', '2018-06-10 19:28:00', '2018-06-29 21:28:00'),
    ('ordr00129olist21561', 'cust00030olist37572', 'delivered', '2017-10-17 11:01:00', '2017-10-18 20:01:00', '2017-10-22 20:01:00', '2017-11-08 20:01:00', '2017-11-12 11:01:00'),
    ('ordr00130olist29480', 'cust00055olist35549', 'delivered', '2018-08-05 10:14:00', '2018-08-06 08:14:00', '2018-08-10 08:14:00', '2018-08-21 08:14:00', '2018-08-29 10:14:00'),
    ('ordr00131olist37399', 'cust00026olist05896', 'delivered', '2018-03-13 22:21:00', '2018-03-15 01:21:00', '2018-03-19 01:21:00', '2018-03-31 01:21:00', '2018-04-12 22:21:00'),
    ('ordr00132olist45318', 'cust00030olist37572', 'delivered', '2018-06-25 14:09:00', '2018-06-25 19:09:00', '2018-06-26 19:09:00', '2018-07-06 19:09:00', '2018-07-14 14:09:00'),
    ('ordr00133olist53237', 'cust00056olist43468', 'delivered', '2017-01-09 09:17:00', '2017-01-09 10:17:00', '2017-01-11 10:17:00', '2017-01-17 10:17:00', '2017-01-28 09:17:00'),
    ('ordr00134olist61156', 'cust00005olist39595', 'delivered', '2018-06-06 11:45:00', '2018-06-07 05:45:00', '2018-06-11 05:45:00', '2018-06-16 05:45:00', '2018-07-01 11:45:00'),
    ('ordr00135olist69075', 'cust00027olist13815', 'delivered', '2018-04-09 18:30:00', '2018-04-10 12:30:00', '2018-04-12 12:30:00', '2018-04-20 12:30:00', '2018-05-07 18:30:00'),
    ('ordr00136olist76994', 'cust00017olist34624', 'delivered', '2017-02-20 19:35:00', '2017-02-21 04:35:00', '2017-02-22 04:35:00', '2017-03-04 04:35:00', '2017-03-21 19:35:00'),
    ('ordr00137olist84913', 'cust00015olist18786', 'delivered', '2018-01-04 10:36:00', '2018-01-05 07:36:00', '2018-01-09 07:36:00', '2018-01-24 07:36:00', '2018-01-28 10:36:00'),
    ('ordr00138olist92832', 'cust00015olist18786', 'delivered', '2018-02-16 14:24:00', '2018-02-18 01:24:00', '2018-02-21 01:24:00', '2018-03-11 01:24:00', '2018-03-17 14:24:00'),
    ('ordr00139olist00752', 'cust00032olist53410', 'invoiced', '2017-05-31 17:18:00', '2017-06-01 10:18:00', NULL, NULL, '2017-06-29 17:18:00'),
    ('ordr00140olist08671', 'cust00035olist77167', 'delivered', '2018-04-22 17:31:00', '2018-04-24 01:31:00', '2018-04-28 01:31:00', '2018-05-05 01:31:00', '2018-05-20 17:31:00'),
    ('ordr00141olist16590', 'cust00056olist43468', 'delivered', '2017-12-13 13:10:00', '2017-12-14 17:10:00', '2017-12-17 17:10:00', '2017-12-22 17:10:00', '2018-01-04 13:10:00'),
    ('ordr00142olist24509', 'cust00034olist69248', 'delivered', '2017-05-13 18:47:00', '2017-05-14 11:47:00', '2017-05-15 11:47:00', '2017-05-18 11:47:00', '2017-06-04 18:47:00'),
    ('ordr00143olist32428', 'cust00037olist93005', 'delivered', '2018-05-23 21:29:00', '2018-05-25 05:29:00', '2018-05-27 05:29:00', '2018-06-12 05:29:00', '2018-06-06 21:29:00'),
    ('ordr00144olist40347', 'cust00004olist31676', 'delivered', '2018-07-24 21:15:00', '2018-07-25 18:15:00', '2018-07-26 18:15:00', '2018-08-07 18:15:00', '2018-08-09 21:15:00'),
    ('ordr00145olist48266', 'cust00006olist47514', 'processing', '2018-02-21 11:24:00', '2018-02-22 06:24:00', NULL, NULL, '2018-03-21 11:24:00'),
    ('ordr00146olist56185', 'cust00018olist42543', 'delivered', '2017-10-29 09:21:00', '2017-10-30 14:21:00', '2017-11-03 14:21:00', '2017-11-17 14:21:00', '2017-11-24 09:21:00'),
    ('ordr00147olist64104', 'cust00044olist48439', 'delivered', '2018-05-03 09:39:00', '2018-05-04 12:39:00', '2018-05-07 12:39:00', '2018-05-19 12:39:00', '2018-05-18 09:39:00'),
    ('ordr00148olist72023', 'cust00051olist03873', 'delivered', '2017-04-16 09:59:00', '2017-04-17 15:59:00', '2017-04-18 15:59:00', '2017-05-02 15:59:00', '2017-05-08 09:59:00'),
    ('ordr00149olist79942', 'cust00023olist82138', 'delivered', '2018-04-14 22:50:00', '2018-04-16 04:50:00', '2018-04-18 04:50:00', '2018-04-24 04:50:00', '2018-04-30 22:50:00'),
    ('ordr00150olist87861', 'cust00018olist42543', 'delivered', '2017-08-11 09:46:00', '2017-08-11 13:46:00', '2017-08-13 13:46:00', '2017-08-16 13:46:00', '2017-09-02 09:46:00');

INSERT INTO olist_order_items (order_id, order_item_id, product_id, seller_id, shipping_limit_date, price, freight_value) VALUES
    ('ordr00001olist07919', 1, 'prod00004olist31676', 'sell00007olist55433', '2017-12-10 15:56:00', 379.17, 38.67),
    ('ordr00002olist15838', 1, 'prod00016olist26705', 'sell00005olist39595', '2018-04-13 18:40:00', 87.84, 26.13),
    ('ordr00003olist23757', 1, 'prod00016olist26705', 'sell00010olist79190', '2018-06-17 08:08:00', 87.84, 33.36),
    ('ordr00004olist31676', 1, 'prod00006olist47514', 'sell00006olist47514', '2017-06-20 11:40:00', 59.18, 44.18),
    ('ordr00005olist39595', 1, 'prod00002olist15838', 'sell00006olist47514', '2017-09-03 13:27:00', 75.57, 22.81),
    ('ordr00006olist47514', 1, 'prod00012olist95028', 'sell00003olist23757', '2017-11-15 18:07:00', 126.82, 45.66),
    ('ordr00007olist55433', 1, 'prod00003olist23757', 'sell00012olist95028', '2017-06-15 18:46:00', 135.59, 32.6),
    ('ordr00008olist63352', 1, 'prod00004olist31676', 'sell00002olist15838', '2018-08-27 13:58:00', 379.17, 46.73),
    ('ordr00009olist71271', 1, 'prod00013olist02948', 'sell00008olist63352', '2018-02-12 19:58:00', 83.16, 16.02),
    ('ordr00010olist79190', 1, 'prod00016olist26705', 'sell00010olist79190', '2018-04-28 08:57:00', 87.84, 27.62),
    ('ordr00011olist87109', 1, 'prod00018olist42543', 'sell00011olist87109', '2018-06-03 09:22:00', 99.41, 20.18),
    ('ordr00012olist95028', 1, 'prod00004olist31676', 'sell00005olist39595', '2018-08-27 12:02:00', 379.17, 41.94),
    ('ordr00013olist02948', 1, 'prod00011olist87109', 'sell00009olist71271', '2018-05-19 16:10:00', 59.88, 33.55),
    ('ordr00014olist10867', 1, 'prod00005olist39595', 'sell00011olist87109', '2018-03-05 20:22:00', 391.41, 13.26),
    ('ordr00014olist10867', 2, 'prod00011olist87109', 'sell00010olist79190', '2018-03-05 20:22:00', 59.88, 46.8),
    ('ordr00015olist18786', 1, 'prod00002olist15838', 'sell00002olist15838', '2018-05-27 12:15:00', 75.57, 44.6),
    ('ordr00016olist26705', 1, 'prod00007olist55433', 'sell00007olist55433', '2018-05-06 19:43:00', 212.01, 47.85),
    ('ordr00017olist34624', 1, 'prod00007olist55433', 'sell00007olist55433', '2017-10-29 16:58:00', 212.01, 29.14),
    ('ordr00018olist42543', 1, 'prod00006olist47514', 'sell00010olist79190', '2017-01-07 10:52:00', 59.18, 22.93),
    ('ordr00019olist50462', 1, 'prod00014olist10867', 'sell00003olist23757', '2018-07-31 09:35:00', 383.01, 27.75),
    ('ordr00020olist58381', 1, 'prod00014olist10867', 'sell00010olist79190', '2018-04-06 10:48:00', 383.01, 19.29),
    ('ordr00020olist58381', 2, 'prod00003olist23757', 'sell00012olist95028', '2018-04-06 10:48:00', 135.59, 16.83),
    ('ordr00021olist66300', 1, 'prod00008olist63352', 'sell00009olist71271', '2017-04-24 14:57:00', 26.33, 29.73),
    ('ordr00022olist74219', 1, 'prod00009olist71271', 'sell00006olist47514', '2018-08-04 22:21:00', 56.1, 16.07),
    ('ordr00022olist74219', 2, 'prod00005olist39595', 'sell00010olist79190', '2018-08-04 22:21:00', 391.41, 43.45),
    ('ordr00023olist82138', 1, 'prod00016olist26705', 'sell00010olist79190', '2018-04-04 10:38:00', 87.84, 12.83),
    ('ordr00024olist90057', 1, 'prod00008olist63352', 'sell00003olist23757', '2018-09-02 18:57:00', 26.33, 24.6),
    ('ordr00025olist97976', 1, 'prod00010olist79190', 'sell00011olist87109', '2017-10-30 19:07:00', 107.68, 11.51),
    ('ordr00026olist05896', 1, 'prod00005olist39595', 'sell00008olist63352', '2017-01-12 11:53:00', 391.41, 15.81),
    ('ordr00027olist13815', 1, 'prod00013olist02948', 'sell00002olist15838', '2016-10-15 14:03:00', 83.16, 20.98),
    ('ordr00028olist21734', 1, 'prod00008olist63352', 'sell00005olist39595', '2018-02-18 22:42:00', 26.33, 16.6),
    ('ordr00029olist29653', 1, 'prod00010olist79190', 'sell00002olist15838', '2017-04-07 18:31:00', 107.68, 17.66),
    ('ordr00029olist29653', 2, 'prod00008olist63352', 'sell00002olist15838', '2017-04-07 18:31:00', 26.33, 48.46),
    ('ordr00030olist37572', 1, 'prod00007olist55433', 'sell00012olist95028', '2018-05-23 22:26:00', 212.01, 30.04),
    ('ordr00031olist45491', 1, 'prod00004olist31676', 'sell00012olist95028', '2018-08-17 10:25:00', 379.17, 37.41),
    ('ordr00032olist53410', 1, 'prod00017olist34624', 'sell00004olist31676', '2017-11-14 22:12:00', 94.1, 47.57),
    ('ordr00033olist61329', 1, 'prod00014olist10867', 'sell00001olist07919', '2018-03-02 18:01:00', 383.01, 46.86),
    ('ordr00033olist61329', 2, 'prod00010olist79190', 'sell00010olist79190', '2018-03-02 18:01:00', 107.68, 36.94),
    ('ordr00034olist69248', 1, 'prod00009olist71271', 'sell00003olist23757', '2017-03-29 15:08:00', 56.1, 18.46),
    ('ordr00035olist77167', 1, 'prod00001olist07919', 'sell00006olist47514', '2018-07-05 21:57:00', 54.63, 15.85),
    ('ordr00036olist85086', 1, 'prod00007olist55433', 'sell00006olist47514', '2017-05-29 09:24:00', 212.01, 34.87),
    ('ordr00036olist85086', 2, 'prod00002olist15838', 'sell00011olist87109', '2017-05-29 09:24:00', 75.57, 44.84),
    ('ordr00037olist93005', 1, 'prod00002olist15838', 'sell00006olist47514', '2017-06-26 11:36:00', 75.57, 31.37),
    ('ordr00038olist00925', 1, 'prod00004olist31676', 'sell00002olist15838', '2018-05-03 17:58:00', 379.17, 46.75),
    ('ordr00039olist08844', 1, 'prod00009olist71271', 'sell00010olist79190', '2017-02-17 08:49:00', 56.1, 40.96),
    ('ordr00040olist16763', 1, 'prod00018olist42543', 'sell00004olist31676', '2017-02-05 08:56:00', 99.41, 37.75),
    ('ordr00041olist24682', 1, 'prod00003olist23757', 'sell00011olist87109', '2018-07-16 13:14:00', 135.59, 13.75),
    ('ordr00042olist32601', 1, 'prod00005olist39595', 'sell00005olist39595', '2017-03-24 20:28:00', 391.41, 31.79),
    ('ordr00043olist40520', 1, 'prod00001olist07919', 'sell00010olist79190', '2018-06-05 15:49:00', 54.63, 28.36),
    ('ordr00044olist48439', 1, 'prod00004olist31676', 'sell00004olist31676', '2018-07-31 08:07:00', 379.17, 19.82),
    ('ordr00045olist56358', 1, 'prod00002olist15838', 'sell00005olist39595', '2018-03-31 16:16:00', 75.57, 17.41),
    ('ordr00046olist64277', 1, 'prod00016olist26705', 'sell00010olist79190', '2017-01-26 15:19:00', 87.84, 23.8),
    ('ordr00047olist72196', 1, 'prod00002olist15838', 'sell00010olist79190', '2018-03-07 18:41:00', 75.57, 14.34),
    ('ordr00048olist80115', 1, 'prod00011olist87109', 'sell00008olist63352', '2016-10-17 09:07:00', 59.88, 44.27),
    ('ordr00049olist88034', 1, 'prod00007olist55433', 'sell00010olist79190', '2018-06-11 14:36:00', 212.01, 34.2),
    ('ordr00050olist95953', 1, 'prod00015olist18786', 'sell00002olist15838', '2017-12-29 18:44:00', 441.75, 21.72),
    ('ordr00051olist03873', 1, 'prod00018olist42543', 'sell00001olist07919', '2017-01-12 20:31:00', 99.41, 28.02),
    ('ordr00052olist11792', 1, 'prod00015olist18786', 'sell00007olist55433', '2017-08-04 08:58:00', 441.75, 35.25),
    ('ordr00053olist19711', 1, 'prod00010olist79190', 'sell00004olist31676', '2017-01-12 16:28:00', 107.68, 35.11),
    ('ordr00054olist27630', 1, 'prod00005olist39595', 'sell00005olist39595', '2017-02-05 09:48:00', 391.41, 17.58),
    ('ordr00054olist27630', 2, 'prod00017olist34624', 'sell00005olist39595', '2017-02-05 09:48:00', 94.1, 27.1),
    ('ordr00055olist35549', 1, 'prod00001olist07919', 'sell00007olist55433', '2017-10-12 17:12:00', 54.63, 36.43),
    ('ordr00056olist43468', 1, 'prod00007olist55433', 'sell00010olist79190', '2018-04-01 20:54:00', 212.01, 29.61),
    ('ordr00057olist51387', 1, 'prod00006olist47514', 'sell00012olist95028', '2016-11-10 16:15:00', 59.18, 18.38),
    ('ordr00058olist59306', 1, 'prod00014olist10867', 'sell00009olist71271', '2018-02-09 08:29:00', 383.01, 30.02),
    ('ordr00058olist59306', 2, 'prod00013olist02948', 'sell00009olist71271', '2018-02-09 08:29:00', 83.16, 40.66),
    ('ordr00059olist67225', 1, 'prod00015olist18786', 'sell00008olist63352', '2018-05-28 14:22:00', 441.75, 20.6),
    ('ordr00059olist67225', 2, 'prod00001olist07919', 'sell00011olist87109', '2018-05-28 14:22:00', 54.63, 24.63),
    ('ordr00060olist75144', 1, 'prod00006olist47514', 'sell00002olist15838', '2016-11-29 09:56:00', 59.18, 44.9),
    ('ordr00060olist75144', 2, 'prod00003olist23757', 'sell00007olist55433', '2016-11-29 09:56:00', 135.59, 27.32),
    ('ordr00061olist83063', 1, 'prod00016olist26705', 'sell00012olist95028', '2018-05-17 12:16:00', 87.84, 34.32),
    ('ordr00061olist83063', 2, 'prod00007olist55433', 'sell00003olist23757', '2018-05-17 12:16:00', 212.01, 28.66),
    ('ordr00062olist90982', 1, 'prod00016olist26705', 'sell00012olist95028', '2017-06-15 15:26:00', 87.84, 45.56),
    ('ordr00063olist98901', 1, 'prod00007olist55433', 'sell00003olist23757', '2017-04-10 14:59:00', 212.01, 11.95),
    ('ordr00064olist06821', 1, 'prod00008olist63352', 'sell00001olist07919', '2017-01-10 17:41:00', 26.33, 27.96),
    ('ordr00065olist14740', 1, 'prod00007olist55433', 'sell00001olist07919', '2018-03-26 15:34:00', 212.01, 42.32),
    ('ordr00066olist22659', 1, 'prod00006olist47514', 'sell00012olist95028', '2018-03-19 12:16:00', 59.18, 22.52),
    ('ordr00067olist30578', 1, 'prod00003olist23757', 'sell00008olist63352', '2018-01-14 18:07:00', 135.59, 15.17),
    ('ordr00068olist38497', 1, 'prod00001olist07919', 'sell00004olist31676', '2017-07-15 11:29:00', 54.63, 36.08),
    ('ordr00069olist46416', 1, 'prod00016olist26705', 'sell00007olist55433', '2018-03-09 08:13:00', 87.84, 47.18),
    ('ordr00070olist54335', 1, 'prod00007olist55433', 'sell00010olist79190', '2018-03-19 13:27:00', 212.01, 31.73),
    ('ordr00071olist62254', 1, 'prod00015olist18786', 'sell00008olist63352', '2017-02-08 12:45:00', 441.75, 16.63),
    ('ordr00072olist70173', 1, 'prod00013olist02948', 'sell00006olist47514', '2017-10-30 13:58:00', 83.16, 32.67),
    ('ordr00072olist70173', 2, 'prod00015olist18786', 'sell00007olist55433', '2017-10-30 13:58:00', 441.75, 36.24),
    ('ordr00073olist78092', 1, 'prod00003olist23757', 'sell00011olist87109', '2017-03-23 17:02:00', 135.59, 42.36),
    ('ordr00074olist86011', 1, 'prod00014olist10867', 'sell00012olist95028', '2018-07-12 10:56:00', 383.01, 41.45),
    ('ordr00075olist93930', 1, 'prod00014olist10867', 'sell00012olist95028', '2017-04-14 11:09:00', 383.01, 42.65),
    ('ordr00075olist93930', 2, 'prod00011olist87109', 'sell00003olist23757', '2017-04-14 11:09:00', 59.88, 39.85),
    ('ordr00076olist01850', 1, 'prod00015olist18786', 'sell00002olist15838', '2018-04-23 14:31:00', 441.75, 42.77),
    ('ordr00077olist09769', 1, 'prod00007olist55433', 'sell00005olist39595', '2018-01-27 15:23:00', 212.01, 26.99),
    ('ordr00078olist17688', 1, 'prod00016olist26705', 'sell00002olist15838', '2017-04-01 10:15:00', 87.84, 36.3),
    ('ordr00079olist25607', 1, 'prod00013olist02948', 'sell00011olist87109', '2017-07-07 22:29:00', 83.16, 35.22),
    ('ordr00080olist33526', 1, 'prod00013olist02948', 'sell00011olist87109', '2017-05-27 12:03:00', 83.16, 28.67),
    ('ordr00081olist41445', 1, 'prod00004olist31676', 'sell00007olist55433', '2018-07-24 17:42:00', 379.17, 22.64),
    ('ordr00082olist49364', 1, 'prod00002olist15838', 'sell00008olist63352', '2017-09-14 21:33:00', 75.57, 35.5),
    ('ordr00083olist57283', 1, 'prod00009olist71271', 'sell00004olist31676', '2018-04-15 17:10:00', 56.1, 47.35),
    ('ordr00084olist65202', 1, 'prod00013olist02948', 'sell00012olist95028', '2018-09-02 09:00:00', 83.16, 28.83),
    ('ordr00084olist65202', 2, 'prod00016olist26705', 'sell00004olist31676', '2018-09-02 09:00:00', 87.84, 29.85),
    ('ordr00085olist73121', 1, 'prod00015olist18786', 'sell00002olist15838', '2017-01-13 18:35:00', 441.75, 48.89),
    ('ordr00086olist81040', 1, 'prod00017olist34624', 'sell00009olist71271', '2018-05-17 14:08:00', 94.1, 39.95),
    ('ordr00087olist88959', 1, 'prod00002olist15838', 'sell00003olist23757', '2018-01-25 15:39:00', 75.57, 11.81),
    ('ordr00088olist96878', 1, 'prod00004olist31676', 'sell00010olist79190', '2018-01-16 11:11:00', 379.17, 28.99),
    ('ordr00089olist04798', 1, 'prod00017olist34624', 'sell00005olist39595', '2017-10-07 13:29:00', 94.1, 37.92),
    ('ordr00090olist12717', 1, 'prod00016olist26705', 'sell00010olist79190', '2018-04-18 13:05:00', 87.84, 43.76),
    ('ordr00091olist20636', 1, 'prod00001olist07919', 'sell00012olist95028', '2017-01-28 16:40:00', 54.63, 46.2),
    ('ordr00092olist28555', 1, 'prod00015olist18786', 'sell00002olist15838', '2018-05-11 17:33:00', 441.75, 39.79),
    ('ordr00093olist36474', 1, 'prod00002olist15838', 'sell00009olist71271', '2016-11-27 12:03:00', 75.57, 40.78),
    ('ordr00094olist44393', 1, 'prod00013olist02948', 'sell00012olist95028', '2017-05-08 21:22:00', 83.16, 40.76),
    ('ordr00095olist52312', 1, 'prod00004olist31676', 'sell00011olist87109', '2016-11-06 18:37:00', 379.17, 46.01),
    ('ordr00096olist60231', 1, 'prod00017olist34624', 'sell00002olist15838', '2017-10-07 12:14:00', 94.1, 36.01),
    ('ordr00096olist60231', 2, 'prod00005olist39595', 'sell00012olist95028', '2017-10-07 12:14:00', 391.41, 34.99),
    ('ordr00097olist68150', 1, 'prod00011olist87109', 'sell00009olist71271', '2017-08-17 17:34:00', 59.88, 13.07),
    ('ordr00098olist76069', 1, 'prod00017olist34624', 'sell00002olist15838', '2017-11-26 15:45:00', 94.1, 42.14),
    ('ordr00099olist83988', 1, 'prod00004olist31676', 'sell00002olist15838', '2018-01-22 13:13:00', 379.17, 12.84),
    ('ordr00100olist91907', 1, 'prod00007olist55433', 'sell00009olist71271', '2017-03-31 10:27:00', 212.01, 27.98),
    ('ordr00101olist99826', 1, 'prod00003olist23757', 'sell00004olist31676', '2018-02-10 15:22:00', 135.59, 42.68),
    ('ordr00101olist99826', 2, 'prod00009olist71271', 'sell00004olist31676', '2018-02-10 15:22:00', 56.1, 22.4),
    ('ordr00102olist07746', 1, 'prod00017olist34624', 'sell00009olist71271', '2017-03-30 09:21:00', 94.1, 41.65),
    ('ordr00103olist15665', 1, 'prod00015olist18786', 'sell00008olist63352', '2018-08-24 08:06:00', 441.75, 35.05),
    ('ordr00103olist15665', 2, 'prod00014olist10867', 'sell00007olist55433', '2018-08-24 08:06:00', 383.01, 37.88),
    ('ordr00104olist23584', 1, 'prod00018olist42543', 'sell00002olist15838', '2018-04-03 20:50:00', 99.41, 25.93),
    ('ordr00105olist31503', 1, 'prod00013olist02948', 'sell00006olist47514', '2018-02-05 22:29:00', 83.16, 20.97),
    ('ordr00106olist39422', 1, 'prod00006olist47514', 'sell00012olist95028', '2018-07-14 09:08:00', 59.18, 37.6),
    ('ordr00106olist39422', 2, 'prod00012olist95028', 'sell00003olist23757', '2018-07-14 09:08:00', 126.82, 29.91),
    ('ordr00107olist47341', 1, 'prod00007olist55433', 'sell00005olist39595', '2018-01-04 21:10:00', 212.01, 28.69),
    ('ordr00108olist55260', 1, 'prod00018olist42543', 'sell00012olist95028', '2018-01-22 12:25:00', 99.41, 30.65),
    ('ordr00109olist63179', 1, 'prod00009olist71271', 'sell00002olist15838', '2018-02-07 18:20:00', 56.1, 24.71),
    ('ordr00110olist71098', 1, 'prod00010olist79190', 'sell00007olist55433', '2018-07-18 19:28:00', 107.68, 36.93),
    ('ordr00111olist79017', 1, 'prod00015olist18786', 'sell00008olist63352', '2017-06-28 12:03:00', 441.75, 40.36),
    ('ordr00111olist79017', 2, 'prod00011olist87109', 'sell00003olist23757', '2017-06-28 12:03:00', 59.88, 43.06),
    ('ordr00112olist86936', 1, 'prod00008olist63352', 'sell00005olist39595', '2018-08-07 21:42:00', 26.33, 18.63),
    ('ordr00113olist94855', 1, 'prod00005olist39595', 'sell00010olist79190', '2017-03-30 20:36:00', 391.41, 12.7),
    ('ordr00114olist02775', 1, 'prod00015olist18786', 'sell00001olist07919', '2018-02-26 10:16:00', 441.75, 22.75),
    ('ordr00115olist10694', 1, 'prod00007olist55433', 'sell00001olist07919', '2017-06-30 10:08:00', 212.01, 47.66),
    ('ordr00116olist18613', 1, 'prod00007olist55433', 'sell00012olist95028', '2018-02-24 19:22:00', 212.01, 43.55),
    ('ordr00117olist26532', 1, 'prod00010olist79190', 'sell00004olist31676', '2017-06-14 13:20:00', 107.68, 41.67),
    ('ordr00118olist34451', 1, 'prod00006olist47514', 'sell00007olist55433', '2017-07-03 11:17:00', 59.18, 18.5),
    ('ordr00119olist42370', 1, 'prod00015olist18786', 'sell00008olist63352', '2017-02-27 12:59:00', 441.75, 41.47),
    ('ordr00120olist50289', 1, 'prod00008olist63352', 'sell00005olist39595', '2016-11-17 10:48:00', 26.33, 23.0),
    ('ordr00121olist58208', 1, 'prod00017olist34624', 'sell00001olist07919', '2018-06-01 12:13:00', 94.1, 24.88),
    ('ordr00122olist66127', 1, 'prod00002olist15838', 'sell00011olist87109', '2017-07-29 22:18:00', 75.57, 47.7),
    ('ordr00123olist74046', 1, 'prod00010olist79190', 'sell00005olist39595', '2017-02-12 21:15:00', 107.68, 40.14),
    ('ordr00124olist81965', 1, 'prod00001olist07919', 'sell00002olist15838', '2018-01-09 09:59:00', 54.63, 33.0),
    ('ordr00125olist89884', 1, 'prod00012olist95028', 'sell00007olist55433', '2017-12-13 22:37:00', 126.82, 36.6),
    ('ordr00126olist97803', 1, 'prod00011olist87109', 'sell00009olist71271', '2017-07-09 18:27:00', 59.88, 35.91),
    ('ordr00127olist05723', 1, 'prod00013olist02948', 'sell00012olist95028', '2018-02-08 15:05:00', 83.16, 44.11),
    ('ordr00128olist13642', 1, 'prod00014olist10867', 'sell00003olist23757', '2018-06-07 21:28:00', 383.01, 18.21),
    ('ordr00129olist21561', 1, 'prod00006olist47514', 'sell00008olist63352', '2017-10-23 11:01:00', 59.18, 33.41),
    ('ordr00130olist29480', 1, 'prod00013olist02948', 'sell00010olist79190', '2018-08-11 10:14:00', 83.16, 30.12),
    ('ordr00131olist37399', 1, 'prod00001olist07919', 'sell00002olist15838', '2018-03-19 22:21:00', 54.63, 34.96),
    ('ordr00132olist45318', 1, 'prod00002olist15838', 'sell00009olist71271', '2018-07-01 14:09:00', 75.57, 19.41),
    ('ordr00133olist53237', 1, 'prod00010olist79190', 'sell00002olist15838', '2017-01-15 09:17:00', 107.68, 18.31),
    ('ordr00134olist61156', 1, 'prod00018olist42543', 'sell00002olist15838', '2018-06-12 11:45:00', 99.41, 13.99),
    ('ordr00135olist69075', 1, 'prod00008olist63352', 'sell00011olist87109', '2018-04-15 18:30:00', 26.33, 17.65),
    ('ordr00136olist76994', 1, 'prod00014olist10867', 'sell00007olist55433', '2017-02-26 19:35:00', 383.01, 18.22),
    ('ordr00136olist76994', 2, 'prod00010olist79190', 'sell00004olist31676', '2017-02-26 19:35:00', 107.68, 40.92),
    ('ordr00137olist84913', 1, 'prod00014olist10867', 'sell00002olist15838', '2018-01-10 10:36:00', 383.01, 45.02),
    ('ordr00138olist92832', 1, 'prod00015olist18786', 'sell00006olist47514', '2018-02-22 14:24:00', 441.75, 38.92),
    ('ordr00138olist92832', 2, 'prod00014olist10867', 'sell00010olist79190', '2018-02-22 14:24:00', 383.01, 47.02),
    ('ordr00139olist00752', 1, 'prod00011olist87109', 'sell00009olist71271', '2017-06-06 17:18:00', 59.88, 20.23),
    ('ordr00139olist00752', 2, 'prod00011olist87109', 'sell00001olist07919', '2017-06-06 17:18:00', 59.88, 41.53),
    ('ordr00140olist08671', 1, 'prod00002olist15838', 'sell00004olist31676', '2018-04-28 17:31:00', 75.57, 24.91),
    ('ordr00141olist16590', 1, 'prod00003olist23757', 'sell00008olist63352', '2017-12-19 13:10:00', 135.59, 28.81),
    ('ordr00141olist16590', 2, 'prod00002olist15838', 'sell00010olist79190', '2017-12-19 13:10:00', 75.57, 47.04),
    ('ordr00142olist24509', 1, 'prod00016olist26705', 'sell00006olist47514', '2017-05-19 18:47:00', 87.84, 13.14),
    ('ordr00143olist32428', 1, 'prod00001olist07919', 'sell00001olist07919', '2018-05-29 21:29:00', 54.63, 33.0),
    ('ordr00144olist40347', 1, 'prod00009olist71271', 'sell00003olist23757', '2018-07-30 21:15:00', 56.1, 42.18),
    ('ordr00145olist48266', 1, 'prod00009olist71271', 'sell00011olist87109', '2018-02-27 11:24:00', 56.1, 37.71),
    ('ordr00146olist56185', 1, 'prod00018olist42543', 'sell00009olist71271', '2017-11-04 09:21:00', 99.41, 14.59),
    ('ordr00146olist56185', 2, 'prod00014olist10867', 'sell00005olist39595', '2017-11-04 09:21:00', 383.01, 33.58),
    ('ordr00147olist64104', 1, 'prod00011olist87109', 'sell00008olist63352', '2018-05-09 09:39:00', 59.88, 29.74),
    ('ordr00148olist72023', 1, 'prod00017olist34624', 'sell00009olist71271', '2017-04-22 09:59:00', 94.1, 21.28),
    ('ordr00149olist79942', 1, 'prod00018olist42543', 'sell00007olist55433', '2018-04-20 22:50:00', 99.41, 32.73),
    ('ordr00150olist87861', 1, 'prod00017olist34624', 'sell00001olist07919', '2017-08-17 09:46:00', 94.1, 35.59);

INSERT INTO olist_order_payments (order_id, payment_sequential, payment_type, payment_installments, payment_value) VALUES
    ('ordr00001olist07919', 1, 'credit_card', 1, 417.84),
    ('ordr00002olist15838', 1, 'credit_card', 6, 113.97),
    ('ordr00003olist23757', 1, 'credit_card', 1, 121.2),
    ('ordr00004olist31676', 1, 'credit_card', 3, 103.36),
    ('ordr00005olist39595', 1, 'boleto', 1, 98.38),
    ('ordr00006olist47514', 1, 'credit_card', 3, 172.48),
    ('ordr00007olist55433', 1, 'boleto', 1, 168.19),
    ('ordr00008olist63352', 1, 'boleto', 1, 425.9),
    ('ordr00009olist71271', 1, 'debit_card', 1, 99.18),
    ('ordr00010olist79190', 1, 'credit_card', 1, 115.46),
    ('ordr00011olist87109', 1, 'credit_card', 6, 119.59),
    ('ordr00012olist95028', 1, 'boleto', 1, 421.11),
    ('ordr00013olist02948', 1, 'credit_card', 3, 93.43),
    ('ordr00014olist10867', 1, 'credit_card', 3, 511.35),
    ('ordr00015olist18786', 1, 'credit_card', 1, 120.17),
    ('ordr00016olist26705', 1, 'credit_card', 10, 259.86),
    ('ordr00017olist34624', 1, 'credit_card', 3, 241.15),
    ('ordr00018olist42543', 1, 'credit_card', 6, 82.11),
    ('ordr00019olist50462', 1, 'credit_card', 2, 410.76),
    ('ordr00020olist58381', 1, 'credit_card', 1, 554.72),
    ('ordr00021olist66300', 1, 'credit_card', 1, 56.06),
    ('ordr00022olist74219', 1, 'credit_card', 2, 507.03),
    ('ordr00023olist82138', 1, 'credit_card', 2, 100.67),
    ('ordr00024olist90057', 1, 'credit_card', 3, 50.93),
    ('ordr00025olist97976', 1, 'credit_card', 2, 119.19),
    ('ordr00026olist05896', 1, 'credit_card', 4, 407.22),
    ('ordr00027olist13815', 1, 'credit_card', 3, 104.14),
    ('ordr00028olist21734', 1, 'boleto', 1, 42.93),
    ('ordr00029olist29653', 1, 'debit_card', 1, 200.13),
    ('ordr00030olist37572', 1, 'credit_card', 1, 242.05),
    ('ordr00031olist45491', 1, 'voucher', 1, 416.58),
    ('ordr00032olist53410', 1, 'credit_card', 1, 141.67),
    ('ordr00033olist61329', 1, 'credit_card', 1, 574.49),
    ('ordr00034olist69248', 1, 'credit_card', 1, 74.56),
    ('ordr00035olist77167', 1, 'debit_card', 1, 70.48),
    ('ordr00036olist85086', 1, 'credit_card', 3, 367.29),
    ('ordr00037olist93005', 1, 'credit_card', 1, 106.94),
    ('ordr00038olist00925', 1, 'credit_card', 1, 425.92),
    ('ordr00039olist08844', 1, 'credit_card', 4, 97.06),
    ('ordr00040olist16763', 1, 'voucher', 1, 137.16),
    ('ordr00041olist24682', 1, 'credit_card', 3, 149.34),
    ('ordr00042olist32601', 1, 'boleto', 1, 423.2),
    ('ordr00043olist40520', 1, 'credit_card', 2, 82.99),
    ('ordr00044olist48439', 1, 'credit_card', 1, 398.99),
    ('ordr00045olist56358', 1, 'boleto', 1, 92.98),
    ('ordr00046olist64277', 1, 'credit_card', 2, 111.64),
    ('ordr00047olist72196', 1, 'voucher', 1, 89.91),
    ('ordr00048olist80115', 1, 'boleto', 1, 104.15),
    ('ordr00049olist88034', 1, 'boleto', 1, 246.21),
    ('ordr00050olist95953', 1, 'credit_card', 1, 463.47),
    ('ordr00051olist03873', 1, 'credit_card', 1, 127.43),
    ('ordr00052olist11792', 1, 'credit_card', 1, 477.0),
    ('ordr00053olist19711', 1, 'credit_card', 1, 142.79),
    ('ordr00054olist27630', 1, 'credit_card', 1, 530.19),
    ('ordr00055olist35549', 1, 'credit_card', 10, 91.06),
    ('ordr00056olist43468', 1, 'credit_card', 2, 241.62),
    ('ordr00057olist51387', 1, 'boleto', 1, 77.56),
    ('ordr00058olist59306', 1, 'credit_card', 6, 536.85),
    ('ordr00059olist67225', 1, 'debit_card', 1, 541.61),
    ('ordr00060olist75144', 1, 'credit_card', 1, 266.99),
    ('ordr00061olist83063', 1, 'credit_card', 2, 362.83),
    ('ordr00062olist90982', 1, 'boleto', 1, 133.4),
    ('ordr00063olist98901', 1, 'credit_card', 6, 223.96),
    ('ordr00064olist06821', 1, 'credit_card', 3, 54.29),
    ('ordr00065olist14740', 1, 'credit_card', 2, 254.33),
    ('ordr00066olist22659', 1, 'credit_card', 3, 81.7),
    ('ordr00067olist30578', 1, 'credit_card', 1, 150.76),
    ('ordr00068olist38497', 1, 'credit_card', 1, 90.71),
    ('ordr00069olist46416', 1, 'boleto', 1, 135.02),
    ('ordr00070olist54335', 1, 'credit_card', 1, 243.74),
    ('ordr00071olist62254', 1, 'credit_card', 3, 458.38),
    ('ordr00072olist70173', 1, 'credit_card', 1, 593.82),
    ('ordr00073olist78092', 1, 'credit_card', 1, 177.95),
    ('ordr00074olist86011', 1, 'debit_card', 1, 424.46),
    ('ordr00075olist93930', 1, 'credit_card', 3, 525.39),
    ('ordr00076olist01850', 1, 'credit_card', 10, 484.52),
    ('ordr00077olist09769', 1, 'credit_card', 2, 239.0),
    ('ordr00078olist17688', 1, 'credit_card', 1, 124.14),
    ('ordr00079olist25607', 1, 'boleto', 1, 118.38),
    ('ordr00080olist33526', 1, 'credit_card', 6, 111.83),
    ('ordr00081olist41445', 1, 'credit_card', 4, 401.81),
    ('ordr00082olist49364', 1, 'credit_card', 1, 111.07),
    ('ordr00083olist57283', 1, 'boleto', 1, 103.45),
    ('ordr00084olist65202', 1, 'credit_card', 2, 229.68),
    ('ordr00085olist73121', 1, 'credit_card', 2, 490.64),
    ('ordr00086olist81040', 1, 'credit_card', 1, 134.05),
    ('ordr00087olist88959', 1, 'voucher', 1, 87.38),
    ('ordr00088olist96878', 1, 'boleto', 1, 408.16),
    ('ordr00089olist04798', 1, 'credit_card', 3, 132.02),
    ('ordr00090olist12717', 1, 'credit_card', 1, 131.6),
    ('ordr00091olist20636', 1, 'boleto', 1, 100.83),
    ('ordr00092olist28555', 1, 'credit_card', 6, 481.54),
    ('ordr00093olist36474', 1, 'boleto', 1, 116.35),
    ('ordr00094olist44393', 1, 'credit_card', 10, 123.92),
    ('ordr00095olist52312', 1, 'credit_card', 1, 425.18),
    ('ordr00096olist60231', 1, 'credit_card', 1, 556.51),
    ('ordr00097olist68150', 1, 'debit_card', 1, 72.95),
    ('ordr00098olist76069', 1, 'credit_card', 3, 136.24),
    ('ordr00099olist83988', 1, 'credit_card', 3, 392.01),
    ('ordr00100olist91907', 1, 'voucher', 1, 239.99),
    ('ordr00101olist99826', 1, 'boleto', 1, 256.77),
    ('ordr00102olist07746', 1, 'credit_card', 1, 135.75),
    ('ordr00103olist15665', 1, 'credit_card', 4, 897.69),
    ('ordr00104olist23584', 1, 'credit_card', 2, 125.34),
    ('ordr00105olist31503', 1, 'credit_card', 2, 104.13),
    ('ordr00106olist39422', 1, 'boleto', 1, 253.51),
    ('ordr00107olist47341', 1, 'credit_card', 2, 240.7),
    ('ordr00108olist55260', 1, 'credit_card', 1, 130.06),
    ('ordr00109olist63179', 1, 'boleto', 1, 80.81),
    ('ordr00110olist71098', 1, 'voucher', 1, 144.61),
    ('ordr00111olist79017', 1, 'boleto', 1, 585.05),
    ('ordr00112olist86936', 1, 'credit_card', 10, 44.96),
    ('ordr00113olist94855', 1, 'credit_card', 6, 404.11),
    ('ordr00114olist02775', 1, 'credit_card', 6, 464.5),
    ('ordr00115olist10694', 1, 'credit_card', 4, 259.67),
    ('ordr00116olist18613', 1, 'debit_card', 1, 255.56),
    ('ordr00117olist26532', 1, 'credit_card', 1, 149.35),
    ('ordr00118olist34451', 1, 'credit_card', 3, 77.68),
    ('ordr00119olist42370', 1, 'credit_card', 4, 483.22),
    ('ordr00120olist50289', 1, 'boleto', 1, 49.33),
    ('ordr00121olist58208', 1, 'credit_card', 3, 118.98),
    ('ordr00122olist66127', 1, 'credit_card', 4, 123.27),
    ('ordr00123olist74046', 1, 'boleto', 1, 147.82),
    ('ordr00124olist81965', 1, 'credit_card', 10, 87.63),
    ('ordr00125olist89884', 1, 'credit_card', 10, 163.42),
    ('ordr00126olist97803', 1, 'credit_card', 4, 95.79),
    ('ordr00127olist05723', 1, 'boleto', 1, 127.27),
    ('ordr00128olist13642', 1, 'credit_card', 2, 401.22),
    ('ordr00129olist21561', 1, 'credit_card', 10, 92.59),
    ('ordr00130olist29480', 1, 'credit_card', 1, 113.28),
    ('ordr00131olist37399', 1, 'credit_card', 1, 89.59),
    ('ordr00132olist45318', 1, 'credit_card', 4, 94.98),
    ('ordr00133olist53237', 1, 'credit_card', 1, 125.99),
    ('ordr00134olist61156', 1, 'credit_card', 2, 113.4),
    ('ordr00135olist69075', 1, 'boleto', 1, 43.98),
    ('ordr00136olist76994', 1, 'credit_card', 4, 549.83),
    ('ordr00137olist84913', 1, 'credit_card', 3, 428.03),
    ('ordr00138olist92832', 1, 'credit_card', 10, 910.7),
    ('ordr00139olist00752', 1, 'credit_card', 1, 181.52),
    ('ordr00140olist08671', 1, 'credit_card', 1, 100.48),
    ('ordr00141olist16590', 1, 'boleto', 1, 287.01),
    ('ordr00142olist24509', 1, 'credit_card', 1, 100.98),
    ('ordr00143olist32428', 1, 'boleto', 1, 87.63),
    ('ordr00144olist40347', 1, 'credit_card', 10, 98.28),
    ('ordr00145olist48266', 1, 'credit_card', 4, 93.81),
    ('ordr00146olist56185', 1, 'credit_card', 1, 530.59),
    ('ordr00147olist64104', 1, 'credit_card', 2, 89.62),
    ('ordr00148olist72023', 1, 'credit_card', 1, 115.38),
    ('ordr00149olist79942', 1, 'credit_card', 1, 132.14),
    ('ordr00150olist87861', 1, 'credit_card', 1, 129.69);

INSERT INTO olist_order_reviews (review_id, order_id, review_score, review_comment_title, review_comment_message, review_creation_date, review_answer_timestamp) VALUES
    ('revw00001olist07919', 'ordr00001olist07919', 4, 'Great!', NULL, '2017-12-16 22:56:00', '2017-12-17 11:56:00'),
    ('revw00002olist15838', 'ordr00002olist15838', 5, NULL, 'Arrived on time and well packaged.', '2018-04-15 08:40:00', '2018-04-16 08:40:00'),
    ('revw00003olist23757', 'ordr00003olist23757', 5, 'Damaged box', 'Delivery took longer than expected.', '2018-06-19 13:08:00', '2018-06-20 14:08:00'),
    ('revw00004olist31676', 'ordr00004olist31676', 5, NULL, 'Arrived on time and well packaged.', '2017-07-04 11:40:00', '2017-07-06 09:40:00'),
    ('revw00005olist39595', 'ordr00005olist39595', 5, 'Damaged box', 'Delivery took longer than expected.', '2017-09-05 16:27:00', '2017-09-07 00:27:00'),
    ('revw00006olist47514', 'ordr00006olist47514', 4, NULL, 'Delivery took longer than expected.', '2017-11-21 20:07:00', '2017-11-22 04:07:00'),
    ('revw00007olist55433', 'ordr00007olist55433', 5, 'Damaged box', NULL, '2017-06-15 13:46:00', '2017-06-18 13:46:00'),
    ('revw00008olist63352', 'ordr00008olist63352', 5, NULL, 'Delivery took longer than expected.', '2018-09-05 13:58:00', '2018-09-07 10:58:00'),
    ('revw00009olist71271', 'ordr00009olist71271', 4, NULL, NULL, '2018-02-25 09:58:00', '2018-02-26 15:58:00'),
    ('revw00010olist79190', 'ordr00010olist79190', 5, NULL, 'Arrived on time and well packaged.', '2018-04-30 17:57:00', '2018-05-02 09:57:00'),
    ('revw00011olist87109', 'ordr00011olist87109', 3, NULL, NULL, '2018-06-12 09:22:00', '2018-06-13 11:22:00'),
    ('revw00012olist95028', 'ordr00012olist95028', 3, 'Great!', 'Product matches description.', '2018-09-02 02:02:00', '2018-09-02 22:02:00'),
    ('revw00013olist02948', 'ordr00013olist02948', 1, 'Fast delivery', 'Delivery took longer than expected.', '2018-05-23 23:10:00', '2018-05-26 03:10:00'),
    ('revw00014olist10867', 'ordr00014olist10867', 5, 'Damaged box', 'Product matches description.', '2018-03-09 21:22:00', '2018-03-12 18:22:00'),
    ('revw00015olist18786', 'ordr00015olist18786', 5, 'Good quality', 'Product matches description.', '2018-06-09 22:15:00', '2018-06-10 09:15:00'),
    ('revw00016olist26705', 'ordr00016olist26705', 5, 'Fast delivery', NULL, '2018-05-10 04:43:00', '2018-05-12 09:43:00'),
    ('revw00017olist34624', 'ordr00017olist34624', 5, NULL, NULL, '2017-11-10 08:58:00', '2017-11-12 23:58:00'),
    ('revw00018olist42543', 'ordr00018olist42543', 5, 'Great!', 'Product matches description.', '2017-01-15 13:52:00', '2017-01-17 07:52:00'),
    ('revw00019olist50462', 'ordr00019olist50462', 4, 'Great!', 'Product matches description.', '2018-08-10 04:35:00', '2018-08-10 19:35:00'),
    ('revw00020olist58381', 'ordr00020olist58381', 4, NULL, NULL, '2018-04-11 19:48:00', '2018-04-12 01:48:00'),
    ('revw00021olist66300', 'ordr00021olist66300', 5, 'Great!', NULL, '2017-05-02 19:57:00', '2017-05-04 04:57:00'),
    ('revw00022olist74219', 'ordr00022olist74219', 5, NULL, NULL, '2018-08-19 07:21:00', '2018-08-21 22:21:00'),
    ('revw00023olist82138', 'ordr00023olist82138', 4, NULL, NULL, '2018-04-13 10:38:00', '2018-04-15 06:38:00'),
    ('revw00024olist90057', 'ordr00024olist90057', 5, 'Good quality', 'Product matches description.', '2018-09-05 11:57:00', '2018-09-06 02:57:00'),
    ('revw00025olist97976', 'ordr00025olist97976', 5, NULL, 'Product matches description.', '2017-11-13 10:07:00', '2017-11-14 02:07:00'),
    ('revw00026olist05896', 'ordr00026olist05896', 5, NULL, 'Product matches description.', '2017-01-21 11:53:00', '2017-01-22 14:53:00'),
    ('revw00027olist13815', 'ordr00027olist13815', 5, NULL, 'Delivery took longer than expected.', '2016-10-20 09:03:00', '2016-10-22 21:03:00'),
    ('revw00028olist21734', 'ordr00028olist21734', 3, 'Good quality', 'Product matches description.', '2018-02-20 10:42:00', '2018-02-23 00:42:00'),
    ('revw00029olist29653', 'ordr00029olist29653', 1, 'Damaged box', 'Arrived on time and well packaged.', '2017-04-15 13:31:00', '2017-04-15 23:31:00'),
    ('revw00030olist37572', 'ordr00030olist37572', 2, NULL, NULL, '2018-06-05 00:26:00', '2018-06-05 06:26:00'),
    ('revw00031olist45491', 'ordr00031olist45491', 5, NULL, NULL, '2018-08-26 10:25:00', '2018-08-28 01:25:00'),
    ('revw00032olist53410', 'ordr00032olist53410', 5, NULL, NULL, '2017-11-20 09:12:00', '2017-11-22 00:12:00'),
    ('revw00033olist61329', 'ordr00033olist61329', 5, 'Fast delivery', 'Arrived on time and well packaged.', '2018-03-11 14:01:00', '2018-03-12 12:01:00'),
    ('revw00034olist69248', 'ordr00034olist69248', 5, NULL, 'Arrived on time and well packaged.', '2017-03-30 13:08:00', '2017-03-30 23:08:00'),
    ('revw00035olist77167', 'ordr00035olist77167', 2, 'Damaged box', NULL, '2018-07-10 13:57:00', '2018-07-10 20:57:00'),
    ('revw00036olist85086', 'ordr00036olist85086', 5, 'Damaged box', NULL, '2017-05-30 20:24:00', '2017-06-01 14:24:00'),
    ('revw00037olist93005', 'ordr00037olist93005', 5, 'Good quality', 'Delivery took longer than expected.', '2017-07-02 13:36:00', '2017-07-04 03:36:00'),
    ('revw00038olist00925', 'ordr00038olist00925', 5, 'Fast delivery', NULL, '2018-05-14 21:58:00', '2018-05-16 14:58:00'),
    ('revw00039olist08844', 'ordr00039olist08844', 4, 'Great!', 'Delivery took longer than expected.', '2017-02-24 12:49:00', '2017-02-27 09:49:00'),
    ('revw00040olist16763', 'ordr00040olist16763', 4, 'Fast delivery', 'Delivery took longer than expected.', '2017-02-14 08:56:00', '2017-02-16 03:56:00'),
    ('revw00041olist24682', 'ordr00041olist24682', 2, 'Damaged box', NULL, '2018-07-27 01:14:00', '2018-07-28 03:14:00'),
    ('revw00042olist32601', 'ordr00042olist32601', 4, 'Great!', 'Delivery took longer than expected.', '2017-04-07 16:28:00', '2017-04-09 12:28:00'),
    ('revw00043olist40520', 'ordr00043olist40520', 4, 'Great!', 'Product matches description.', '2018-06-12 14:49:00', '2018-06-12 21:49:00'),
    ('revw00044olist48439', 'ordr00044olist48439', 4, 'Great!', 'Arrived on time and well packaged.', '2018-08-06 02:07:00', '2018-08-08 01:07:00'),
    ('revw00045olist56358', 'ordr00045olist56358', 5, NULL, 'Arrived on time and well packaged.', '2018-04-09 16:16:00', '2018-04-11 22:16:00'),
    ('revw00046olist64277', 'ordr00046olist64277', 5, 'Great!', 'Product matches description.', '2017-02-04 15:19:00', '2017-02-06 23:19:00'),
    ('revw00047olist72196', 'ordr00047olist72196', 5, 'Damaged box', NULL, '2018-03-16 20:41:00', '2018-03-17 13:41:00'),
    ('revw00048olist80115', 'ordr00048olist80115', 5, 'Great!', 'Product matches description.', '2016-10-25 00:07:00', '2016-10-25 20:07:00'),
    ('revw00049olist88034', 'ordr00049olist88034', 5, 'Good quality', 'Product matches description.', '2018-06-19 21:36:00', '2018-06-20 18:36:00'),
    ('revw00050olist95953', 'ordr00050olist95953', 5, NULL, 'Delivery took longer than expected.', '2018-01-07 18:44:00', '2018-01-09 23:44:00'),
    ('revw00051olist03873', 'ordr00051olist03873', 5, 'Damaged box', 'Product matches description.', '2017-01-17 02:31:00', '2017-01-19 02:31:00'),
    ('revw00052olist11792', 'ordr00052olist11792', 5, 'Good quality', NULL, '2017-08-12 16:58:00', '2017-08-14 05:58:00'),
    ('revw00053olist19711', 'ordr00053olist19711', 2, 'Good quality', 'Delivery took longer than expected.', '2017-01-22 18:28:00', '2017-01-25 04:28:00'),
    ('revw00054olist27630', 'ordr00054olist27630', 1, NULL, 'Product matches description.', '2017-02-14 16:48:00', '2017-02-15 17:48:00'),
    ('revw00055olist35549', 'ordr00055olist35549', 2, 'Good quality', NULL, '2017-10-17 22:12:00', '2017-10-19 03:12:00'),
    ('revw00056olist43468', 'ordr00056olist43468', 5, 'Great!', NULL, '2018-04-11 11:54:00', '2018-04-11 18:54:00'),
    ('revw00057olist51387', 'ordr00057olist51387', 1, 'Great!', NULL, '2016-11-21 02:15:00', '2016-11-23 23:15:00'),
    ('revw00058olist59306', 'ordr00058olist59306', 4, NULL, NULL, '2018-02-25 02:29:00', '2018-02-27 22:29:00'),
    ('revw00059olist67225', 'ordr00059olist67225', 1, 'Fast delivery', 'Product matches description.', '2018-06-06 14:22:00', '2018-06-08 00:22:00'),
    ('revw00060olist75144', 'ordr00060olist75144', 5, 'Good quality', 'Product matches description.', '2016-12-11 01:56:00', '2016-12-13 18:56:00'),
    ('revw00061olist83063', 'ordr00061olist83063', 4, 'Great!', 'Product matches description.', '2018-05-19 12:16:00', '2018-05-19 22:16:00'),
    ('revw00062olist90982', 'ordr00062olist90982', 3, 'Damaged box', NULL, '2017-06-28 11:26:00', '2017-06-28 23:26:00'),
    ('revw00063olist98901', 'ordr00063olist98901', 1, NULL, 'Product matches description.', '2017-04-16 21:59:00', '2017-04-19 09:59:00'),
    ('revw00064olist06821', 'ordr00064olist06821', 5, NULL, 'Arrived on time and well packaged.', '2017-01-14 21:41:00', '2017-01-17 04:41:00'),
    ('revw00065olist14740', 'ordr00065olist14740', 5, 'Damaged box', 'Arrived on time and well packaged.', '2018-04-05 07:34:00', '2018-04-06 19:34:00'),
    ('revw00066olist22659', 'ordr00066olist22659', 5, 'Damaged box', NULL, '2018-04-01 06:16:00', '2018-04-03 00:16:00'),
    ('revw00067olist30578', 'ordr00067olist30578', 5, NULL, NULL, '2018-01-16 16:07:00', '2018-01-18 07:07:00'),
    ('revw00068olist38497', 'ordr00068olist38497', 5, 'Good quality', NULL, '2017-07-28 20:29:00', '2017-07-30 02:29:00'),
    ('revw00069olist46416', 'ordr00069olist46416', 5, NULL, NULL, '2018-03-18 08:13:00', '2018-03-20 13:13:00'),
    ('revw00070olist54335', 'ordr00070olist54335', 4, NULL, 'Delivery took longer than expected.', '2018-03-28 17:27:00', '2018-03-31 08:27:00'),
    ('revw00071olist62254', 'ordr00071olist62254', 5, NULL, 'Delivery took longer than expected.', '2017-02-11 15:45:00', '2017-02-12 00:45:00'),
    ('revw00072olist70173', 'ordr00072olist70173', 4, 'Great!', NULL, '2017-11-10 10:58:00', '2017-11-12 15:58:00'),
    ('revw00073olist78092', 'ordr00073olist78092', 5, NULL, 'Delivery took longer than expected.', '2017-03-22 22:02:00', '2017-03-24 12:02:00'),
    ('revw00074olist86011', 'ordr00074olist86011', 4, NULL, 'Arrived on time and well packaged.', '2018-07-13 19:56:00', '2018-07-15 02:56:00'),
    ('revw00075olist93930', 'ordr00075olist93930', 5, 'Great!', 'Arrived on time and well packaged.', '2017-04-26 16:09:00', '2017-04-29 08:09:00'),
    ('revw00076olist01850', 'ordr00076olist01850', 5, NULL, NULL, '2018-05-02 14:31:00', '2018-05-05 11:31:00'),
    ('revw00077olist09769', 'ordr00077olist09769', 5, 'Fast delivery', 'Arrived on time and well packaged.', '2018-02-05 20:23:00', '2018-02-07 22:23:00'),
    ('revw00078olist17688', 'ordr00078olist17688', 1, NULL, 'Arrived on time and well packaged.', '2017-04-09 17:15:00', '2017-04-11 08:15:00'),
    ('revw00079olist25607', 'ordr00079olist25607', 5, NULL, 'Product matches description.', '2017-07-16 22:29:00', '2017-07-19 14:29:00'),
    ('revw00080olist33526', 'ordr00080olist33526', 5, NULL, NULL, '2017-05-29 23:03:00', '2017-05-30 08:03:00'),
    ('revw00081olist41445', 'ordr00081olist41445', 3, 'Great!', 'Delivery took longer than expected.', '2018-07-29 13:42:00', '2018-07-31 06:42:00'),
    ('revw00082olist49364', 'ordr00082olist49364', 5, NULL, NULL, '2017-09-27 23:33:00', '2017-09-29 08:33:00'),
    ('revw00083olist57283', 'ordr00083olist57283', 5, 'Fast delivery', NULL, '2018-04-18 06:10:00', '2018-04-20 07:10:00'),
    ('revw00084olist65202', 'ordr00084olist65202', 5, NULL, 'Product matches description.', '2018-09-11 09:00:00', '2018-09-13 04:00:00'),
    ('revw00085olist73121', 'ordr00085olist73121', 5, 'Fast delivery', NULL, '2017-01-26 11:35:00', '2017-01-27 20:35:00'),
    ('revw00086olist81040', 'ordr00086olist81040', 5, 'Fast delivery', NULL, '2018-05-26 14:08:00', '2018-05-27 11:08:00'),
    ('revw00087olist88959', 'ordr00087olist88959', 5, 'Fast delivery', NULL, '2018-02-03 22:39:00', '2018-02-06 18:39:00'),
    ('revw00088olist96878', 'ordr00088olist96878', 1, 'Fast delivery', 'Product matches description.', '2018-01-26 09:11:00', '2018-01-28 19:11:00'),
    ('revw00089olist04798', 'ordr00089olist04798', 5, 'Fast delivery', NULL, '2017-10-23 12:29:00', '2017-10-26 03:29:00'),
    ('revw00090olist12717', 'ordr00090olist12717', 5, NULL, 'Delivery took longer than expected.', '2018-05-02 19:05:00', '2018-05-05 12:05:00'),
    ('revw00091olist20636', 'ordr00091olist20636', 4, 'Great!', 'Delivery took longer than expected.', '2017-02-11 17:40:00', '2017-02-14 05:40:00'),
    ('revw00092olist28555', 'ordr00092olist28555', 5, 'Damaged box', NULL, '2018-05-23 21:33:00', '2018-05-24 19:33:00'),
    ('revw00093olist36474', 'ordr00093olist36474', 5, NULL, NULL, '2016-12-08 19:03:00', '2016-12-10 18:03:00'),
    ('revw00094olist44393', 'ordr00094olist44393', 4, 'Damaged box', NULL, '2017-05-17 21:22:00', '2017-05-18 19:22:00'),
    ('revw00095olist52312', 'ordr00095olist52312', 5, 'Fast delivery', 'Arrived on time and well packaged.', '2016-11-20 16:37:00', '2016-11-21 08:37:00'),
    ('revw00096olist60231', 'ordr00096olist60231', 1, 'Good quality', NULL, '2017-10-16 12:14:00', '2017-10-19 11:14:00'),
    ('revw00097olist68150', 'ordr00097olist68150', 5, 'Damaged box', NULL, '2017-08-26 17:34:00', '2017-08-29 09:34:00'),
    ('revw00098olist76069', 'ordr00098olist76069', 5, 'Great!', 'Arrived on time and well packaged.', '2017-12-06 22:45:00', '2017-12-07 06:45:00'),
    ('revw00099olist83988', 'ordr00099olist83988', 5, 'Fast delivery', 'Delivery took longer than expected.', '2018-02-06 16:13:00', '2018-02-08 11:13:00'),
    ('revw00100olist91907', 'ordr00100olist91907', 5, NULL, 'Arrived on time and well packaged.', '2017-04-07 11:27:00', '2017-04-08 13:27:00'),
    ('revw00101olist99826', 'ordr00101olist99826', 5, 'Fast delivery', NULL, '2018-02-13 08:22:00', '2018-02-15 12:22:00'),
    ('revw00102olist07746', 'ordr00102olist07746', 5, 'Good quality', 'Delivery took longer than expected.', '2017-04-05 10:21:00', '2017-04-06 22:21:00'),
    ('revw00103olist15665', 'ordr00103olist15665', 4, NULL, NULL, '2018-09-02 04:06:00', '2018-09-03 00:06:00'),
    ('revw00104olist23584', 'ordr00104olist23584', 5, 'Great!', 'Arrived on time and well packaged.', '2018-04-06 06:50:00', '2018-04-08 19:50:00'),
    ('revw00105olist31503', 'ordr00105olist31503', 4, 'Great!', NULL, '2018-02-19 05:29:00', '2018-02-19 23:29:00'),
    ('revw00106olist39422', 'ordr00106olist39422', 5, 'Great!', NULL, '2018-07-23 09:08:00', '2018-07-23 22:08:00'),
    ('revw00107olist47341', 'ordr00107olist47341', 5, 'Great!', 'Delivery took longer than expected.', '2018-01-06 19:10:00', '2018-01-09 16:10:00'),
    ('revw00108olist55260', 'ordr00108olist55260', 5, 'Great!', NULL, '2018-01-30 13:25:00', '2018-01-31 08:25:00'),
    ('revw00109olist63179', 'ordr00109olist63179', 5, 'Good quality', NULL, '2018-02-07 11:20:00', '2018-02-08 20:20:00'),
    ('revw00110olist71098', 'ordr00110olist71098', 1, 'Good quality', 'Product matches description.', '2018-07-30 20:28:00', '2018-07-31 07:28:00'),
    ('revw00111olist79017', 'ordr00111olist79017', 4, NULL, 'Arrived on time and well packaged.', '2017-06-29 23:03:00', '2017-07-01 06:03:00'),
    ('revw00112olist86936', 'ordr00112olist86936', 1, 'Damaged box', NULL, '2018-08-16 21:42:00', '2018-08-17 21:42:00'),
    ('revw00113olist94855', 'ordr00113olist94855', 3, 'Good quality', 'Delivery took longer than expected.', '2017-04-03 06:36:00', '2017-04-06 01:36:00'),
    ('revw00114olist02775', 'ordr00114olist02775', 5, 'Damaged box', 'Delivery took longer than expected.', '2018-02-27 18:16:00', '2018-03-02 03:16:00'),
    ('revw00115olist10694', 'ordr00115olist10694', 5, 'Great!', 'Arrived on time and well packaged.', '2017-07-14 17:08:00', '2017-07-16 03:08:00'),
    ('revw00116olist18613', 'ordr00116olist18613', 5, 'Good quality', NULL, '2018-02-23 20:22:00', '2018-02-26 19:22:00'),
    ('revw00117olist26532', 'ordr00117olist26532', 1, 'Great!', 'Arrived on time and well packaged.', '2017-06-20 04:20:00', '2017-06-21 20:20:00'),
    ('revw00118olist34451', 'ordr00118olist34451', 5, NULL, NULL, '2017-07-12 11:17:00', '2017-07-13 09:17:00'),
    ('revw00119olist42370', 'ordr00119olist42370', 5, 'Great!', 'Delivery took longer than expected.', '2017-03-07 18:59:00', '2017-03-09 13:59:00'),
    ('revw00120olist50289', 'ordr00120olist50289', 3, 'Great!', NULL, '2016-11-20 16:48:00', '2016-11-22 21:48:00'),
    ('revw00121olist58208', 'ordr00121olist58208', 5, 'Good quality', 'Delivery took longer than expected.', '2018-06-10 00:13:00', '2018-06-12 19:13:00'),
    ('revw00122olist66127', 'ordr00122olist66127', 1, 'Great!', 'Product matches description.', '2017-08-07 22:18:00', '2017-08-09 03:18:00'),
    ('revw00123olist74046', 'ordr00123olist74046', 5, NULL, 'Arrived on time and well packaged.', '2017-02-17 11:15:00', '2017-02-20 10:15:00'),
    ('revw00124olist81965', 'ordr00124olist81965', 1, NULL, 'Delivery took longer than expected.', '2018-01-18 09:59:00', '2018-01-20 15:59:00'),
    ('revw00125olist89884', 'ordr00125olist89884', 5, NULL, NULL, '2017-12-20 14:37:00', '2017-12-22 18:37:00'),
    ('revw00126olist97803', 'ordr00126olist97803', 4, 'Good quality', 'Product matches description.', '2017-07-11 21:27:00', '2017-07-13 03:27:00'),
    ('revw00127olist05723', 'ordr00127olist05723', 2, 'Fast delivery', NULL, '2018-02-22 22:05:00', '2018-02-24 18:05:00'),
    ('revw00128olist13642', 'ordr00128olist13642', 5, NULL, 'Arrived on time and well packaged.', '2018-06-10 19:28:00', '2018-06-13 06:28:00'),
    ('revw00129olist21561', 'ordr00129olist21561', 4, NULL, NULL, '2017-11-08 20:01:00', '2017-11-11 20:01:00'),
    ('revw00130olist29480', 'ordr00130olist29480', 3, NULL, NULL, '2018-08-21 08:14:00', '2018-08-24 05:14:00'),
    ('revw00131olist37399', 'ordr00131olist37399', 5, 'Good quality', 'Product matches description.', '2018-03-31 01:21:00', '2018-03-31 09:21:00'),
    ('revw00132olist45318', 'ordr00132olist45318', 5, NULL, 'Arrived on time and well packaged.', '2018-07-06 19:09:00', '2018-07-08 00:09:00'),
    ('revw00133olist53237', 'ordr00133olist53237', 3, 'Great!', 'Arrived on time and well packaged.', '2017-01-17 10:17:00', '2017-01-18 21:17:00'),
    ('revw00134olist61156', 'ordr00134olist61156', 4, 'Fast delivery', 'Arrived on time and well packaged.', '2018-06-16 05:45:00', '2018-06-16 19:45:00'),
    ('revw00135olist69075', 'ordr00135olist69075', 5, 'Good quality', 'Delivery took longer than expected.', '2018-04-20 12:30:00', '2018-04-23 07:30:00'),
    ('revw00136olist76994', 'ordr00136olist76994', 5, 'Good quality', NULL, '2017-03-04 04:35:00', '2017-03-06 01:35:00'),
    ('revw00137olist84913', 'ordr00137olist84913', 5, NULL, 'Arrived on time and well packaged.', '2018-01-24 07:36:00', '2018-01-24 19:36:00'),
    ('revw00138olist92832', 'ordr00138olist92832', 5, 'Great!', NULL, '2018-03-11 01:24:00', '2018-03-11 19:24:00'),
    ('revw00139olist00752', 'ordr00139olist00752', 5, NULL, 'Arrived on time and well packaged.', '2017-06-15 17:18:00', '2017-06-17 20:18:00'),
    ('revw00140olist08671', 'ordr00140olist08671', 5, 'Fast delivery', 'Delivery took longer than expected.', '2018-05-05 01:31:00', '2018-05-06 04:31:00');

-- ============================================================================
-- 3. ANALYTICAL QUERIES
-- ============================================================================

-- Q01: Row count check across all 8 Olist tables
SELECT 'olist_customers' AS table_name, COUNT(*) AS row_count FROM olist_customers
UNION ALL SELECT 'olist_sellers', COUNT(*) FROM olist_sellers
UNION ALL SELECT 'product_category_name_translation', COUNT(*) FROM product_category_name_translation
UNION ALL SELECT 'olist_products_dataset', COUNT(*) FROM olist_products_dataset
UNION ALL SELECT 'olist_orders', COUNT(*) FROM olist_orders
UNION ALL SELECT 'olist_order_items', COUNT(*) FROM olist_order_items
UNION ALL SELECT 'olist_order_payments', COUNT(*) FROM olist_order_payments
UNION ALL SELECT 'olist_order_reviews', COUNT(*) FROM olist_order_reviews;

-- Q02: SELECT, WHERE, ORDER BY
-- Top 10 highest-value delivered orders (payment value in BRL)
SELECT
    o.order_id,
    o.order_purchase_timestamp,
    c.customer_city,
    COALESCE(c.customer_state, 'Unknown') AS customer_state,
    p.payment_type,
    ROUND(p.payment_value, 2) AS payment_value
FROM olist_orders o
INNER JOIN olist_customers c      ON o.customer_id = c.customer_id
INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
WHERE o.order_status = 'delivered'
  AND p.payment_value > 150
ORDER BY p.payment_value DESC
LIMIT 10;

-- Q03: GROUP BY, HAVING, SUM, AVG
-- Revenue, items sold, and average item price by English product category
-- Filters to categories with at least 10 sold items using HAVING
SELECT
    COALESCE(t.product_category_name_english, 'uncategorized') AS category_english,
    COUNT(i.order_item_id) AS items_sold,
    ROUND(SUM(i.price), 2) AS total_item_revenue,
    ROUND(SUM(i.price + i.freight_value), 2) AS gross_revenue_with_freight,
    ROUND(AVG(i.price), 2) AS avg_item_price
FROM olist_order_items i
INNER JOIN olist_orders o                        ON i.order_id = o.order_id
INNER JOIN olist_products_dataset pr             ON i.product_id = pr.product_id
LEFT  JOIN product_category_name_translation t   ON pr.product_category_name = t.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY COALESCE(t.product_category_name_english, 'uncategorized')
HAVING COUNT(i.order_item_id) >= 10
ORDER BY total_item_revenue DESC;

-- Q04: Year-over-Year Monthly Order Trend (Notebook Query 2)
-- Compares order counts by calendar month across 2016, 2017, and 2018
SELECT
    strftime('%m', order_purchase_timestamp) AS month_no,
    SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2016' THEN 1 ELSE 0 END) AS year_2016,
    SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2017' THEN 1 ELSE 0 END) AS year_2017,
    SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2018' THEN 1 ELSE 0 END) AS year_2018
FROM olist_orders
GROUP BY month_no
ORDER BY month_no ASC;

-- Q05: INNER JOIN (Notebook Queries 4 & 5)
-- Top 5 cities by total delivered payment revenue (2016-2018)
SELECT
    c.customer_city,
    COALESCE(c.customer_state, 'Unknown') AS customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(p.payment_value), 2) AS total_revenue
FROM olist_customers c
INNER JOIN olist_orders o         ON c.customer_id = o.customer_id
INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_city, COALESCE(c.customer_state, 'Unknown')
ORDER BY total_revenue DESC
LIMIT 5;

-- Q06: LEFT JOIN
-- Identify registered customers with ZERO orders (activation/churn targets)
SELECT
    c.customer_id,
    c.customer_unique_id,
    c.customer_city,
    COALESCE(c.customer_state, 'Unknown') AS customer_state,
    COUNT(o.order_id) AS order_count
FROM olist_customers c
LEFT JOIN olist_orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.customer_unique_id, c.customer_city, c.customer_state
HAVING COUNT(o.order_id) = 0
ORDER BY c.customer_id ASC;

-- Q07: RIGHT JOIN (supported natively in SQLite 3.39+)
-- Audit catalog to identify products that have NEVER been ordered
SELECT
    pr.product_id,
    COALESCE(t.product_category_name_english, 'uncategorized') AS category_english,
    pr.product_weight_g,
    COUNT(i.order_id) AS times_ordered
FROM olist_order_items i
RIGHT JOIN olist_products_dataset pr           ON i.product_id = pr.product_id
LEFT  JOIN product_category_name_translation t ON pr.product_category_name = t.product_category_name
GROUP BY pr.product_id, t.product_category_name_english, pr.product_weight_g
HAVING COUNT(i.order_id) = 0
ORDER BY pr.product_id ASC;

-- Q08a: Scalar subquery
-- Find delivered order items priced above the overall average item price
SELECT
    i.order_id,
    i.product_id,
    ROUND(i.price, 2) AS item_price,
    ROUND((SELECT AVG(price) FROM olist_order_items), 2) AS avg_item_price
FROM olist_order_items i
INNER JOIN olist_orders o ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND i.price > (SELECT AVG(price) FROM olist_order_items)
ORDER BY i.price DESC
LIMIT 10;

-- Q08b: Derived-table subquery for Average Revenue Per User (ARPU)
-- Computes total delivered revenue, paying unique users, total unique users, and ARPU
SELECT
    ROUND(SUM(u.total_spend), 2) AS total_delivered_revenue,
    COUNT(u.customer_unique_id) AS paying_unique_customers,
    (SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers) AS total_unique_customers,
    ROUND(AVG(u.total_spend), 2) AS arpu_paying_users,
    ROUND(SUM(u.total_spend) / (SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers), 2) AS arpu_all_customers
FROM (
    SELECT
        c.customer_unique_id,
        SUM(p.payment_value) AS total_spend
    FROM olist_customers c
    INNER JOIN olist_orders o         ON c.customer_id = o.customer_id
    INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
) AS u;

-- Q09: NULL handling (COALESCE, IS NULL, CASE WHEN) + Delivery Success Rate (Notebook Query 7)
-- Revenue, delivered counts, and NULL delivery-date counts by state (bucketing NULL state as 'Unknown')
SELECT
    COALESCE(c.customer_state, 'Unknown') AS customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(CASE WHEN o.order_delivered_customer_date IS NOT NULL THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN o.order_delivered_customer_date IS NULL THEN 1 ELSE 0 END) AS null_delivery_date,
    ROUND(100.0 * SUM(CASE WHEN o.order_delivered_customer_date IS NOT NULL THEN 1 ELSE 0 END) / COUNT(o.order_id), 1) AS delivery_success_pct,
    ROUND(SUM(p.payment_value), 2) AS total_payment_value
FROM olist_customers c
LEFT JOIN olist_orders o         ON c.customer_id = o.customer_id
LEFT JOIN olist_order_payments p ON o.order_id    = p.order_id
WHERE o.order_id IS NOT NULL
GROUP BY COALESCE(c.customer_state, 'Unknown')
ORDER BY total_payment_value DESC;

-- Q10: Payment method breakdown & 5-star review share (Notebook Queries 1 & 8)
SELECT
    p.payment_type,
    COUNT(DISTINCT p.order_id) AS orders_count,
    ROUND(SUM(p.payment_value), 2) AS total_paid,
    ROUND(AVG(p.payment_value), 2) AS avg_payment,
    ROUND(AVG(r.review_score), 2) AS avg_review_score,
    ROUND(100.0 * SUM(CASE WHEN r.review_score = 5 THEN 1 ELSE 0 END) / COUNT(r.review_id), 1) AS pct_5_star
FROM olist_order_payments p
LEFT JOIN olist_order_reviews r ON p.order_id = r.order_id
GROUP BY p.payment_type
ORDER BY total_paid DESC;

-- Q11: CREATE VIEW for reusable analysis
-- Joins orders, customers, items, products, category translation, payments, and reviews
CREATE VIEW v_olist_order_summary AS
SELECT
    o.order_id,
    o.order_status,
    strftime('%Y-%m', o.order_purchase_timestamp) AS order_month,
    c.customer_unique_id,
    c.customer_city,
    COALESCE(c.customer_state, 'Unknown') AS customer_state,
    COALESCE(t.product_category_name_english, 'uncategorized') AS category_english,
    i.seller_id,
    ROUND(i.price, 2) AS item_price,
    ROUND(i.freight_value, 2) AS freight_value,
    ROUND(i.price + i.freight_value, 2) AS item_gross_total,
    p.payment_type,
    r.review_score
FROM olist_orders o
INNER JOIN olist_customers c                   ON o.customer_id = c.customer_id
INNER JOIN olist_order_items i                 ON o.order_id    = i.order_id
INNER JOIN olist_products_dataset pr           ON i.product_id  = pr.product_id
LEFT  JOIN product_category_name_translation t ON pr.product_category_name = t.product_category_name
LEFT  JOIN olist_order_payments p              ON o.order_id    = p.order_id AND p.payment_sequential = 1
LEFT  JOIN olist_order_reviews r               ON o.order_id    = r.order_id;

-- Query the view: Top 5 sellers by gross revenue and average review score
SELECT
    seller_id,
    COUNT(order_id) AS items_sold,
    ROUND(SUM(item_gross_total), 2) AS gross_revenue,
    ROUND(AVG(review_score), 2) AS avg_review_score
FROM v_olist_order_summary
WHERE order_status = 'delivered'
GROUP BY seller_id
ORDER BY gross_revenue DESC
LIMIT 5;

-- Q12: Query Optimization — Indexes & EXPLAIN QUERY PLAN (BEFORE vs AFTER)
EXPLAIN QUERY PLAN
SELECT order_id, customer_id, order_purchase_timestamp
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp BETWEEN '2018-01-01' AND '2018-08-31'
ORDER BY order_purchase_timestamp;

-- Create indexes on frequently filtered and joined columns
CREATE INDEX idx_olist_orders_status_date ON olist_orders(order_status, order_purchase_timestamp);
CREATE INDEX idx_olist_orders_customer    ON olist_orders(customer_id);
CREATE INDEX idx_olist_items_product      ON olist_order_items(product_id);
CREATE INDEX idx_olist_items_seller       ON olist_order_items(seller_id);
CREATE INDEX idx_olist_customers_state    ON olist_customers(customer_state);

-- Re-run EXPLAIN QUERY PLAN after index creation
EXPLAIN QUERY PLAN
SELECT order_id, customer_id, order_purchase_timestamp
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp BETWEEN '2018-01-01' AND '2018-08-31'
ORDER BY order_purchase_timestamp;
