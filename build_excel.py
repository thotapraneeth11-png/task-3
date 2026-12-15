import os
import re
import sqlite3
import zipfile
from xml.sax.saxutils import escape

OUT_DIR = r"c:\Users\BHANU SANJAY\Downloads\Google Flow – AI creative studio for video, images and custom tools_files\task3-sql-data-analysis"
DB_PATH = os.path.join(OUT_DIR, "ecommerce.db")
XLSX_PATH = os.path.join(OUT_DIR, "task3_olist_analysis.xlsx")

def col_letter(idx):
    """1-based column index -> Excel column letter (A, B, ..., AA...)."""
    res = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        res = chr(65 + rem) + res
    return res

def xml_text(val):
    if val is None:
        return ""
    s = str(val)
    # Strip illegal XML 1.0 control chars
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", s)
    return escape(s)

# Style indices in styles.xml:
# 0 = default body
# 1 = title banner (dark navy #0F172A, bold white 14pt)
# 2 = section banner (blue #0284C7, bold white 11pt)
# 3 = table header (slate #1E293B, bold white 10pt, border)
# 4 = data text (border)
# 5 = data text zebra (light gray #F8FAFC, border)
# 6 = data number (0.00, border)
# 7 = data number zebra (0.00, #F8FAFC, border)
# 8 = data int (#,##0, border)
# 9 = data int zebra (#,##0, #F8FAFC, border)
# 10 = KPI label (bold slate #334155, #E2E8F0 bg, border)
# 11 = KPI value (bold #0284C7 13pt, #F0F9FF bg, border)
# 12 = wrapped text (wrapText, top align, border)

STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="2">
    <numFmt numFmtId="164" formatCode="#,##0.00"/>
    <numFmt numFmtId="165" formatCode="#,##0"/>
  </numFmts>
  <fonts count="6">
    <font><sz val="10"/><name val="Calibri"/><color rgb="FF1E293B"/></font>
    <font><b/><sz val="14"/><name val="Calibri"/><color rgb="FFFFFFFF"/></font>
    <font><b/><sz val="11"/><name val="Calibri"/><color rgb="FFFFFFFF"/></font>
    <font><b/><sz val="10"/><name val="Calibri"/><color rgb="FFFFFFFF"/></font>
    <font><b/><sz val="10"/><name val="Calibri"/><color rgb="FF334155"/></font>
    <font><b/><sz val="13"/><name val="Calibri"/><color rgb="FF0284C7"/></font>
  </fonts>
  <fills count="7">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF0F172A"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF0284C7"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1E293B"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF8FAFC"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFE2E8F0"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="13">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" indent="1"/></xf>
    <xf numFmtId="0" fontId="2" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" indent="1"/></xf>
    <xf numFmtId="0" fontId="3" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="center"/></xf>
    <xf numFmtId="0" fontId="0" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center"/></xf>
    <xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="164" fontId="0" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="165" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="165" fontId="0" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="0" fontId="4" fillId="6" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" indent="1"/></xf>
    <xf numFmtId="0" fontId="5" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" indent="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
  </cellXfs>
