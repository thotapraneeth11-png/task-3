import base64
import html
import os
import re
import subprocess

OUT_DIR = r"c:\Users\BHANU SANJAY\Downloads\Google Flow – AI creative studio for video, images and custom tools_files\task3-sql-data-analysis"
SHOT_DIR = os.path.join(OUT_DIR, "screenshots")
SCRATCH = r"C:\Users\BHANU SANJAY\.gemini\antigravity\brain\78032ea7-2c74-44eb-a363-6bd826d45754\scratch"
HTML_PATH = os.path.join(SCRATCH, "olist_submission.html")
PDF_PATH = os.path.join(OUT_DIR, "task3_submission.pdf")
PROFILE_DIR = os.path.join(SCRATCH, "chrome_profile")
os.makedirs(PROFILE_DIR, exist_ok=True)

with open(os.path.join(OUT_DIR, "README.md"), "r", encoding="utf-8") as f:
    readme_text = f.read()
print("README.md word count:", len(re.findall(r"\S+", readme_text)))

with open(os.path.join(OUT_DIR, "task3_queries.sql"), "r", encoding="utf-8") as f:
    sql_text = f.read()

with open(os.path.join(OUT_DIR, "answers.md"), "r", encoding="utf-8") as f:
    answers_md = f.read()

summary_paragraphs = [
    "For Task 3 of my Data Analyst Internship, I built a complete SQL analytics project modeled on the Olist Brazilian E-Commerce dataset from the uploaded Kaggle notebook, using SQLite—a free, lightweight, open-source relational database engine. I reproduced the exact eight-table schema (customers, sellers, category translations, products, orders, order items, payments, and reviews) and loaded a realistic, self-contained sample dataset featuring 60 customers, 12 sellers, 20 products, 150 orders across 2016–2018, 174 order items, 150 payments, and 140 reviews. To test real-world data quality handling, I included five missing customer states, two uncategorized products, four customers with zero orders, two unsold products, and NULL delivery dates on undelivered orders.",
    "In task3_queries.sql, I wrote well-commented queries covering SELECT, WHERE, ORDER BY, GROUP BY, HAVING, SUM/AVG/COUNT aggregates, INNER/LEFT/native SQLite RIGHT JOINs, scalar and derived-table subqueries for ARPU, year-over-year monthly trends, state delivery success rates, payment preferences, and defensive NULL handling with COALESCE and IS NULL. I also built a reusable seven-table view (v_olist_order_summary) and verified query optimization using EXPLAIN QUERY PLAN before and after creating indexes.",
    "From this task, I learned how to translate multi-table ecommerce questions into clean, maintainable SQL pipelines. Key findings showed São Paulo led city revenue (R$ 5,638.67), computers_accessories was the top category (R$ 7,629.48), credit cards drove 73.3% of orders, and paying-user ARPU reached R$ 651.91."
]
print("Summary word count:", sum(len(re.findall(r"\S+", p)) for p in summary_paragraphs))

