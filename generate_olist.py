import os
import random
import sqlite3
from datetime import datetime, timedelta

OUT_DIR = r"c:\Users\BHANU SANJAY\Downloads\Google Flow – AI creative studio for video, images and custom tools_files\task3-sql-data-analysis"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "screenshots"), exist_ok=True)

random.seed(2025)

def hex_id(prefix, num):
    return f"{prefix}{num:05d}olist{((num * 7919) % 99999):05d}"

# 1. Category translations (authentic Olist Portuguese -> English)
categories = [
    ("cama_mesa_banho", "bed_bath_table"),
    ("beleza_saude", "health_beauty"),
    ("esporte_lazer", "sports_leisure"),
    ("informatica_acessorios", "computers_accessories"),
    ("moveis_decoracao", "furniture_decor"),
    ("utilidades_domesticas", "housewares"),
    ("relogios_presentes", "watches_gifts"),
    ("telefonia", "telephony"),
    ("automotivo", "auto"),
    ("brinquedos", "toys"),
]

# 2. Cities & states (authentic Olist distribution weighted toward SP, RJ, MG, DF, PR)
cities = [
    ("sao paulo", "SP", 1310, 4.0),
    ("campinas", "SP", 13010, 1.5),
    ("rio de janeiro", "RJ", 20040, 2.5),
    ("niteroi", "RJ", 24020, 0.8),
    ("belo horizonte", "MG", 30130, 1.8),
    ("brasilia", "DF", 70040, 1.3),
    ("curitiba", "PR", 80010, 1.2),
    ("porto alegre", "RS", 90010, 1.0),
    ("florianopolis", "SC", 88010, 0.8),
    ("salvador", "BA", 40010, 0.9),
    ("recife", "PE", 50010, 0.7),
    ("goiania", "GO", 74000, 0.7),
]

# 3. Customers (60 total: 5 with NULL customer_state, 4 with zero orders for LEFT JOIN)
customers = []
for i in range(1, 61):
    cid = hex_id("cust", i)
    cuid = hex_id("uniq", i if i <= 54 else i - 20)  # a few repeat unique customers
    city, state, zprefix, _ = random.choices(cities, weights=[c[3] for c in cities], k=1)[0]
    if i in (10, 22, 35, 48, 59):
        state = None  # NULL state for NULL handling demo
    customers.append((cid, cuid, zprefix + (i * 7) % 80, city, state))

# 4. Sellers (12 sellers)
sellers = []
for i in range(1, 13):
    sid = hex_id("sell", i)
    city, state, zprefix, _ = cities[i - 1]
    sellers.append((sid, zprefix + 5, city, state))

# 5. Products (20 products: 2 with NULL category, 2 with ZERO orders for RIGHT JOIN)
products = []
cat_keys = [c[0] for c in categories]
for i in range(1, 21):
    pid = hex_id("prod", i)
    if i in (17, 18):
        cname = None  # NULL category
    else:
        cname = cat_keys[(i - 1) % len(cat_keys)]
    name_len = random.randint(28, 62)
    desc_len = random.randint(180, 1400)
    photos = random.randint(1, 5)
    weight = random.randint(150, 8500)
    length = random.randint(16, 65)
    height = random.randint(5, 40)
    width = random.randint(12, 45)
    products.append((pid, cname, name_len, desc_len, photos, weight, length, height, width))

# Product base prices (BRL)
base_prices = {}
for i, p in enumerate(products, start=1):
    cname = p[1]
    if cname in ("relogios_presentes", "informatica_acessorios", "moveis_decoracao"):
        base_prices[p[0]] = round(random.uniform(120, 480), 2)
    elif cname in ("beleza_saude", "esporte_lazer", "automotivo"):
        base_prices[p[0]] = round(random.uniform(55, 220), 2)
    else:
        base_prices[p[0]] = round(random.uniform(25, 140), 2)

# 6. Orders (150 orders spanning Oct 2016 – Aug 2018), Items, Payments, Reviews
orders = []
order_items = []
order_payments = []
order_reviews = []

active_customer_ids = [c[0] for c in customers[:56]]  # customers 57..60 have NO orders
orderable_product_ids = [p[0] for p in products[:18]]  # products 19..20 have NO orders