</styleSheet>
"""

def build_sheet_xml(rows, col_widths=None, merges=None, freeze_row=0, row_heights=None):
    """
    rows: list of (row_idx_1based, list of (col_idx_1based, value, style_idx))
    """
    cols_xml = ""
    if col_widths:
        parts = []
        for ci, w in enumerate(col_widths, start=1):
            parts.append(f'<col min="{ci}" max="{ci}" width="{w:.1f}" customWidth="1"/>')
        cols_xml = "<cols>" + "".join(parts) + "</cols>"

    pane_xml = ""
    if freeze_row > 0:
        pane_xml = f'<sheetViews><sheetView workbookViewId="0"><pane ySplit="{freeze_row}" topLeftCell="A{freeze_row+1}" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
    else:
        pane_xml = '<sheetViews><sheetView workbookViewId="0"/></sheetViews>'

    row_xml_parts = []
    row_heights = row_heights or {}
    for rnum, cells in rows:
        ht = row_heights.get(rnum)
        ht_attr = f' ht="{ht}" customHeight="1"' if ht else ""
        c_parts = []
        for cnum, val, style in cells:
            ref = f"{col_letter(cnum)}{rnum}"
            if val is None:
                c_parts.append(f'<c r="{ref}" s="{style}"/>')
            elif isinstance(val, bool):
                c_parts.append(f'<c r="{ref}" s="{style}" t="b"><v>{1 if val else 0}</v></c>')
            elif isinstance(val, (int, float)):
                c_parts.append(f'<c r="{ref}" s="{style}"><v>{val}</v></c>')
            else:
                c_parts.append(f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{xml_text(val)}</t></is></c>')
        row_xml_parts.append(f'<row r="{rnum}"{ht_attr}>{"".join(c_parts)}</row>')

    merges_xml = ""
    if merges:
        merges_xml = f'<mergeCells count="{len(merges)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in merges) + "</mergeCells>"

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"{pane_xml}{cols_xml}"
        f'<sheetData>{"".join(row_xml_parts)}</sheetData>'
        f"{merges_xml}"
        "</worksheet>"
    )

def auto_widths(headers, data_rows, min_w=12, max_w=42):
    widths = [len(str(h)) + 3 for h in headers]
    for r in data_rows[:200]:
        for i, v in enumerate(r):
            l = len("" if v is None else str(v)) + 2
            if l > widths[i]:
                widths[i] = l
    return [min(max(w, min_w), max_w) for w in widths]

def table_sheet(headers, data_rows):
    rows = [(1, [(ci, h, 3) for ci, h in enumerate(headers, start=1)])]
    for ri, r in enumerate(data_rows, start=2):
        zebra = (ri % 2 == 1)
        cells = []
        for ci, v in enumerate(r, start=1):
            if isinstance(v, float):
                st = 7 if zebra else 6
            elif isinstance(v, int):
                st = 9 if zebra else 8
            else:
                st = 5 if zebra else 4
            cells.append((ci, "NULL" if v is None else v, st))
        rows.append((ri, cells))
    widths = auto_widths(headers, data_rows)
    return build_sheet_xml(rows, col_widths=widths, freeze_row=1, row_heights={1: 24})

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

def q(sql):
    cur.execute(sql)
    return [d[0] for d in cur.description], cur.fetchall()

sheets = []  # list of (name, xml_string)

# 1. Summary Dashboard Sheet
sum_rows = []
sum_merges = []
sum_heights = {1: 30, 2: 20, 4: 22, 6: 22, 7: 26, 8: 22, 9: 26, 11: 22}
sum_rows.append((1, [(1, "Task 3: SQL for Data Analysis — Olist Brazilian E-Commerce", 1), (2, "", 1), (3, "", 1), (4, "", 1), (5, "", 1)]))
sum_merges.append("A1:E1")
sum_rows.append((2, [(1, "SQLite 3.49.1 | Exact 8-Table Schema from Uploaded Notebook | Self-Contained Realistic Sample Dataset", 10), (2, "", 10), (3, "", 10), (4, "", 10), (5, "", 10)]))
sum_merges.append("A2:E2")
sum_rows.append((4, [(1, "KEY METRICS (KPIs)", 2), (2, "", 2), (3, "", 2), (4, "", 2), (5, "", 2)]))
sum_merges.append("A4:E4")
sum_rows.append((6, [(1, "Delivered Revenue (BRL)", 10), (2, "Paying Unique Customers", 10), (3, "Paying-User ARPU (BRL)", 10), (4, "All-User ARPU (BRL)", 10), (5, "Total Orders Analyzed", 10)]))
sum_rows.append((7, [(1, "R$ 29,336.15", 11), (2, "45 / 54 unique", 11), (3, "R$ 651.91", 11), (4, "R$ 543.26", 11), (5, "150 orders", 11)]))
sum_rows.append((8, [(1, "Top City (Revenue)", 10), (2, "Top Category", 10), (3, "Top Payment Method", 10), (4, "NULL States Handled", 10), (5, "Index Optimization", 10)]))
sum_rows.append((9, [(1, "Sao Paulo (R$ 5,638.67)", 11), (2, "computers_accessories", 11), (3, "credit_card (73.3%)", 11), (4, "5 customers", 11), (5, "SCAN -> INDEX SEARCH", 11)]))

sum_rows.append((11, [(1, "DATABASE TABLE ROW COUNTS", 2), (2, "", 2), (3, "", 2), (4, "", 2), (5, "", 2)]))
sum_merges.append("A11:E11")
sum_rows.append((12, [(1, "Table Name", 3), (2, "Sheet Name", 3), (3, "Row Count", 3), (4, "Purpose / Notes", 3), (5, "", 3)]))
sum_merges.append("D12:E12")

table_meta = [
    ("olist_customers", "olist_customers", "60", "5 NULL customer_state; 4 customers with 0 orders"),
    ("olist_sellers", "olist_sellers", "12", "Sellers across SP, RJ, MG, PR, SC, RS, DF, BA, PE, GO"),
    ("product_category_name_translation", "category_translation", "10", "Portuguese to English category lookup"),
    ("olist_products_dataset", "olist_products", "20", "2 NULL categories; 2 unsold products (RIGHT JOIN)"),
    ("olist_orders", "olist_orders", "150", "Orders Oct 2016 – Aug 2018; NULL delivery dates on undelivered"),
    ("olist_order_items", "olist_order_items", "174", "Line-level price and freight_value"),
    ("olist_order_payments", "olist_order_payments", "150", "credit_card, boleto, debit_card, voucher"),
    ("olist_order_reviews", "olist_order_reviews", "140", "1–5 review scores; realistic NULL comment fields"),
]
for i, (tname, sname, rcnt, note) in enumerate(table_meta, start=13):
    z = (i % 2 == 0)
    st_t = 5 if z else 4
    st_n = 9 if z else 8
    sum_rows.append((i, [(1, tname, st_t), (2, sname, st_t), (3, int(rcnt), st_n), (4, note, st_t), (5, "", st_t)]))
    sum_merges.append(f"D{i}:E{i}")

# Top 5 cities quick view on Summary
r_idx = 22
sum_heights[r_idx] = 22
sum_rows.append((r_idx, [(1, "TOP 5 CITIES BY DELIVERED REVENUE (BRL)", 2), (2, "", 2), (3, "", 2), (4, "", 2), (5, "", 2)]))
sum_merges.append(f"A{r_idx}:E{r_idx}")
r_idx += 1
h_c, rows_c = q("""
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
sum_rows.append((r_idx, [(1, "City", 3), (2, "State", 3), (3, "Delivered Orders", 3), (4, "Total Revenue (BRL)", 3), (5, "Avg Order Value (BRL)", 3)]))
for j, rc in enumerate(rows_c, start=1):
    rr = r_idx + j
    z = (j % 2 == 0)
    aov = round(rc[3] / rc[2], 2)
    sum_rows.append((rr, [
        (1, rc[0], 5 if z else 4),
        (2, rc[1], 5 if z else 4),
        (3, rc[2], 9 if z else 8),
        (4, rc[3], 7 if z else 6),
        (5, aov, 7 if z else 6),
    ]))

