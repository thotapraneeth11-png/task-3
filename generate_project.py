import os
import random
import sqlite3
from datetime import date, timedelta

OUT_DIR = r"c:\Users\BHANU SANJAY\Downloads\Google Flow – AI creative studio for video, images and custom tools_files\task3-sql-data-analysis"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "screenshots"), exist_ok=True)

random.seed(42)

customers = [
    (1, "Aarav Sharma", "North", "2024-01-12"),
    (2, "Priya Patel", "West", "2024-01-25"),
    (3, "Rohan Verma", "North", "2024-02-08"),
    (4, "Ananya Iyer", "South", "2024-02-19"),
    (5, "Vikram Singh", "North", "2024-03-03"),
    (6, "Sneha Reddy", "South", "2024-03-14"),
    (7, "Kabir Mehta", "West", "2024-03-27"),
    (8, "Meera Nair", "South", "2024-04-09"),
    (9, "Arjun Kapoor", "East", "2024-04-21"),
    (10, "Divya Joshi", None, "2024-05-05"),          # NULL region
    (11, "Siddharth Rao", "South", "2024-05-18"),
    (12, "Neha Gupta", "North", "2024-06-02"),
    (13, "Karan Malhotra", "West", "2024-06-15"),
    (14, "Pooja Desai", "West", "2024-06-29"),
    (15, "Aditya Kulkarni", "South", "2024-07-11"),
    (16, "Riya Chatterjee", "East", "2024-07-24"),
    (17, "Manish Tiwari", "North", "2024-08-06"),
    (18, "Tanvi Joshi", "West", "2024-08-19"),
    (19, "Nikhil Bansal", None, "2024-09-01"),        # NULL region
    (20, "Kavya Menon", "South", "2024-09-14"),
    (21, "Harsh Vardhan", "East", "2024-09-28"),
    (22, "Shreya Bose", "East", "2024-10-10"),
    (23, "Devansh Agarwal", "North", "2024-10-22"),
    (24, "Ishita Sinha", "East", "2024-11-04"),
    (25, "Pranav Jain", "West", "2024-11-17"),
    (26, "Aisha Khan", "North", "2024-12-01"),
    (27, "Gaurav Mishra", "North", "2024-12-15"),
    (28, "Nandini Pillai", "South", "2025-01-09"),
    (29, "Suresh Kumar", None, "2025-01-23"),         # NULL region
    (30, "Bhavna Shah", "West", "2025-02-07"),
    (31, "Tushar Pandey", "East", "2025-02-20"),
    (32, "Kritika Arora", "North", "2025-03-06"),
    # Customers 33, 34, 35 intentionally have NO orders (for LEFT JOIN demonstration)
    (33, "Rajat Chopra", "West", "2025-03-19"),
    (34, "Simran Kaur", None, "2025-04-02"),          # NULL region + no orders
    (35, "Omkar Joshi", "South", "2025-04-15"),
]

products = [
    (101, "Wireless Noise-Canceling Headphones", "Electronics", 149.99),
    (102, "Mechanical Keyboard", "Electronics", 89.50),
    (103, "4K USB-C Monitor", "Electronics", 329.00),
    (104, "Ergonomic Wireless Mouse", "Electronics", 45.00),
    (105, "Portable SSD 1TB", "Electronics", 109.99),
    (106, "Standing Desk Converter", "Home & Office", 199.00),
    (107, "LED Desk Lamp", "Home & Office", 39.99),
    (108, "Lumbar Support Cushion", "Home & Office", 34.50),
    (109, "Insulated Water Bottle", "Lifestyle", 24.99),
    (110, "Canvas Laptop Backpack", "Lifestyle", 64.00),
    (111, "Smart Fitness Watch", "Wearables", 179.00),
    (112, "Bluetooth Earbuds", "Wearables", 59.99),
    (113, "Ceramic Pour-Over Set", "Kitchen", 42.00),
    (114, "Electric Burr Grinder", "Kitchen", 74.99),
    (115, "Stainless Travel Mug", "Kitchen", 28.50),
    (116, "Hardcover Dot-Grid Notebook", "Home & Office", 18.00),
    # Products 117, 118 intentionally have NO orders (for RIGHT JOIN demonstration)
    (117, "Smart Air Purifier Pro", "Home & Office", 249.00),
    (118, "Solar Camping Lantern", "Lifestyle", 49.99),
]