pay_types = ["credit_card"] * 72 + ["boleto"] * 19 + ["voucher"] * 6 + ["debit_card"] * 3
status_pool = ["delivered"] * 84 + ["shipped"] * 6 + ["processing"] * 4 + ["invoiced"] * 3 + ["canceled"] * 3

# Date distribution matching Olist 2016 (tiny) -> 2017 (growing) -> 2018 (peak)
def random_order_dt():
    yr = random.choices([2016, 2017, 2018], weights=[5, 42, 53], k=1)[0]
    if yr == 2016:
        start = datetime(2016, 10, 1)
        end = datetime(2016, 12, 28)
    elif yr == 2017:
        start = datetime(2017, 1, 1)
        end = datetime(2017, 12, 31)
    else:
        start = datetime(2018, 1, 1)
        end = datetime(2018, 8, 28)
    delta = (end - start).days
    d = start + timedelta(days=random.randint(0, delta), hours=random.randint(8, 22), minutes=random.randint(0, 59))
    return d

for i in range(1, 151):
    oid = hex_id("ordr", i)
    cid = random.choice(active_customer_ids)
    status = random.choice(status_pool)
    purch_dt = random_order_dt()
    appr_dt = purch_dt + timedelta(hours=random.randint(1, 36)) if status != "canceled" else None
    est_dt = purch_dt + timedelta(days=random.randint(14, 30))
    if status == "delivered":
        carr_dt = appr_dt + timedelta(days=random.randint(1, 4))
        deliv_dt = carr_dt + timedelta(days=random.randint(3, 18))
    elif status == "shipped":
        carr_dt = appr_dt + timedelta(days=random.randint(1, 4))
        deliv_dt = None
    else:
        carr_dt = None
        deliv_dt = None

    fmt = lambda dt: dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None
    orders.append((oid, cid, status, fmt(purch_dt), fmt(appr_dt), fmt(carr_dt), fmt(deliv_dt), fmt(est_dt)))

    # 1 to 2 items per order
    n_items = random.choices([1, 2], weights=[85, 15], k=1)[0]
    order_total = 0.0
    for item_seq in range(1, n_items + 1):
        pid = random.choice(orderable_product_ids)
        sid = random.choice([s[0] for s in sellers])
        ship_lim = (purch_dt + timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")
        price = base_prices[pid]
        freight = round(random.uniform(11.50, 48.90), 2)
        order_total += price + freight
        order_items.append((oid, item_seq, pid, sid, ship_lim, price, freight))

    # Payment
    ptype = random.choice(pay_types)
    inst = random.choices([1, 2, 3, 4, 6, 10], weights=[40, 15, 15, 10, 12, 8], k=1)[0] if ptype == "credit_card" else 1
    order_payments.append((oid, 1, ptype, inst, round(order_total, 2)))

    # Review (140 of 150 orders have reviews)
    if i <= 140:
        rid = hex_id("revw", i)
        if status == "canceled":
            score = random.choices([1, 2], weights=[75, 25], k=1)[0]
        else:
            score = random.choices([5, 4, 3, 2, 1], weights=[58, 19, 8, 5, 10], k=1)[0]
        title = random.choice([None, None, "Great!", "Good quality", "Fast delivery", "Damaged box"])
        msg = random.choice([None, None, "Arrived on time and well packaged.", "Product matches description.", "Delivery took longer than expected."])
        r_create = (deliv_dt if deliv_dt else purch_dt + timedelta(days=15)).strftime("%Y-%m-%d %H:%M:%S")
        r_ans = ((deliv_dt if deliv_dt else purch_dt + timedelta(days=15)) + timedelta(hours=random.randint(6, 72))).strftime("%Y-%m-%d %H:%M:%S")
        order_reviews.append((rid, oid, score, title, msg, r_create, r_ans))

def sql_val(v):
    if v is None:
        return "NULL"
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    return str(v)

def emit_inserts(table, cols, rows):
    lines = [f"INSERT INTO {table} ({', '.join(cols)}) VALUES"]
    for idx, r in enumerate(rows):
        sep = "," if idx < len(rows) - 1 else ";"
        lines.append(f"    ({', '.join(sql_val(x) for x in r)}){sep}")
    return "\n".join(lines)

sql_script = f"""-- ============================================================================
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

{emit_inserts("product_category_name_translation", ["product_category_name","product_category_name_english"], categories)}

{emit_inserts("olist_customers", ["customer_id","customer_unique_id","customer_zip_code_prefix","customer_city","customer_state"], customers)}

{emit_inserts("olist_sellers", ["seller_id","seller_zip_code_prefix","seller_city","seller_state"], sellers)}

{emit_inserts("olist_products_dataset", ["product_id","product_category_name","product_name_lenght","product_description_lenght","product_photos_qty","product_weight_g","product_length_cm","product_height_cm","product_width_cm"], products)}

{emit_inserts("olist_orders", ["order_id","customer_id","order_status","order_purchase_timestamp","order_approved_at","order_delivered_carrier_date","order_delivered_customer_date","order_estimated_delivery_date"], orders)}

{emit_inserts("olist_order_items", ["order_id","order_item_id","product_id","seller_id","shipping_limit_date","price","freight_value"], order_items)}

{emit_inserts("olist_order_payments", ["order_id","payment_sequential","payment_type","payment_installments","payment_value"], order_payments)}

{emit_inserts("olist_order_reviews", ["review_id","order_id","review_score","review_comment_title","review_comment_message","review_creation_date","review_answer_timestamp"], order_reviews)}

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
"""

sql_path = os.path.join(OUT_DIR, "task3_queries.sql")
with open(sql_path, "w", encoding="utf-8") as f:
    f.write(sql_script.strip() + "\n")

db_path = os.path.join(OUT_DIR, "ecommerce.db")
if os.path.exists(db_path):
    os.remove(db_path)

conn = sqlite3.connect(db_path)
with open(sql_path, "r", encoding="utf-8") as f:
    conn.executescript(f.read())
conn.commit()

# Verify key metrics
for tbl in [
    "olist_customers", "olist_sellers", "product_category_name_translation",
    "olist_products_dataset", "olist_orders", "olist_order_items",
    "olist_order_payments", "olist_order_reviews"
]:
    print(f"{tbl}: {conn.execute(f'SELECT COUNT(*) FROM {tbl}').fetchone()[0]}")

print("\nTOP CITIES:", conn.execute("""
SELECT c.customer_city, COALESCE(c.customer_state, 'Unknown'), COUNT(DISTINCT o.order_id), ROUND(SUM(p.payment_value), 2)
FROM olist_customers c INNER JOIN olist_orders o ON c.customer_id=o.customer_id
INNER JOIN olist_order_payments p ON o.order_id=p.order_id
WHERE o.order_status='delivered' GROUP BY 1,2 ORDER BY 4 DESC LIMIT 5
""").fetchall())

print("\nARPU:", conn.execute("""
SELECT ROUND(SUM(u.total_spend), 2), COUNT(u.customer_unique_id),
       (SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers),
       ROUND(AVG(u.total_spend), 2),
       ROUND(SUM(u.total_spend)/(SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers), 2)
FROM (SELECT c.customer_unique_id, SUM(p.payment_value) AS total_spend
      FROM olist_customers c INNER JOIN olist_orders o ON c.customer_id=o.customer_id
      INNER JOIN olist_order_payments p ON o.order_id=p.order_id
      WHERE o.order_status='delivered' GROUP BY c.customer_unique_id) u
""").fetchall())

print("\nTOP CATEGORIES:", conn.execute("""
SELECT COALESCE(t.product_category_name_english,'uncategorized'), COUNT(*), ROUND(SUM(i.price),2)
FROM olist_order_items i INNER JOIN olist_orders o ON i.order_id=o.order_id
INNER JOIN olist_products_dataset pr ON i.product_id=pr.product_id
LEFT JOIN product_category_name_translation t ON pr.product_category_name=t.product_category_name
WHERE o.order_status='delivered' GROUP BY 1 HAVING COUNT(*) >= 10 ORDER BY 3 DESC
""").fetchall())

print("\nPAYMENT TYPES:", conn.execute("""
SELECT p.payment_type, COUNT(DISTINCT p.order_id), ROUND(SUM(p.payment_value),2),
       ROUND(100.0*SUM(CASE WHEN r.review_score=5 THEN 1 ELSE 0 END)/COUNT(r.review_id), 1)
FROM olist_order_payments p LEFT JOIN olist_order_reviews r ON p.order_id=r.order_id
GROUP BY 1 ORDER BY 3 DESC
""").fetchall())

conn.close()
print("\nSUCCESS: Olist ecommerce.db & task3_queries.sql generated!")