sheets.append(("Summary", build_sheet_xml(sum_rows, col_widths=[34, 24, 22, 24, 24], merges=sum_merges, row_heights=sum_heights)))

# 2. Query_Results Sheet (all Q01–Q12 stacked cleanly)
queries = [
    ("Q01 — Row Counts Across All 8 Olist Tables", """
        SELECT 'olist_customers' AS table_name, COUNT(*) AS row_count FROM olist_customers
        UNION ALL SELECT 'olist_sellers', COUNT(*) FROM olist_sellers
        UNION ALL SELECT 'product_category_name_translation', COUNT(*) FROM product_category_name_translation
        UNION ALL SELECT 'olist_products_dataset', COUNT(*) FROM olist_products_dataset
        UNION ALL SELECT 'olist_orders', COUNT(*) FROM olist_orders
        UNION ALL SELECT 'olist_order_items', COUNT(*) FROM olist_order_items
        UNION ALL SELECT 'olist_order_payments', COUNT(*) FROM olist_order_payments
        UNION ALL SELECT 'olist_order_reviews', COUNT(*) FROM olist_order_reviews;
    """),
    ("Q02 — SELECT, WHERE, ORDER BY: Top 10 Delivered Orders > R$ 150", """
        SELECT o.order_id, o.order_purchase_timestamp, c.customer_city,
               COALESCE(c.customer_state, 'Unknown') AS customer_state,
               p.payment_type, ROUND(p.payment_value, 2) AS payment_value
        FROM olist_orders o
        INNER JOIN olist_customers c      ON o.customer_id = c.customer_id
        INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
        WHERE o.order_status = 'delivered' AND p.payment_value > 150
        ORDER BY p.payment_value DESC LIMIT 10;
    """),
    ("Q03 — GROUP BY, HAVING, SUM, AVG: Revenue by English Category (HAVING items_sold >= 10)", """
        SELECT COALESCE(t.product_category_name_english, 'uncategorized') AS category_english,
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
    """),
    ("Q04 — Year-over-Year Monthly Order Trend (2016–2018)", """
        SELECT strftime('%m', order_purchase_timestamp) AS month_no,
               SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2016' THEN 1 ELSE 0 END) AS year_2016,
               SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2017' THEN 1 ELSE 0 END) AS year_2017,
               SUM(CASE WHEN strftime('%Y', order_purchase_timestamp) = '2018' THEN 1 ELSE 0 END) AS year_2018
        FROM olist_orders GROUP BY month_no ORDER BY month_no ASC;
    """),
    ("Q05 — INNER JOIN: Top 5 Cities by Delivered Revenue", """
        SELECT c.customer_city, COALESCE(c.customer_state, 'Unknown') AS customer_state,
               COUNT(DISTINCT o.order_id) AS total_orders,
               ROUND(SUM(p.payment_value), 2) AS total_revenue
        FROM olist_customers c
        INNER JOIN olist_orders o         ON c.customer_id = o.customer_id
        INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY c.customer_city, COALESCE(c.customer_state, 'Unknown')
        ORDER BY total_revenue DESC LIMIT 5;
    """),
    ("Q06 — LEFT JOIN: Customers With Zero Orders", """
        SELECT c.customer_id, c.customer_unique_id, c.customer_city,
               COALESCE(c.customer_state, 'Unknown') AS customer_state,
               COUNT(o.order_id) AS order_count
        FROM olist_customers c
        LEFT JOIN olist_orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id, c.customer_unique_id, c.customer_city, c.customer_state
        HAVING COUNT(o.order_id) = 0 ORDER BY c.customer_id ASC;
    """),
    ("Q07 — RIGHT JOIN: Unsold Products in Catalog", """
        SELECT pr.product_id,
               COALESCE(t.product_category_name_english, 'uncategorized') AS category_english,
               pr.product_weight_g, COUNT(i.order_id) AS times_ordered
        FROM olist_order_items i
        RIGHT JOIN olist_products_dataset pr           ON i.product_id = pr.product_id
        LEFT  JOIN product_category_name_translation t ON pr.product_category_name = t.product_category_name
        GROUP BY pr.product_id, t.product_category_name_english, pr.product_weight_g
        HAVING COUNT(i.order_id) = 0 ORDER BY pr.product_id ASC;
    """),
    ("Q08a — Scalar Subquery: Delivered Items Above Average Item Price (Top 10)", """
        SELECT i.order_id, i.product_id, ROUND(i.price, 2) AS item_price,
               ROUND((SELECT AVG(price) FROM olist_order_items), 2) AS avg_item_price
        FROM olist_order_items i
        INNER JOIN olist_orders o ON i.order_id = o.order_id
        WHERE o.order_status = 'delivered'
          AND i.price > (SELECT AVG(price) FROM olist_order_items)
        ORDER BY i.price DESC LIMIT 10;
    """),
    ("Q08b — Derived-Table Subquery: Average Revenue Per User (ARPU)", """
        SELECT ROUND(SUM(u.total_spend), 2) AS total_delivered_revenue,
               COUNT(u.customer_unique_id) AS paying_unique_customers,
               (SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers) AS total_unique_customers,
               ROUND(AVG(u.total_spend), 2) AS arpu_paying_users,
               ROUND(SUM(u.total_spend)/(SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers), 2) AS arpu_all_customers
        FROM (
            SELECT c.customer_unique_id, SUM(p.payment_value) AS total_spend
            FROM olist_customers c
            INNER JOIN olist_orders o         ON c.customer_id = o.customer_id
            INNER JOIN olist_order_payments p ON o.order_id    = p.order_id
            WHERE o.order_status = 'delivered' GROUP BY c.customer_unique_id
        ) AS u;
    """),
    ("Q09 — NULL Handling & Delivery Success Rate by State", """
        SELECT COALESCE(c.customer_state, 'Unknown') AS customer_state,
               COUNT(DISTINCT o.order_id) AS total_orders,
               SUM(CASE WHEN o.order_delivered_customer_date IS NOT NULL THEN 1 ELSE 0 END) AS delivered_orders,
               SUM(CASE WHEN o.order_delivered_customer_date IS NULL THEN 1 ELSE 0 END) AS null_delivery_date,
               ROUND(100.0*SUM(CASE WHEN o.order_delivered_customer_date IS NOT NULL THEN 1 ELSE 0 END)/COUNT(o.order_id), 1) AS delivery_success_pct,
               ROUND(SUM(p.payment_value), 2) AS total_payment_value
        FROM olist_customers c
        LEFT JOIN olist_orders o         ON c.customer_id = o.customer_id
        LEFT JOIN olist_order_payments p ON o.order_id    = p.order_id
        WHERE o.order_id IS NOT NULL
        GROUP BY COALESCE(c.customer_state, 'Unknown')
        ORDER BY total_payment_value DESC;
    """),
    ("Q10 — Payment Method Share & 5-Star Review %", """
        SELECT p.payment_type, COUNT(DISTINCT p.order_id) AS orders_count,
               ROUND(SUM(p.payment_value), 2) AS total_paid,
               ROUND(AVG(p.payment_value), 2) AS avg_payment,
               ROUND(AVG(r.review_score), 2) AS avg_review_score,
               ROUND(100.0*SUM(CASE WHEN r.review_score = 5 THEN 1 ELSE 0 END)/COUNT(r.review_id), 1) AS pct_5_star
        FROM olist_order_payments p
        LEFT JOIN olist_order_reviews r ON p.order_id = r.order_id
        GROUP BY p.payment_type ORDER BY total_paid DESC;
    """),
    ("Q11 — View (v_olist_order_summary): Top 5 Sellers by Gross Revenue", """
        SELECT seller_id, COUNT(order_id) AS items_sold,
               ROUND(SUM(item_gross_total), 2) AS gross_revenue,
               ROUND(AVG(review_score), 2) AS avg_review_score
        FROM v_olist_order_summary
        WHERE order_status = 'delivered'
        GROUP BY seller_id ORDER BY gross_revenue DESC LIMIT 5;
    """),
]