def img_to_data_uri(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")

def md_to_simple_html(md_text):
    lines = md_text.splitlines()
    out, in_code, code_buf, in_ul, in_ol = [], False, [], False, False
    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul: out.append("</ul>"); in_ul = False
        if in_ol: out.append("</ol>"); in_ol = False
    def inline(s):
        s = html.escape(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        return s
    for line in lines:
        if line.strip().startswith("```"):
            close_lists()
            if not in_code:
                in_code, code_buf = True, []
            else:
                in_code = False
                out.append(f'<pre class="code-block"><code>{html.escape(chr(10).join(code_buf))}</code></pre>')
            continue
        if in_code:
            code_buf.append(line)
            continue
        st = line.strip()
        if not st: close_lists(); continue
        if st == "---": close_lists(); out.append("<hr/>"); continue
        if st.startswith("# "): close_lists(); out.append(f"<h1>{inline(st[2:])}</h1>")
        elif st.startswith("## "): close_lists(); out.append(f"<h2>{inline(st[3:])}</h2>")
        elif st.startswith("- "):
            if in_ol: out.append("</ol>"); in_ol = False
            if not in_ul: out.append("<ul>"); in_ul = True
            out.append(f"<li>{inline(st[2:])}</li>")
        elif re.match(r"^\d+\.\s+", st):
            if in_ul: out.append("</ul>"); in_ul = False
            if not in_ol: out.append("<ol>"); in_ol = True
            out.append(f"<li>{inline(re.sub(r'^\\d+\\.\\s+', '', st))}</li>")
        else:
            close_lists(); out.append(f"<p>{inline(st)}</p>")
    close_lists()
    return "\n".join(out)

screenshots = [
    ("01_schema.png", "Figure 1 — Olist Database Schema & Row Counts (Q01): All 8 relational tables matching the uploaded notebook schema plus PRAGMA table_info(olist_orders)."),
    ("02_select_where_order.png", "Figure 2 — SELECT, WHERE, ORDER BY (Q02): Top 10 delivered orders above R$ 150 sorted descending by payment value."),
    ("03_group_by.png", "Figure 3 — GROUP BY, HAVING, SUM, AVG & YoY Trend (Q03 & Q04): Category revenue filtered by HAVING items_sold >= 10 (top) and 2016–2018 monthly order trend (bottom)."),
    ("04_inner_join.png", "Figure 4 — INNER JOIN (Q05): Top 5 Brazilian cities by delivered payment revenue (São Paulo, Belo Horizonte, Rio de Janeiro, Florianópolis, Brasília)."),
    ("05_left_join.png", "Figure 5 — LEFT JOIN (Q06): Customers registered in olist_customers with zero orders."),
    ("06_right_join.png", "Figure 6 — RIGHT JOIN (Q07): Native SQLite RIGHT JOIN identifying two unsold catalog products."),
    ("07_subqueries_arpu.png", "Figure 7 — Subqueries & ARPU (Q08a & Q08b): Above-average priced delivered items (scalar subquery) and paying-user vs. all-user ARPU (derived table)."),
    ("08_null_handling.png", "Figure 8 — NULL Handling, Delivery Rate & Payment Analysis (Q09 & Q10): Bucketing missing customer states as 'Unknown', counting NULL delivery dates, and payment method 5-star review shares."),
    ("09_view.png", "Figure 9 — Analysis View (Q11): Top 5 sellers by gross revenue and average review score queried from the 7-table v_olist_order_summary view."),
    ("10_explain_before_after_index.png", "Figure 10 — Query Optimization (Q12): EXPLAIN QUERY PLAN before and after creating idx_olist_orders_status_date, eliminating full table scan and temp B-tree sort."),
]

shots_html = "\n".join(
    f'<figure class="shot"><img src="{img_to_data_uri(os.path.join(SHOT_DIR, fn))}" alt="{html.escape(cap)}"/><figcaption>{html.escape(cap)}</figcaption></figure>'
    for fn, cap in screenshots
)

html_doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Task 3: SQL for Data Analysis — Olist</title>
<style>
  @page {{ size: A4; margin: 16mm 14mm; }}
  @page :first {{ margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; color: #1e293b; line-height: 1.48; font-size: 9.8pt; margin: 0; }}
  .cover {{ width: 210mm; height: 297mm; background: linear-gradient(145deg, #0f172a 0%, #1e293b 60%, #0c4a6e 100%); color: #f8fafc; display: flex; flex-direction: column; justify-content: space-between; padding: 28mm 22mm; page-break-after: always; }}
  .badge {{ display: inline-block; background: rgba(56,189,248,.18); border: 1px solid rgba(56,189,248,.5); color: #7dd3fc; font-size: 9pt; font-weight: 600; letter-spacing: 1.2px; text-transform: uppercase; padding: 6px 14px; border-radius: 999px; margin-bottom: 22px; }}
  .cover h1 {{ font-size: 34pt; line-height: 1.12; margin: 0 0 12px 0; font-weight: 800; color: #fff; }}
  .cover .subtitle {{ font-size: 13pt; color: #cbd5e1; max-width: 155mm; line-height: 1.48; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 24mm; }}
  .kpi {{ background: rgba(255,255,255,.07); border: 1px solid rgba(148,163,184,.25); border-radius: 10px; padding: 16px; }}
  .kpi .val {{ font-size: 19pt; font-weight: 700; color: #38bdf8; margin-bottom: 4px; }}
  .kpi .lbl {{ font-size: 8.8pt; color: #cbd5e1; }}
  .cover-footer {{ border-top: 1px solid rgba(148,163,184,.3); padding-top: 14px; display: flex; justify-content: space-between; font-size: 9pt; color: #cbd5e1; }}
  .section {{ page-break-before: always; }}
  .section-title {{ font-size: 17pt; font-weight: 700; color: #0f172a; border-bottom: 3px solid #0284c7; padding-bottom: 5px; margin: 0 0 12px 0; }}
  .summary-box {{ background: #f8fafc; border-left: 4px solid #0284c7; padding: 15px 18px; border-radius: 0 8px 8px 0; margin-bottom: 16px; font-size: 10.2pt; line-height: 1.65; }}
  .summary-box p {{ margin: 0 0 11px 0; }} .summary-box p:last-child {{ margin-bottom: 0; }}
  .meta-table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 9.2pt; }}
  .meta-table th, .meta-table td {{ border: 1px solid #cbd5e1; padding: 7px 10px; text-align: left; }}
  .meta-table th {{ background: #e2e8f0; color: #0f172a; width: 27%; }}
  pre.sql-full {{ background: #0f172a; color: #e2e8f0; font-family: Consolas, "Courier New", monospace; font-size: 6.1pt; line-height: 1.32; padding: 10px 12px; border-radius: 6px; white-space: pre-wrap; word-break: break-word; margin: 0; }}
  pre.code-block {{ background: #f1f5f9; border: 1px solid #cbd5e1; border-left: 3px solid #0284c7; font-family: Consolas, "Courier New", monospace; font-size: 7.9pt; line-height: 1.38; padding: 9px 11px; border-radius: 4px; white-space: pre-wrap; margin: 7px 0 10px 0; }}
  code {{ background: #f1f5f9; padding: 1px 4px; border-radius: 3px; font-family: Consolas, "Courier New", monospace; font-size: 8.5pt; color: #0f172a; }}
  .md-content h1 {{ font-size: 13.5pt; color: #0f172a; margin: 6px 0 8px 0; }}
  .md-content h2 {{ font-size: 11pt; color: #0369a1; margin: 12px 0 5px 0; page-break-after: avoid; }}
  .md-content p, .md-content ul, .md-content ol {{ font-size: 9.2pt; margin: 4px 0 7px 0; }}
  .md-content ul, .md-content ol {{ margin-left: 18px; padding: 0; }}
  .md-content hr {{ border: none; border-top: 1px solid #e2e8f0; margin: 8px 0; }}
  figure.shot {{ margin: 0 0 14px 0; page-break-inside: avoid; border: 1px solid #cbd5e1; border-radius: 8px; padding: 7px; background: #fff; }}
  figure.shot img {{ width: 100%; height: auto; display: block; border-radius: 4px; }}
  figure.shot figcaption {{ margin-top: 5px; font-size: 8.4pt; color: #475569; font-weight: 500; }}
  .readme-card {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 16px 20px; }}
</style></head><body>

<div class="cover">
  <div>
    <div class="badge">Data Analyst Internship &bull; Task 3</div>
    <h1>SQL for Data Analysis<br/>Olist Brazilian E-Commerce</h1>
    <p class="subtitle">Relational querying, multi-table joins, subqueries, NULL handling, analytical views, and index optimization in SQLite — built from the uploaded Brazilian E-Commerce notebook schema.</p>
    <div class="kpi-grid">
      <div class="kpi"><div class="val">R$ 29,336</div><div class="lbl">Delivered Revenue (2016–2018)</div></div>
      <div class="kpi"><div class="val">8 Tables / 150</div><div class="lbl">Olist Schema &amp; Orders</div></div>
      <div class="kpi"><div class="val">R$ 651.91</div><div class="lbl">Paying-User ARPU (45 users)</div></div>
    </div>
  </div>
  <div class="cover-footer">
    <div><strong>Engine:</strong> SQLite 3.49.1 (Free &amp; Open-Source)</div>
    <div><strong>Top City:</strong> São Paulo (R$ 5,638.67)</div>
    <div><strong>Date:</strong> December 2026</div>
  </div>
</div>

<div class="section">
  <h2 class="section-title">Executive Summary: What I Built &amp; Learned</h2>
  <div class="summary-box">{''.join(f'<p>{p}</p>' for p in summary_paragraphs)}</div>
  <table class="meta-table">
    <tr><th>Schema Source</th><td><code>brazilian-e-commerce-dive-deep-using-sql.ipynb</code> (Olist Brazilian E-Commerce)</td></tr>
    <tr><th>Tables (8)</th><td><code>olist_customers</code> (60), <code>olist_sellers</code> (12), <code>product_category_name_translation</code> (10), <code>olist_products_dataset</code> (20), <code>olist_orders</code> (150), <code>olist_order_items</code> (174), <code>olist_order_payments</code> (150), <code>olist_order_reviews</code> (140)</td></tr>
    <tr><th>SQL Concepts</th><td><code>SELECT</code>, <code>WHERE</code>, <code>ORDER BY</code>, <code>GROUP BY</code>, <code>HAVING</code>, <code>SUM/AVG/COUNT</code>, <code>INNER/LEFT/RIGHT JOIN</code>, subqueries, <code>COALESCE</code>, <code>VIEW</code>, indexes &amp; <code>EXPLAIN QUERY PLAN</code></td></tr>
    <tr><th>Top City &amp; Category</th><td>São Paulo, SP (R$ 5,638.67) &bull; <code>computers_accessories</code> (R$ 7,629.48)</td></tr>
    <tr><th>Payment Mix</th><td><code>credit_card</code> — 110 orders (73.3%), R$ 26,955.00 paid, 64.7% 5-star reviews</td></tr>
    <tr><th>Index Result</th><td><code>idx_olist_orders_status_date</code> eliminated full table scan &amp; temp B-tree sort</td></tr>
    <tr><th>Run Command</th><td><code>sqlite3 ecommerce.db &lt; task3_queries.sql</code></td></tr>
  </table>
</div>

<div class="section">
  <h2 class="section-title">Complete SQL Script (<code>task3_queries.sql</code>)</h2>
  <pre class="sql-full">{html.escape(sql_text)}</pre>
</div>

<div class="section">
  <h2 class="section-title">Interview Questions &amp; Answers (<code>answers.md</code>)</h2>
  <div class="md-content">{md_to_simple_html(answers_md)}</div>
</div>

<div class="section">
  <h2 class="section-title">Query Output Screenshots</h2>
  {shots_html}
</div>

<div class="section">
  <h2 class="section-title">Repository README (<code>README.md</code>)</h2>
  <div class="readme-card md-content">{md_to_simple_html(readme_text)}</div>
</div>

</body></html>"""

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html_doc)

# Use Chrome headless (or fallback to Edge) with isolated user-data-dir so it exits cleanly and fast
chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
browser = chrome_exe if os.path.exists(chrome_exe) else edge_exe
print("Using browser:", browser)

cmd = [
    browser,
    "--headless=new",
    "--disable-gpu",
    "--no-sandbox",
    f"--user-data-dir={PROFILE_DIR}",
    "--no-pdf-header-footer",
    f"--print-to-pdf={PDF_PATH}",
    "file:///" + HTML_PATH.replace("\\", "/"),
]
res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
print("Exit code:", res.returncode)
if os.path.exists(PDF_PATH):
    print(f"SUCCESS: PDF created at {PDF_PATH} ({os.path.getsize(PDF_PATH):,} bytes)")
else:
    print("STDERR:", res.stderr[:800])