statuses = ["completed"] * 68 + ["shipped"] * 12 + ["pending"] * 8 + ["cancelled"] * 7 + ["returned"] * 5

# Weight regions slightly so North & West show stronger revenue (clear key findings)
active_customers = [c[0] for c in customers if c[0] <= 32]
cust_weights = []
for c in customers[:32]:
    if c[2] == "North":
        cust_weights.append(1.5)
    elif c[2] == "West":
        cust_weights.append(1.3)
    elif c[2] == "South":
        cust_weights.append(1.1)
    elif c[2] == "East":
        cust_weights.append(0.8)
    else:
        cust_weights.append(0.7)

orderable_products = products[:16]
prod_weights = [
    1.5, 1.3, 1.1, 1.4, 1.2,  # Electronics
    0.9, 1.1, 0.8,            # Home & Office
    1.2, 1.0,                 # Lifestyle
    1.3, 1.5,                 # Wearables
    0.7, 0.8, 1.0, 0.9,       # Kitchen / Office
]

start_date = date(2025, 1, 1)
end_date = date(2025, 12, 10)
days_span = (end_date - start_date).days

orders = []
for oid in range(1001, 1131):  # 130 orders
    cid = random.choices(active_customers, weights=cust_weights, k=1)[0]
    prod = random.choices(orderable_products, weights=prod_weights, k=1)[0]
    pid, _, _, base_price = prod
    # Slight seasonal bias toward Q4
    offset = int((random.random() ** 0.85) * days_span)
    odate = (start_date + timedelta(days=offset)).isoformat()
    qty = random.choices([1, 2, 3, 4], weights=[55, 25, 13, 7], k=1)[0]
    # Small occasional promo discount
    discount = random.choices([1.0, 0.95, 0.90, 0.85], weights=[65, 15, 12, 8], k=1)[0]
    unit_price = round(base_price * discount, 2)
    status = random.choice(statuses)
    orders.append((oid, cid, pid, odate, qty, unit_price, status))

# Introduce 3 realistic NULL values in orders.unit_price to demonstrate COALESCE/NULL handling
# (keep orders 1015, 1062, 1108 with NULL unit_price)
for idx in [14, 61, 107]:
    oid, cid, pid, odate, qty, _, status = orders[idx]
    orders[idx] = (oid, cid, pid, odate, qty, None, status)

def sql_val(v):
    if v is None:
        return "NULL"
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    return str(v)

sql_lines = []
sql_lines.append("-- ============================================================================")
sql_lines.append("-- Data Analyst Internship - Task 3: SQL for Data Analysis")
sql_lines.append("-- Database: SQLite (ecommerce.db)")
sql_lines.append("-- Run via:  sqlite3 ecommerce.db < task3_queries.sql")
sql_lines.append("-- ============================================================================")
sql_lines.append("")
sql_lines.append("PRAGMA foreign_keys = ON;")
sql_lines.append("")
sql_lines.append("-- Drop existing objects so this script can be re-run cleanly")
sql_lines.append("DROP VIEW IF EXISTS v_order_summary;")
sql_lines.append("DROP INDEX IF EXISTS idx_orders_customer;")
sql_lines.append("DROP INDEX IF EXISTS idx_orders_product;")
sql_lines.append("DROP INDEX IF EXISTS idx_orders_date_status;")
sql_lines.append("DROP INDEX IF EXISTS idx_customers_region;")
sql_lines.append("DROP TABLE IF EXISTS orders;")
sql_lines.append("DROP TABLE IF EXISTS products;")
sql_lines.append("DROP TABLE IF EXISTS customers;")
sql_lines.append("")
sql_lines.append("-- ============================================================================")
sql_lines.append("-- 1. SCHEMA CREATION")
sql_lines.append("-- ============================================================================")
sql_lines.append("""
-- Customers table: stores customer profile and regional information (region may be NULL)
CREATE TABLE customers (
    customer_id  INTEGER PRIMARY KEY,
    name         TEXT    NOT NULL,
    region       TEXT,
    signup_date  TEXT    NOT NULL
);

-- Products table: stores the product catalog with category and list price
CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY,
    name         TEXT    NOT NULL,
    category     TEXT    NOT NULL,
    price        REAL    NOT NULL CHECK (price >= 0)
);

-- Orders table: transactional table linking customers and products (unit_price may be NULL if promo/price pending)
CREATE TABLE orders (
    order_id     INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL,
    product_id   INTEGER NOT NULL,
    order_date   TEXT    NOT NULL,
    quantity     INTEGER NOT NULL CHECK (quantity > 0),
    unit_price   REAL,
    status       TEXT    NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id)  REFERENCES products(product_id)
);
""".strip())
sql_lines.append("")
sql_lines.append("-- ============================================================================")
sql_lines.append("-- 2. DATA INSERTION (35 customers, 18 products, 130 orders)")
sql_lines.append("-- ============================================================================")
sql_lines.append("")
sql_lines.append("-- Insert sample customers (4 have NULL region; 3 have no orders)")
sql_lines.append("INSERT INTO customers (customer_id, name, region, signup_date) VALUES")
for i, c in enumerate(customers):
    sep = "," if i < len(customers) - 1 else ";"
    sql_lines.append(f"    ({', '.join(sql_val(x) for x in c)}){sep}")