qr_rows = []
qr_merges = []
qr_heights = {1: 28}
qr_rows.append((1, [(1, "Task 3 — SQL Query Outputs (Olist Brazilian E-Commerce)", 1)] + [(c, "", 1) for c in range(2, 7)]))
qr_merges.append("A1:F1")
curr_r = 3

for title, sql in queries:
    headers, data = q(sql)
    span_cols = max(len(headers), 6)
    qr_heights[curr_r] = 22
    qr_rows.append((curr_r, [(1, title, 2)] + [(c, "", 2) for c in range(2, span_cols + 1)]))
    qr_merges.append(f"A{curr_r}:{col_letter(span_cols)}{curr_r}")
    curr_r += 1
    qr_rows.append((curr_r, [(ci, h, 3) for ci, h in enumerate(headers, start=1)]))
    curr_r += 1
    for dr in data:
        z = (curr_r % 2 == 1)
        cells = []
        for ci, v in enumerate(dr, start=1):
            if isinstance(v, float):
                st = 7 if z else 6
            elif isinstance(v, int):
                st = 9 if z else 8
            else:
                st = 5 if z else 4
            cells.append((ci, "NULL" if v is None else v, st))
        qr_rows.append((curr_r, cells))
        curr_r += 1
    curr_r += 1

# Add Q12 EXPLAIN QUERY PLAN before & after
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

