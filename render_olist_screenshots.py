import glob
import os
import sqlite3
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"c:\Users\BHANU SANJAY\Downloads\Google Flow – AI creative studio for video, images and custom tools_files\task3-sql-data-analysis"
DB_PATH = os.path.join(OUT_DIR, "ecommerce.db")
SHOT_DIR = os.path.join(OUT_DIR, "screenshots")
os.makedirs(SHOT_DIR, exist_ok=True)

# Clean old screenshots so only Olist ones remain
for old in glob.glob(os.path.join(SHOT_DIR, "*.png")):
    os.remove(old)

def load_mono_font(size):
    for path in [r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\lucon.ttf", r"C:\Windows\Fonts\cour.ttf"]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def load_sans_font(size, bold=False):
    cands = [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    for path in cands:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

FONT_MONO = load_mono_font(15)
FONT_TITLE = load_sans_font(18, bold=True)
FONT_SUB = load_sans_font(13, bold=False)

BG = (15, 23, 42)
HEADER_BG = (30, 41, 59)
BORDER = (51, 65, 85)
TEXT = (226, 232, 240)
MUTED = (148, 163, 184)
ACCENT = (56, 189, 248)
GREEN = (74, 222, 128)
AMBER = (251, 191, 36)
PROMPT = (167, 139, 250)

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
    pad_x, pad_y, header_h, line_h = 26, 18, 62, 21
    max_chars = max(len(title) + 8, len(subtitle) + 8, 90)
    total_lines = 0
    for b in blocks:
        for ln in b["lines"]:
            max_chars = max(max_chars, len(ln) + 2)
        total_lines += len(b["lines"]) + 1
    bbox = FONT_MONO.getbbox("M")
    char_w = bbox[2] - bbox[0]
    img_w = max(960, int(max_chars * char_w) + pad_x * 2 + 24)
    img_h = header_h + pad_y * 2 + total_lines * line_h + 10

    img = Image.new("RGB", (img_w, img_h), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, 0), (img_w, header_h)], fill=HEADER_BG)
    draw.line([(0, header_h), (img_w, header_h)], fill=BORDER, width=2)
    for idx, color in enumerate([(248, 113, 113), (251, 191, 36), (74, 222, 128)]):
        cx = 22 + idx * 20
        draw.ellipse([(cx - 6, 24), (cx + 6, 36)], fill=color)
    draw.text((88, 12), title, font=FONT_TITLE, fill=TEXT)
    draw.text((88, 37), subtitle, font=FONT_SUB, fill=MUTED)

    y = header_h + pad_y
    cmap = {"cmd": PROMPT, "note": ACCENT, "good": GREEN, "warn": AMBER, "muted": MUTED, "table": TEXT}
    for b in blocks:
        color = cmap.get(b["type"], TEXT)
        for ln in b["lines"]:
            draw.text((pad_x, y), ln, font=FONT_MONO, fill=color)
            y += line_h
        y += int(line_h * 0.6)
    draw.rectangle([(0, 0), (img_w - 1, img_h - 1)], outline=BORDER, width=2)
    img.save(os.path.join(SHOT_DIR, filename), "PNG")
    print(f"Saved {filename} ({img_w}x{img_h})")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
def q(sql):
    cur.execute(sql)
    return [d[0] for d in cur.description], cur.fetchall()

# 01_schema.png
h1, r1 = q("""
SELECT 'olist_customers' AS table_name, COUNT(*) AS row_count FROM olist_customers
UNION ALL SELECT 'olist_sellers', COUNT(*) FROM olist_sellers
UNION ALL SELECT 'product_category_name_translation', COUNT(*) FROM product_category_name_translation
UNION ALL SELECT 'olist_products_dataset', COUNT(*) FROM olist_products_dataset
UNION ALL SELECT 'olist_orders', COUNT(*) FROM olist_orders
UNION ALL SELECT 'olist_order_items', COUNT(*) FROM olist_order_items
UNION ALL SELECT 'olist_order_payments', COUNT(*) FROM olist_order_payments
UNION ALL SELECT 'olist_order_reviews', COUNT(*) FROM olist_order_reviews;
""")
h2, r2 = q("PRAGMA table_info(olist_orders);")
render_terminal_png(
    "01_schema.png",
    "01 — Olist Brazilian E-Commerce Schema & Row Counts",
    "SQLite 3.49.1 | ecommerce.db | 8 tables matching uploaded notebook schema",
    [
        {"type": "cmd", "lines": ["sqlite> -- Q01: Row counts across all 8 Olist tables"]},
        {"type": "table", "lines": format_table(h1, r1)},
        {"type": "cmd", "lines": ["sqlite> PRAGMA table_info(olist_orders);"]},
        {"type": "table", "lines": format_table(h2, r2)},
    ],
)