sql_lines.append("")
sql_lines.append("-- Insert sample products (2 have no orders)")
sql_lines.append("INSERT INTO products (product_id, name, category, price) VALUES")
for i, p in enumerate(products):
    sep = "," if i < len(products) - 1 else ";"
    sql_lines.append(f"    ({', '.join(sql_val(x) for x in p)}){sep}")
sql_lines.append("")
sql_lines.append("-- Insert 130 realistic ecommerce orders (3 have NULL unit_price)")
sql_lines.append("INSERT INTO orders (order_id, customer_id, product_id, order_date, quantity, unit_price, status) VALUES")
for i, o in enumerate(orders):
    sep = "," if i < len(orders) - 1 else ";"
    sql_lines.append(f"    ({', '.join(sql_val(x) for x in o)}){sep}")
sql_lines.append("")
sql_lines.append("""
-- ============================================================================
-- 3. ANALYTICAL QUERIES
-- ============================================================================

-- Q01: Verify row counts across all tables after loading the dataset
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL
SELECT 'products',  COUNT(*) FROM products
UNION ALL
SELECT 'orders',    COUNT(*) FROM orders;

-- Q02: SELECT, WHERE, ORDER BY
-- Retrieve the top 10 highest-value completed orders with non-null unit prices
SELECT
    order_id,
    customer_id,
    product_id,
    order_date,
    quantity,
    ROUND(unit_price, 2) AS unit_price,
    ROUND(quantity * unit_price, 2) AS line_total
FROM orders
WHERE status = 'completed'
  AND unit_price IS NOT NULL
ORDER BY line_total DESC
LIMIT 10;

-- Q03: GROUP BY, HAVING, SUM, AVG
-- Summarize completed order count, units sold, total revenue, and average order value by category
-- Filters to categories with at least 10 completed orders using HAVING
SELECT
    p.category,
    COUNT(o.order_id) AS completed_orders,
    SUM(o.quantity) AS units_sold,
    ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS total_revenue,
    ROUND(AVG(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS avg_order_value
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
WHERE o.status = 'completed'
GROUP BY p.category
HAVING COUNT(o.order_id) >= 10
ORDER BY total_revenue DESC;

-- Q04: Monthly revenue trend using GROUP BY and strftime
-- Tracks completed order volume and revenue across each month of 2025
SELECT
    strftime('%Y-%m', o.order_date) AS order_month,
    COUNT(o.order_id) AS orders_count,
    ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS monthly_revenue,
    ROUND(AVG(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS avg_order_value
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
WHERE o.status = 'completed'
GROUP BY order_month
ORDER BY order_month ASC;

-- Q05: INNER JOIN
-- Top 10 customers by total completed spend (only includes customers with completed orders)
SELECT
    c.customer_id,
    c.name AS customer_name,
    COALESCE(c.region, 'Unknown') AS region,
    COUNT(o.order_id) AS completed_orders,
    ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS total_spend
FROM customers c
INNER JOIN orders o   ON c.customer_id = o.customer_id
INNER JOIN products p ON o.product_id  = p.product_id
WHERE o.status = 'completed'
GROUP BY c.customer_id, c.name, c.region
ORDER BY total_spend DESC
LIMIT 10;

-- Q06: LEFT JOIN
-- Identify customers who have never placed an order (churn/activation opportunities)
SELECT
    c.customer_id,
    c.name AS customer_name,
    COALESCE(c.region, 'Unknown') AS region,
    c.signup_date,
    COUNT(o.order_id) AS order_count
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name, c.region, c.signup_date
HAVING COUNT(o.order_id) = 0
ORDER BY c.signup_date ASC;

-- Q07: RIGHT JOIN (supported natively in SQLite 3.39+)
-- Audit product catalog to find products with zero orders (unsold inventory)
SELECT
    p.product_id,
    p.name AS product_name,
    p.category,
    ROUND(p.price, 2) AS list_price,
    COUNT(o.order_id) AS times_ordered
FROM orders o
RIGHT JOIN products p ON o.product_id = p.product_id
GROUP BY p.product_id, p.name, p.category, p.price
HAVING COUNT(o.order_id) = 0
ORDER BY p.product_id ASC;

-- Q08a: Scalar subquery
-- List products whose catalog price is higher than the overall average product price
SELECT
    product_id,
    name AS product_name,
    category,
    ROUND(price, 2) AS price,
    ROUND((SELECT AVG(price) FROM products), 2) AS avg_catalog_price
FROM products
WHERE price > (SELECT AVG(price) FROM products)
ORDER BY price DESC;

-- Q08b: Derived-table subquery for Average Revenue Per User (ARPU)
-- Computes total completed revenue, paying customers, total customers, and ARPU
SELECT
    ROUND(SUM(user_rev.total_spend), 2) AS total_completed_revenue,
    COUNT(user_rev.customer_id) AS paying_customers,
    (SELECT COUNT(*) FROM customers) AS total_customers,
    ROUND(AVG(user_rev.total_spend), 2) AS arpu_paying_users,
    ROUND(SUM(user_rev.total_spend) / (SELECT COUNT(*) FROM customers), 2) AS arpu_all_customers
FROM (
    SELECT
        o.customer_id,
        SUM(o.quantity * COALESCE(o.unit_price, p.price)) AS total_spend
    FROM orders o
    INNER JOIN products p ON o.product_id = p.product_id
    WHERE o.status = 'completed'
    GROUP BY o.customer_id
) AS user_rev;

-- Q09: NULL handling with IS NULL and COALESCE
-- Compare orders/revenue by region, cleanly bucketing missing regions as 'Unknown'
SELECT
    COALESCE(c.region, 'Unknown') AS region,
    COUNT(DISTINCT c.customer_id) AS customers_with_orders,
    COUNT(o.order_id) AS total_orders,
    SUM(CASE WHEN o.unit_price IS NULL THEN 1 ELSE 0 END) AS null_price_orders,
    ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS total_revenue
FROM customers c
LEFT JOIN orders o   ON c.customer_id = o.customer_id AND o.status = 'completed'
LEFT JOIN products p ON o.product_id  = p.product_id
GROUP BY COALESCE(c.region, 'Unknown')
ORDER BY total_revenue DESC;

-- Q10: CREATE VIEW for reusable analysis
-- Combines customers, orders, and products with fallback pricing for NULL unit_price
CREATE VIEW v_order_summary AS
SELECT
    o.order_id,
    o.order_date,
    strftime('%Y-%m', o.order_date) AS order_month,
    o.status,
    c.customer_id,
    c.name AS customer_name,
    COALESCE(c.region, 'Unknown') AS region,
    p.product_id,
    p.name AS product_name,
    p.category,
    o.quantity,
    COALESCE(o.unit_price, p.price) AS effective_price,
    ROUND(o.quantity * COALESCE(o.unit_price, p.price), 2) AS line_total
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
INNER JOIN products p  ON o.product_id  = p.product_id;

-- Query the view: Order volume and revenue broken down by order status
SELECT
    status,
    COUNT(*) AS order_count,
    ROUND(SUM(line_total), 2) AS total_amount,
    ROUND(AVG(line_total), 2) AS avg_amount
FROM v_order_summary
GROUP BY status
ORDER BY total_amount DESC;

-- Q11: Query optimization with indexes and EXPLAIN QUERY PLAN
-- BEFORE creating indexes: inspect query plan for filtered date/status lookup and region join
EXPLAIN QUERY PLAN
SELECT order_id, customer_id, order_date, quantity, unit_price
FROM orders
WHERE status = 'completed'
  AND order_date BETWEEN '2025-07-01' AND '2025-12-31'
ORDER BY order_date;

-- Create targeted indexes on frequently filtered and joined columns
CREATE INDEX idx_orders_customer    ON orders(customer_id);
CREATE INDEX idx_orders_product     ON orders(product_id);
CREATE INDEX idx_orders_date_status ON orders(status, order_date);
CREATE INDEX idx_customers_region   ON customers(region);

-- AFTER creating indexes: re-run EXPLAIN QUERY PLAN to confirm index usage
EXPLAIN QUERY PLAN
SELECT order_id, customer_id, order_date, quantity, unit_price
FROM orders
WHERE status = 'completed'
  AND order_date BETWEEN '2025-07-01' AND '2025-12-31'
ORDER BY order_date;
""".strip())