for label, hdrs, dta in [
    ("Q12a — EXPLAIN QUERY PLAN (BEFORE idx_olist_orders_status_date)", hb, rb),
    ("Q12b — EXPLAIN QUERY PLAN (AFTER idx_olist_orders_status_date)", ha, ra),
]:
    qr_heights[curr_r] = 22
    qr_rows.append((curr_r, [(1, label, 2)] + [(c, "", 2) for c in range(2, 7)]))
    qr_merges.append(f"A{curr_r}:F{curr_r}")
    curr_r += 1
    qr_rows.append((curr_r, [(ci, h, 3) for ci, h in enumerate(hdrs, start=1)]))
    curr_r += 1
    for dr in dta:
        qr_rows.append((curr_r, [(ci, v, 4) for ci, v in enumerate(dr, start=1)]))
        curr_r += 1
    curr_r += 1

sheets.append(("Query_Results", build_sheet_xml(qr_rows, col_widths=[28, 24, 24, 24, 22, 22], merges=qr_merges, freeze_row=1, row_heights=qr_heights)))

# 3. Interview_Answers Sheet
qa_data = [
    ("1", "What is the difference between WHERE and HAVING?",
     "WHERE filters individual rows BEFORE GROUP BY and aggregation (cannot use SUM/COUNT/AVG). HAVING filters grouped/aggregated results AFTER GROUP BY (e.g., HAVING COUNT(i.order_item_id) >= 10)."),
    ("2", "What are the different types of joins?",
     "INNER JOIN (matching rows in both tables), LEFT JOIN (all left rows + matching right, NULL if unmatched), RIGHT JOIN (all right rows + matching left; native in SQLite 3.39+), FULL OUTER JOIN (all rows from both), CROSS JOIN (Cartesian product), SELF JOIN (table joined to itself)."),
    ("3", "How do you calculate Average Revenue Per User (ARPU) in SQL?",
     "Sum delivered payment_value per customer_unique_id in a derived table, then divide by paying users (R$ 651.91 across 45 paying unique customers) or all unique customers (R$ 543.26 across 54 unique customers)."),
    ("4", "What are subqueries?",
     "A SELECT statement nested inside another query (SELECT, FROM, WHERE, or HAVING). Types include scalar subqueries (single value), multi-row subqueries (IN/EXISTS), derived tables (inline views in FROM), and correlated subqueries."),
    ("5", "How do you optimize a SQL query?",
     "Add targeted indexes on WHERE/JOIN/ORDER BY columns, inspect EXPLAIN QUERY PLAN to eliminate full table scans and temp B-tree sorts, avoid SELECT *, filter early, avoid wrapping indexed columns in functions, and prefer JOIN/EXISTS over correlated subqueries."),
    ("6", "What is a view in SQL?",
     "A saved virtual table defined by a SELECT query (e.g., v_olist_order_summary). It runs dynamically without duplicating storage, improving reusability, readability, security, and maintainability."),
    ("7", "How would you handle NULL values in SQL?",
     "NULL means unknown/missing, not zero or empty string. Filter with IS NULL / IS NOT NULL, replace defaults with COALESCE() or IFNULL(), count NULLs using CASE WHEN, and remember COUNT(col)/SUM/AVG ignore NULLs while COUNT(*) includes them."),
]
ia_rows = [
    (1, [(1, "Task 3 — SQL Interview Questions & Answers", 1), (2, "", 1), (3, "", 1)]),
    (2, [(1, "#", 3), (2, "Interview Question", 3), (3, "Answer (Olist SQL Context)", 3)]),
]
ia_heights = {1: 28, 2: 22}
for idx, (num, ques, ans) in enumerate(qa_data, start=3):
    ia_rows.append((idx, [(1, num, 8), (2, ques, 12), (3, ans, 12)]))
    ia_heights[idx] = 56