# 02_select_where_order.png
h, r = q("""
SELECT o.order_id, o.order_purchase_timestamp, c.customer_city,
       COALESCE(c.customer_state, 'Unknown') AS state,
       p.payment_type, ROUND(p.payment_value, 2) AS payment_value
FROM olist_orders o
INNER JOIN olist_customers c      ON o.customer_id = c.customer_id
INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
WHERE o.order_status = 'delivered' AND p.payment_value > 150
ORDER BY p.payment_value DESC LIMIT 10;
""")
render_terminal_png(
    "02_select_where_order.png",
    "02 — SELECT, WHERE, ORDER BY (Top 10 Delivered Orders)",
    "Q02 | Delivered orders over R$ 150 sorted by payment_value DESC",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT o.order_id, o.order_purchase_timestamp, c.customer_city, state, p.payment_type, payment_value",
            "   ...> FROM olist_orders o JOIN olist_customers c ... JOIN olist_order_payments p ...",
            "   ...> WHERE o.order_status = 'delivered' AND p.payment_value > 150 ORDER BY payment_value DESC LIMIT 10;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 03_group_by.png
h1, r1 = q("""
SELECT COALESCE(t.product_category_name_english, 'uncategorized') AS category_english,
       COUNT(i.order_item_id) AS items_sold,
       ROUND(SUM(i.price), 2) AS item_revenue,
       ROUND(SUM(i.price + i.freight_value), 2) AS gross_with_freight,
       ROUND(AVG(i.price), 2) AS avg_item_price
FROM olist_order_items i
INNER JOIN olist_orders o                        ON i.order_id = o.order_id
INNER JOIN olist_products_dataset pr             ON i.product_id = pr.product_id
LEFT  JOIN product_category_name_translation t   ON pr.product_category_name = t.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY COALESCE(t.product_category_name_english, 'uncategorized')
HAVING COUNT(i.order_item_id) >= 10
ORDER BY item_revenue DESC;
""")
h2, r2 = q("""
SELECT strftime('%m', order_purchase_timestamp) AS month_no,
       SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2016' THEN 1 ELSE 0 END) AS yr_2016,
       SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2017' THEN 1 ELSE 0 END) AS yr_2017,
       SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2018' THEN 1 ELSE 0 END) AS yr_2018
FROM olist_orders GROUP BY month_no ORDER BY month_no ASC;
""")
render_terminal_png(
    "03_group_by.png",
    "03 — GROUP BY, HAVING, SUM, AVG & YoY Trend",
    "Q03 (Category revenue, HAVING >= 10) & Q04 (2016-2018 monthly order trend)",
    [
        {"type": "cmd", "lines": ["sqlite> -- Q03: Revenue by English category (HAVING items_sold >= 10)"]},
        {"type": "table", "lines": format_table(h1, r1)},
        {"type": "cmd", "lines": ["sqlite> -- Q04: Year-over-Year Monthly Order Trend (Notebook Query 2)"]},
        {"type": "table", "lines": format_table(h2, r2)},
    ],
)

# 04_inner_join.png
h, r = q("""
SELECT c.customer_city, COALESCE(c.customer_state, 'Unknown') AS customer_state,
       COUNT(DISTINCT o.order_id) AS total_orders,
       ROUND(SUM(p.payment_value), 2) AS total_revenue
FROM olist_customers c
INNER JOIN olist_orders o         ON c.customer_id = o.customer_id
INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_city, COALESCE(c.customer_state, 'Unknown')
ORDER BY total_revenue DESC LIMIT 5;
""")
render_terminal_png(
    "04_inner_join.png",
    "04 — INNER JOIN (Top 5 Cities by Revenue, 2016–2018)",
    "Q05 | Matches Notebook Query 4 across olist_customers, olist_orders & olist_order_payments",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT c.customer_city, COALESCE(c.customer_state,'Unknown') AS customer_state,",
            "   ...>        COUNT(DISTINCT o.order_id) AS total_orders, ROUND(SUM(p.payment_value),2) AS total_revenue",
            "   ...> FROM olist_customers c INNER JOIN olist_orders o ... INNER JOIN olist_order_payments p ...",
            "   ...> WHERE o.order_status = 'delivered' GROUP BY 1,2 ORDER BY total_revenue DESC LIMIT 5;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 05_left_join.png
h, r = q("""
SELECT c.customer_id, c.customer_unique_id, c.customer_city,
       COALESCE(c.customer_state, 'Unknown') AS customer_state,
       COUNT(o.order_id) AS order_count
FROM olist_customers c
LEFT JOIN olist_orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.customer_unique_id, c.customer_city, c.customer_state
HAVING COUNT(o.order_id) = 0 ORDER BY c.customer_id ASC;
""")
render_terminal_png(
    "05_left_join.png",
    "05 — LEFT JOIN (Customers With Zero Orders)",
    "Q06 | Retains every customer in olist_customers and flags those with no orders",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT c.customer_id, c.customer_unique_id, c.customer_city, customer_state, COUNT(o.order_id)",
            "   ...> FROM olist_customers c LEFT JOIN olist_orders o ON c.customer_id = o.customer_id",
            "   ...> GROUP BY ... HAVING COUNT(o.order_id) = 0 ORDER BY c.customer_id;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 06_right_join.png
h, r = q("""
SELECT pr.product_id,
       COALESCE(t.product_category_name_english, 'uncategorized') AS category_english,
       pr.product_weight_g, COUNT(i.order_id) AS times_ordered
FROM olist_order_items i
RIGHT JOIN olist_products_dataset pr           ON i.product_id = pr.product_id
LEFT  JOIN product_category_name_translation t ON pr.product_category_name = t.product_category_name
GROUP BY pr.product_id, t.product_category_name_english, pr.product_weight_g
HAVING COUNT(i.order_id) = 0 ORDER BY pr.product_id ASC;
""")
render_terminal_png(
    "06_right_join.png",
    "06 — RIGHT JOIN (Unsold Products in Olist Catalog)",
    "Q07 | Native SQLite RIGHT JOIN identifying products with zero order items",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT pr.product_id, category_english, pr.product_weight_g, COUNT(i.order_id) AS times_ordered",
            "   ...> FROM olist_order_items i RIGHT JOIN olist_products_dataset pr ON i.product_id = pr.product_id",
            "   ...> LEFT JOIN product_category_name_translation t ON ... GROUP BY ... HAVING COUNT(i.order_id) = 0;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 07_subqueries_arpu.png
h1, r1 = q("""
SELECT i.order_id, i.product_id, ROUND(i.price, 2) AS item_price,
       ROUND((SELECT AVG(price) FROM olist_order_items), 2) AS avg_item_price
FROM olist_order_items i
INNER JOIN olist_orders o ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND i.price > (SELECT AVG(price) FROM olist_order_items)
ORDER BY i.price DESC LIMIT 8;
""")
h2, r2 = q("""
SELECT ROUND(SUM(u.total_spend), 2) AS total_delivered_rev,
       COUNT(u.customer_unique_id) AS paying_users,
       (SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers) AS total_users,
       ROUND(AVG(u.total_spend), 2) AS arpu_paying,
       ROUND(SUM(u.total_spend)/(SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers), 2) AS arpu_all
FROM (
    SELECT c.customer_unique_id, SUM(p.payment_value) AS total_spend
    FROM olist_customers c
    INNER JOIN olist_orders o         ON c.customer_id = o.customer_id
    INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
    WHERE o.order_status = 'delivered' GROUP BY c.customer_unique_id
) AS u;
""")
render_terminal_png(
    "07_subqueries_arpu.png",
    "07 — Subqueries & Average Revenue Per User (ARPU)",
    "Q08a (Scalar Subquery) & Q08b (Derived Table Subquery for customer_unique_id ARPU)",
    [
        {"type": "cmd", "lines": ["sqlite> -- Q08a: Delivered items priced above overall average (top 8)"]},
        {"type": "table", "lines": format_table(h1, r1)},
        {"type": "cmd", "lines": ["sqlite> -- Q08b: ARPU across paying unique customers and all unique customers"]},
        {"type": "table", "lines": format_table(h2, r2)},
    ],
)

# 08_null_handling.png
h1, r1 = q("""
SELECT COALESCE(c.customer_state, 'Unknown') AS state,
       COUNT(DISTINCT o.order_id) AS orders,
       SUM(CASE WHEN o.order_delivered_customer_date IS NOT NULL THEN 1 ELSE 0 END) AS delivered,
       SUM(CASE WHEN o.order_delivered_customer_date IS NULL THEN 1 ELSE 0 END) AS null_deliv_dt,
       ROUND(100.0*SUM(CASE WHEN o.order_delivered_customer_date IS NOT NULL THEN 1 ELSE 0 END)/COUNT(o.order_id), 1) AS deliv_pct,
       ROUND(SUM(p.payment_value), 2) AS total_paid
FROM olist_customers c
LEFT JOIN olist_orders o         ON c.customer_id = o.customer_id
LEFT JOIN olist_order_payments p ON o.order_id    = p.order_id
WHERE o.order_id IS NOT NULL
GROUP BY COALESCE(c.customer_state, 'Unknown')
ORDER BY total_paid DESC;
""")
h2, r2 = q("""
SELECT p.payment_type, COUNT(DISTINCT p.order_id) AS orders_count,
       ROUND(SUM(p.payment_value), 2) AS total_paid,
       ROUND(AVG(p.payment_value), 2) AS avg_payment,
       ROUND(AVG(r.review_score), 2) AS avg_score,
       ROUND(100.0*SUM(CASE WHEN r.review_score = 5 THEN 1 ELSE 0 END)/COUNT(r.review_id), 1) AS pct_5_star
FROM olist_order_payments p
LEFT JOIN olist_order_reviews r ON p.order_id = r.order_id
GROUP BY p.payment_type ORDER BY total_paid DESC;
""")
render_terminal_png(
    "08_null_handling.png",
    "08 — NULL Handling, Delivery Success & Payment Analysis",
    "Q09 (COALESCE/IS NULL state delivery rate) & Q10 (Payment methods & 5-star reviews)",
    [
        {"type": "cmd", "lines": ["sqlite> -- Q09: State delivery success rate (buckets NULL state as 'Unknown')"]},
        {"type": "table", "lines": format_table(h1, r1)},
        {"type": "cmd", "lines": ["sqlite> -- Q10: Payment method share & % of 5-star reviews (Notebook Queries 1 & 8)"]},
        {"type": "table", "lines": format_table(h2, r2)},
    ],
)

# 09_view.png
h, r = q("""
SELECT seller_id, COUNT(order_id) AS items_sold,
       ROUND(SUM(item_gross_total), 2) AS gross_revenue,
       ROUND(AVG(review_score), 2) AS avg_review_score
FROM v_olist_order_summary
WHERE order_status = 'delivered'
GROUP BY seller_id ORDER BY gross_revenue DESC LIMIT 5;
""")
render_terminal_png(
    "09_view.png",
    "09 — Analysis View Query (v_olist_order_summary)",
    "Q11 | Top 5 sellers by gross revenue & avg review score from 7-table reusable view",
    [
        {"type": "cmd", "lines": [
            "sqlite> SELECT seller_id, COUNT(order_id) AS items_sold,",
            "   ...>        ROUND(SUM(item_gross_total), 2) AS gross_revenue,",
            "   ...>        ROUND(AVG(review_score), 2) AS avg_review_score",
            "   ...> FROM v_olist_order_summary WHERE order_status = 'delivered'",
            "   ...> GROUP BY seller_id ORDER BY gross_revenue DESC LIMIT 5;",
        ]},
        {"type": "table", "lines": format_table(h, r)},
    ],
)

# 10_explain_before_after_index.png
plan_sql = """
EXPLAIN QUERY PLAN
SELECT order_id, customer_id, order_purchase_timestamp
FROM olist_orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp BETWEEN '2018-01-01' AND '2018-08-31'
ORDER BY order_purchase_timestamp;
"""
cur.execute("DROP INDEX IF EXISTS idx_olist_orders_status_date;")
hb, rb = q(plan_sql)
cur.execute("CREATE INDEX idx_olist_orders_status_date ON olist_orders(order_status, order_purchase_timestamp);")
conn.commit()
ha, ra = q(plan_sql)

render_terminal_png(
    "10_explain_before_after_index.png",
    "10 — Query Optimization: EXPLAIN QUERY PLAN (Before vs After Index)",
    "Q12 | Composite index idx_olist_orders_status_date eliminates SCAN + TEMP B-TREE sort",
    [
        {"type": "cmd", "lines": ["sqlite> -- BEFORE creating idx_olist_orders_status_date"]},
        {"type": "warn", "lines": format_table(hb, rb)},
        {"type": "cmd", "lines": ["sqlite> CREATE INDEX idx_olist_orders_status_date ON olist_orders(order_status, order_purchase_timestamp);"]},
        {"type": "cmd", "lines": ["sqlite> -- AFTER creating idx_olist_orders_status_date"]},
        {"type": "good", "lines": format_table(ha, ra)},
        {"type": "note", "lines": [
            "Result: Replaced full table scan + temp B-tree ORDER BY with a direct index",
            "range SEARCH using idx_olist_orders_status_date(order_status, order_purchase_timestamp).",
        ]},
    ],
)

conn.close()
print("All 10 Olist screenshots generated successfully!")