sql_path = os.path.join(OUT_DIR, "task3_queries.sql")
with open(sql_path, "w", encoding="utf-8") as f:
    f.write("\n".join(sql_lines) + "\n")

# Build ecommerce.db directly by executing task3_queries.sql
db_path = os.path.join(OUT_DIR, "ecommerce.db")
if os.path.exists(db_path):
    os.remove(db_path)

conn = sqlite3.connect(db_path)
with open(sql_path, "r", encoding="utf-8") as f:
    conn.executescript(f.read())
conn.commit()

# Sanity check
for tbl in ["customers", "products", "orders"]:
    cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
    print(f"{tbl}: {cnt} rows")

null_regions = conn.execute("SELECT COUNT(*) FROM customers WHERE region IS NULL").fetchone()[0]
null_prices = conn.execute("SELECT COUNT(*) FROM orders WHERE unit_price IS NULL").fetchone()[0]
print(f"NULL regions: {null_regions}, NULL unit_prices: {null_prices}")

print("\n--- CATEGORY REVENUE ---")
for r in conn.execute("""
    SELECT p.category, COUNT(*), SUM(o.quantity), ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2)
    FROM orders o JOIN products p ON o.product_id = p.product_id
    WHERE o.status='completed' GROUP BY p.category ORDER BY 4 DESC
""").fetchall():
    print(r)