sheets.append(("Interview_Answers", build_sheet_xml(ia_rows, col_widths=[6, 44, 88], merges=["A1:C1"], freeze_row=2, row_heights=ia_heights)))

# 4. All 8 Raw Olist Tables as Individual Sheets
raw_tables = [
    ("olist_customers", "olist_customers"),
    ("olist_sellers", "olist_sellers"),
    ("category_translation", "product_category_name_translation"),
    ("olist_products", "olist_products_dataset"),
    ("olist_orders", "olist_orders"),
    ("olist_order_items", "olist_order_items"),
    ("olist_order_payments", "olist_order_payments"),
    ("olist_order_reviews", "olist_order_reviews"),
]
for sname, tname in raw_tables:
    hdrs, rows_d = q(f"SELECT * FROM {tname}")
    sheets.append((sname, table_sheet(hdrs, rows_d)))

conn.close()

# Assemble valid XLSX (ZIP of OpenXML parts)
content_types_overrides = "".join(
    f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
    for i in range(1, len(sheets) + 1)
)
content_types = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
    '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
    f"{content_types_overrides}"
    "</Types>"
)

root_rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
    "</Relationships>"
)

wb_sheets = "".join(
    f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>'
    for i, (name, _) in enumerate(sheets, start=1)
)
workbook_xml = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
    f"<sheets>{wb_sheets}</sheets>"
    "</workbook>"
)

wb_rels_items = "".join(
    f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
    for i in range(1, len(sheets) + 1)
) + f'<Relationship Id="rId{len(sheets)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
wb_rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    f"{wb_rels_items}"
    "</Relationships>"
)

with zipfile.ZipFile(XLSX_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.writestr("[Content_Types].xml", content_types)
    zf.writestr("_rels/.rels", root_rels)
    zf.writestr("xl/workbook.xml", workbook_xml)
    zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
    zf.writestr("xl/styles.xml", STYLES_XML)
    for i, (_, sxml) in enumerate(sheets, start=1):
        zf.writestr(f"xl/worksheets/sheet{i}.xml", sxml)

print(f"SUCCESS: Created {XLSX_PATH} ({os.path.getsize(XLSX_PATH):,} bytes) with {len(sheets)} sheets:")
for i, (name, _) in enumerate(sheets, start=1):
    print(f"  {i:2d}. {name}")
