import os
import sqlite3
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"c:\Users\BHANU SANJAY\Downloads\Google Flow – AI creative studio for video, images and custom tools_files\task3-sql-data-analysis"
DB_PATH = os.path.join(OUT_DIR, "ecommerce.db")
SHOT_DIR = os.path.join(OUT_DIR, "screenshots")
os.makedirs(SHOT_DIR, exist_ok=True)

def load_mono_font(size):
    candidates = [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
        r"C:\Windows\Fonts\cour.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def load_sans_font(size, bold=False):
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

FONT_MONO = load_mono_font(16)
FONT_MONO_SM = load_mono_font(14)
FONT_TITLE = load_sans_font(18, bold=True)
FONT_SUB = load_sans_font(13, bold=False)

BG = (15, 23, 42)         # slate-900
HEADER_BG = (30, 41, 59)  # slate-800
BORDER = (51, 65, 85)     # slate-700
TEXT = (226, 232, 240)    # slate-200
MUTED = (148, 163, 184)   # slate-400
ACCENT = (56, 189, 248)   # sky-400
GREEN = (74, 222, 128)    # green-400
AMBER = (251, 191, 36)    # amber-400
PROMPT = (167, 139, 250)  # violet-400

def format_table(headers, rows):
    str_rows = [[("NULL" if v is None else str(v)) for v in r] for r in rows]
    widths = [len(str(h)) for h in headers]
    for r in str_rows:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], len(cell))
    def sep(ch="-", corner="+"):
        return corner + corner.join(ch * (w + 2) for w in widths) + corner
    def fmt_row(vals):
        return "| " + " | ".join(str(v).ljust(widths[i]) for i, v in enumerate(vals)) + " |"
    lines = [sep("-", "+"), fmt_row(headers), sep("=", "+")]
    for r in str_rows:
        lines.append(fmt_row(r))
    lines.append(sep("-", "+"))
    lines.append(f"({len(str_rows)} row{'s' if len(str_rows) != 1 else ''})")
    return lines

def render_terminal_png(filename, title, subtitle, blocks):
    """
    blocks: list of dicts with {'type': 'cmd'|'note'|'table'|'good'|'warn', 'lines': [...]}
    """
    pad_x = 28
    pad_y = 20
    header_h = 62
    line_h = 22

    # Measure width
    max_chars = max(len(title) + 6, len(subtitle) + 6, 86)
    total_lines = 0
    for b in blocks:
        for ln in b["lines"]:
            max_chars = max(max_chars, len(ln) + 2)
        total_lines += len(b["lines"]) + 1

    # Estimate character width with font
    bbox = FONT_MONO.getbbox("M")
    char_w = bbox[2] - bbox[0]
    img_w = max(920, int(max_chars * char_w) + pad_x * 2 + 24)
    img_h = header_h + pad_y * 2 + total_lines * line_h + 12

    img = Image.new("RGB", (img_w, img_h), BG)
    draw = ImageDraw.Draw(img)

    # Header bar
    draw.rectangle([(0, 0), (img_w, header_h)], fill=HEADER_BG)
    draw.line([(0, header_h), (img_w, header_h)], fill=BORDER, width=2)

    # macOS-style window dots
    for idx, color in enumerate([(248, 113, 113), (251, 191, 36), (74, 222, 128)]):
        cx = 22 + idx * 20
        draw.ellipse([(cx - 6, 24), (cx + 6, 36)], fill=color)

    draw.text((88, 12), title, font=FONT_TITLE, fill=TEXT)
    draw.text((88, 37), subtitle, font=FONT_SUB, fill=MUTED)

    y = header_h + pad_y
    for b in blocks:
        btype = b["type"]
        color = TEXT
        if btype == "cmd":
            color = PROMPT
        elif btype == "note":
            color = ACCENT
        elif btype == "good":
            color = GREEN
        elif btype == "warn":
            color = AMBER
        elif btype == "muted":
            color = MUTED

        for ln in b["lines"]:
            draw.text((pad_x, y), ln, font=FONT_MONO, fill=color)
            y += line_h
        y += int(line_h * 0.65)

    # Outer border
    draw.rectangle([(0, 0), (img_w - 1, img_h - 1)], outline=BORDER, width=2)

    out_path = os.path.join(SHOT_DIR, filename)
    img.save(out_path, "PNG")
    print(f"Saved {filename} ({img_w}x{img_h})")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