print("\n--- REGION REVENUE ---")
for r in conn.execute("""
    SELECT COALESCE(c.region,'Unknown'), COUNT(o.order_id), ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2)
    FROM customers c LEFT JOIN orders o ON c.customer_id=o.customer_id AND o.status='completed'
    LEFT JOIN products p ON o.product_id=p.product_id
    GROUP BY 1 ORDER BY 3 DESC
""").fetchall():
    print(r)

print("\n--- EXPLAIN QUERY PLAN (WITH INDEXES) ---")
for r in conn.execute("""
    EXPLAIN QUERY PLAN
    SELECT order_id, customer_id, order_date, quantity, unit_price
    FROM orders
    WHERE status = 'completed'
      AND order_date BETWEEN '2025-07-01' AND '2025-12-31'
    ORDER BY order_date
""").fetchall():
    print(r)

print("\n--- ARPU ---")
print(conn.execute("""
    SELECT
        ROUND(SUM(user_rev.total_spend), 2),
        COUNT(user_rev.customer_id),
        (SELECT COUNT(*) FROM customers),
        ROUND(AVG(user_rev.total_spend), 2),
        ROUND(SUM(user_rev.total_spend) / (SELECT COUNT(*) FROM customers), 2)
    FROM (
        SELECT o.customer_id, SUM(o.quantity * COALESCE(o.unit_price, p.price)) AS total_spend
        FROM orders o JOIN products p ON o.product_id=p.product_id
        WHERE o.status='completed' GROUP BY o.customer_id
    ) user_rev
""").fetchall())

conn.close()
print("\nSUCCESS: task3_queries.sql and ecommerce.db generated.")