def q(sql):
    cur.execute(sql)
    headers = [d[0] for d in cur.description]
    rows = cur.fetchall()
    return headers, rows

# 01_schema.png
h1, r1 = q("""
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders;
""")
h2, r2 = q("PRAGMA table_info(orders);")
render_terminal_png(
    "01_schema.png",
    "01 — Database Schema & Row Counts",
    "SQLite 3.49.1 | ecommerce.db | Tables: customers, products, orders",
    [
        {"type": "cmd", "lines": ["sqlite> -- Row counts across all tables"]},
        {"type": "table", "lines": format_table(h1, r1)},
        {"type": "cmd", "lines": ["sqlite> PRAGMA table_info(orders);"]},
        {"type": "table", "lines": format_table(h2, r2)},
    ],
)

# 02_select_where_order.png
h, r = q("""
SELECT order_id, customer_id, product_id, order_date, quantity,
       ROUND(unit_price, 2) AS unit_price,
       ROUND(quantity * unit_price, 2) AS line_total
FROM orders
WHERE status = 'completed' AND unit_price IS NOT NULL
ORDER BY line_total DESC
LIMIT 10;
""")
render_terminal_png(
    "02_select_where_order.png",
    "02 — SELECT, WHERE, ORDER BY (Top 10 Completed Orders)",
    "Q02 | Filters completed orders with non-null unit_price, sorted by line_total DESC",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT order_id, customer_id, product_id, order_date, quantity,",
            "   ...>        ROUND(unit_price, 2) AS unit_price, ROUND(quantity * unit_price, 2) AS line_total",
            "   ...> FROM orders WHERE status = 'completed' AND unit_price IS NOT NULL",
            "   ...> ORDER BY line_total DESC LIMIT 10;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 03_group_by.png
h1, r1 = q("""
SELECT p.category,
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
""")
h2, r2 = q("""
SELECT strftime('%Y-%m', o.order_date) AS order_month,
       COUNT(o.order_id) AS orders_count,
       ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS monthly_revenue,
       ROUND(AVG(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS avg_order_value
FROM orders o
INNER JOIN products p ON o.product_id = p.product_id
WHERE o.status = 'completed'
GROUP BY order_month
ORDER BY order_month ASC;
""")
render_terminal_png(
    "03_group_by.png",
    "03 — GROUP BY, HAVING, SUM & AVG (Category & Monthly Revenue)",
    "Q03 & Q04 | Completed orders aggregated by product category and month",
    [
        {"type": "cmd", "lines": ["sqlite> -- Q03: Revenue by category (HAVING COUNT >= 10)"]},
        {"type": "table", "lines": format_table(h1, r1)},
        {"type": "cmd", "lines": ["sqlite> -- Q04: Monthly completed revenue trend (2025)"]},
        {"type": "table", "lines": format_table(h2, r2)},
    ],
)

# 04_inner_join.png
h, r = q("""
SELECT c.customer_id, c.name AS customer_name,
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
""")
render_terminal_png(
    "04_inner_join.png",
    "04 — INNER JOIN (Top 10 Customers by Completed Spend)",
    "Q05 | Joins customers, orders, and products for completed orders only",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT c.customer_id, c.name, COALESCE(c.region,'Unknown') AS region,",
            "   ...>        COUNT(o.order_id) AS completed_orders, ROUND(SUM(...), 2) AS total_spend",
            "   ...> FROM customers c INNER JOIN orders o ON ... INNER JOIN products p ON ...",
            "   ...> WHERE o.status = 'completed' GROUP BY ... ORDER BY total_spend DESC LIMIT 10;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 05_left_join.png
h, r = q("""
SELECT c.customer_id, c.name AS customer_name,
       COALESCE(c.region, 'Unknown') AS region,
       c.signup_date,
       COUNT(o.order_id) AS order_count
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name, c.region, c.signup_date
HAVING COUNT(o.order_id) = 0
ORDER BY c.signup_date ASC;
""")
render_terminal_png(
    "05_left_join.png",
    "05 — LEFT JOIN (Customers With Zero Orders)",
    "Q06 | Retains all customers and filters those with no matching orders",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT c.customer_id, c.name, COALESCE(c.region,'Unknown') AS region,",
            "   ...>        c.signup_date, COUNT(o.order_id) AS order_count",
            "   ...> FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id",
            "   ...> GROUP BY ... HAVING COUNT(o.order_id) = 0 ORDER BY c.signup_date;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 06_right_join.png
h, r = q("""
SELECT p.product_id, p.name AS product_name, p.category,
       ROUND(p.price, 2) AS list_price,
       COUNT(o.order_id) AS times_ordered
FROM orders o
RIGHT JOIN products p ON o.product_id = p.product_id
GROUP BY p.product_id, p.name, p.category, p.price
HAVING COUNT(o.order_id) = 0
ORDER BY p.product_id ASC;
""")
render_terminal_png(
    "06_right_join.png",
    "06 — RIGHT JOIN (Unsold Products in Catalog)",
    "Q07 | Native SQLite RIGHT JOIN retains every product, flagging unsold items",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT p.product_id, p.name, p.category, ROUND(p.price, 2) AS list_price,",
            "   ...>        COUNT(o.order_id) AS times_ordered",
            "   ...> FROM orders o RIGHT JOIN products p ON o.product_id = p.product_id",
            "   ...> GROUP BY ... HAVING COUNT(o.order_id) = 0 ORDER BY p.product_id;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 07_subqueries_arpu.png
h1, r1 = q("""
SELECT product_id, name AS product_name, category,
       ROUND(price, 2) AS price,
       ROUND((SELECT AVG(price) FROM products), 2) AS avg_catalog_price
FROM products
WHERE price > (SELECT AVG(price) FROM products)
ORDER BY price DESC;
""")
h2, r2 = q("""
SELECT ROUND(SUM(user_rev.total_spend), 2) AS total_completed_revenue,
       COUNT(user_rev.customer_id) AS paying_customers,
       (SELECT COUNT(*) FROM customers) AS total_customers,
       ROUND(AVG(user_rev.total_spend), 2) AS arpu_paying_users,
       ROUND(SUM(user_rev.total_spend) / (SELECT COUNT(*) FROM customers), 2) AS arpu_all_customers
FROM (
    SELECT o.customer_id,
           SUM(o.quantity * COALESCE(o.unit_price, p.price)) AS total_spend
    FROM orders o INNER JOIN products p ON o.product_id = p.product_id
    WHERE o.status = 'completed'
    GROUP BY o.customer_id
) AS user_rev;
""")
render_terminal_png(
    "07_subqueries_arpu.png",
    "07 — Subqueries & Average Revenue Per User (ARPU)",
    "Q08a (Scalar Subquery) & Q08b (Derived Table Subquery)",
    [
        {"type": "cmd", "lines": ["sqlite> -- Q08a: Products priced above overall average"]},
        {"type": "table", "lines": format_table(h1, r1)},
        {"type": "cmd", "lines": ["sqlite> -- Q08b: ARPU across paying customers and all customers"]},
        {"type": "table", "lines": format_table(h2, r2)},
    ],
)

# 08_null_handling.png
h, r = q("""
SELECT COALESCE(c.region, 'Unknown') AS region,
       COUNT(DISTINCT c.customer_id) AS customers_with_orders,
       COUNT(o.order_id) AS total_orders,
       SUM(CASE WHEN o.unit_price IS NULL THEN 1 ELSE 0 END) AS null_price_orders,
       ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS total_revenue
FROM customers c
LEFT JOIN orders o   ON c.customer_id = o.customer_id AND o.status = 'completed'
LEFT JOIN products p ON o.product_id  = p.product_id
GROUP BY COALESCE(c.region, 'Unknown')
ORDER BY total_revenue DESC;
""")
render_terminal_png(
    "08_null_handling.png",
    "08 — NULL Handling (COALESCE & IS NULL)",
    "Q09 | Buckets missing regions as 'Unknown' and substitutes catalog price for NULL unit_price",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT COALESCE(c.region, 'Unknown') AS region, COUNT(DISTINCT c.customer_id),",
            "   ...>        COUNT(o.order_id) AS total_orders,",
            "   ...>        SUM(CASE WHEN o.unit_price IS NULL THEN 1 ELSE 0 END) AS null_price_orders,",
            "   ...>        ROUND(SUM(o.quantity * COALESCE(o.unit_price, p.price)), 2) AS total_revenue",
            "   ...> FROM customers c LEFT JOIN orders o ... LEFT JOIN products p ... GROUP BY 1;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 09_view.png
h, r = q("""
SELECT status, COUNT(*) AS order_count,
       ROUND(SUM(line_total), 2) AS total_amount,
       ROUND(AVG(line_total), 2) AS avg_amount
FROM v_order_summary
GROUP BY status
ORDER BY total_amount DESC;
""")
render_terminal_png(
    "09_view.png",
    "09 — Analysis View Query (v_order_summary)",
    "Q10 | Aggregates reusable joined view grouped by order status",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT status, COUNT(*) AS order_count,",
            "   ...>        ROUND(SUM(line_total), 2) AS total_amount,",
            "   ...>        ROUND(AVG(line_total), 2) AS avg_amount",
            "   ...> FROM v_order_summary GROUP BY status ORDER BY total_amount DESC;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 10_explain_before_after_index.png
# Temporarily drop index to capture BEFORE plan cleanly, then recreate indexes!
plan_sql = """
EXPLAIN QUERY PLAN
SELECT order_id, customer_id, order_date, quantity, unit_price
FROM orders
WHERE status = 'completed'
  AND order_date BETWEEN '2025-07-01' AND '2025-12-31'
ORDER BY order_date;
"""
cur.execute("DROP INDEX IF EXISTS idx_orders_date_status;")
h_bef, r_bef = q(plan_sql)
cur.execute("CREATE INDEX idx_orders_date_status ON orders(status, order_date);")
conn.commit()
h_aft, r_aft = q(plan_sql)

render_terminal_png(
    "10_explain_before_after_index.png",
    "10 — Query Optimization: EXPLAIN QUERY PLAN (Before vs After Index)",
    "Q11 | Composite index idx_orders_date_status(status, order_date) eliminates full table scan & temp sort",
    [
        {"type": "cmd", "lines": ["sqlite> -- BEFORE creating idx_orders_date_status"]},
        {"type": "warn", "lines": format_table(h_bef, r_bef)},
        {"type": "cmd", "lines": ["sqlite> CREATE INDEX idx_orders_date_status ON orders(status, order_date);"]},
        {"type": "cmd", "lines": ["sqlite> -- AFTER creating idx_orders_date_status"]},
        {"type": "good", "lines": format_table(h_aft, r_aft)},
        {"type": "note", "lines": [
            "Result: Replaced full table scan + USE TEMP B-TREE FOR ORDER BY",
            "with a direct index range SEARCH on idx_orders_date_status.",
        ]},
    ],
)

conn.close()
print("All 10 screenshots generated successfully.")
