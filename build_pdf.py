import html
import os
import re
import subprocess
import base64

OUT_DIR = r"c:\Users\BHANU SANJAY\Downloads\Google Flow – AI creative studio for video, images and custom tools_files\task3-sql-data-analysis"
SHOT_DIR = os.path.join(OUT_DIR, "screenshots")
SCRATCH = r"C:\Users\BHANU SANJAY\.gemini\antigravity\brain\78032ea7-2c74-44eb-a363-6bd826d45754\scratch"
HTML_PATH = os.path.join(SCRATCH, "submission.html")
PDF_PATH = os.path.join(OUT_DIR, "task3_submission.pdf")

with open(os.path.join(OUT_DIR, "README.md"), "r", encoding="utf-8") as f:
    readme_text = f.read()

readme_words = len(re.findall(r"\b\w+\b", readme_text))
print(f"README.md word count: {readme_words} words")

with open(os.path.join(OUT_DIR, "task3_queries.sql"), "r", encoding="utf-8") as f:
    sql_text = f.read()

with open(os.path.join(OUT_DIR, "answers.md"), "r", encoding="utf-8") as f:
    answers_md = f.read()

summary_paragraphs = [
    "For Task 3 of my Data Analyst Internship, I built a complete, reproducible ecommerce SQL analytics project using SQLite—a free, lightweight, zero-configuration relational database engine. I designed a normalized three-table schema consisting of customers (35 rows), products (18 rows across five categories), and orders (130 realistic transactions spanning 2025). To reflect real-world data imperfections, I intentionally included four missing customer regions, three NULL unit prices, three customers without orders, and two unsold catalog products.",
    "I wrote a well-commented SQL script (task3_queries.sql) covering core querying techniques (SELECT, WHERE, ORDER BY, GROUP BY, HAVING), aggregate functions (SUM, AVG, COUNT), all major join types (INNER, LEFT, and native SQLite RIGHT JOIN), scalar and derived-table subqueries for Average Revenue Per User (ARPU), and defensive NULL handling using COALESCE and IS NULL. I also created a reusable analysis view (v_order_summary) and measured query optimization by adding targeted indexes and comparing EXPLAIN QUERY PLAN outputs before and after.",
    "Through this task, I learned how to translate business questions into structured SQL pipelines, catch hidden gaps like inactive users and unsold inventory with outer joins, avoid NULL-related aggregation pitfalls, and verify index performance empirically. The data revealed that Electronics generated 57.7% of completed revenue, the North region led all territories, and paying-user ARPU reached $553.23."
]
summary_word_count = sum(len(re.findall(r"\b[\w\$\.]+\b", p)) for p in summary_paragraphs)
print(f"Summary word count: {summary_word_count} words")

def img_to_data_uri(path):
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/png;base64,{b64}"

def md_to_simple_html(md_text):
    """Lightweight converter for answers.md and README.md without external deps."""
    lines = md_text.splitlines()
    out = []
    in_code = False
    code_buf = []
    in_ul = False
    in_ol = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def inline(s):
        s = html.escape(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        return s

    for line in lines:
        if line.strip().startswith("```"):
            close_lists()
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                out.append(f'<pre class="code-block"><code>{html.escape(chr(10).join(code_buf))}</code></pre>')
            continue
        if in_code:
            code_buf.append(line)
            continue

        stripped = line.strip()
        if not stripped:
            close_lists()
            continue
        if stripped == "---":
            close_lists()
            out.append("<hr/>")
            continue
        if stripped.startswith("# "):
            close_lists()
            out.append(f"<h1>{inline(stripped[2:])}</h1>")
        elif stripped.startswith("## "):
            close_lists()
            out.append(f"<h2>{inline(stripped[3:])}</h2>")
        elif stripped.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline(stripped[2:])}</li>")
        elif re.match(r"^\d+\.\s+", stripped):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            content = re.sub(r"^\d+\.\s+", "", stripped)
            out.append(f"<li>{inline(content)}</li>")
        else:
            close_lists()
            out.append(f"<p>{inline(stripped)}</p>")

    close_lists()
    return "\n".join(out)

screenshots = [
    ("01_schema.png", "Figure 1 — Database Schema & Row Counts: Verification of all three tables (35 customers, 18 products, 130 orders) and PRAGMA table_info(orders) structure."),
    ("02_select_where_order.png", "Figure 2 — SELECT, WHERE, ORDER BY (Q02): Top 10 highest-value completed orders with non-null unit prices sorted descending by line total."),
    ("03_group_by.png", "Figure 3 — GROUP BY, HAVING, SUM & AVG (Q03 & Q04): Category revenue filtered by HAVING COUNT >= 10 (top) and full 2025 monthly revenue trend (bottom)."),
    ("04_inner_join.png", "Figure 4 — INNER JOIN (Q05): Top 10 customers ranked by total completed spend across joined customers, orders, and products tables."),
    ("05_left_join.png", "Figure 5 — LEFT JOIN (Q06): Customers who have never placed an order (churn and activation opportunities)."),
    ("06_right_join.png", "Figure 6 — RIGHT JOIN (Q07): Native SQLite RIGHT JOIN identifying two unsold products in the catalog."),
    ("07_subqueries_arpu.png", "Figure 7 — Subqueries & ARPU (Q08a & Q08b): Products priced above average catalog price (scalar subquery) and paying-user vs. all-customer ARPU (derived table)."),
    ("08_null_handling.png", "Figure 8 — NULL Handling (Q09): Regional revenue safely handling NULL customer regions via COALESCE and NULL unit prices via fallback list price."),
    ("09_view.png", "Figure 9 — Analysis View (Q10): Aggregated order volume, total amount, and average amount by status queried from v_order_summary."),
    ("10_explain_before_after_index.png", "Figure 10 — Query Optimization (Q11): EXPLAIN QUERY PLAN before and after creating composite index idx_orders_date_status(status, order_date), eliminating full table scan and temporary B-tree sort."),
]

shots_html = []
for fname, caption in screenshots:
    uri = img_to_data_uri(os.path.join(SHOT_DIR, fname))
    shots_html.append(f"""
    <figure class="shot">
      <img src="{uri}" alt="{html.escape(caption)}" />
      <figcaption>{html.escape(caption)}</figcaption>
    </figure>
    """)

html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Task 3: SQL for Data Analysis</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
  }}
  @page :first {{
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
  }}
  body {{
    font-family: "Segoe UI", Arial, sans-serif;
    color: #1e293b;
    line-height: 1.5;
    font-size: 10pt;
    margin: 0;
    padding: 0;
  }}
  .cover {{
    width: 210mm;
    height: 297mm;
    background: linear-gradient(145deg, #0f172a 0%, #1e293b 65%, #0c4a6e 100%);
    color: #f8fafc;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 28mm 22mm;
    page-break-after: always;
  }}
  .badge {{
    display: inline-block;
    background: rgba(56, 189, 248, 0.18);
    border: 1px solid rgba(56, 189, 248, 0.5);
    color: #7dd3fc;
    font-size: 9pt;
    font-weight: 600;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    padding: 6px 14px;
    border-radius: 999px;
    margin-bottom: 22px;
  }}
  .cover h1 {{
    font-size: 36pt;
    line-height: 1.12;
    margin: 0 0 14px 0;
    font-weight: 800;
    color: #ffffff;
  }}
  .cover .subtitle {{
    font-size: 14pt;
    color: #cbd5e1;
    max-width: 150mm;
    line-height: 1.45;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin-top: 26mm;
  }}
  .kpi {{
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 10px;
    padding: 16px;
  }}
  .kpi .val {{
    font-size: 20pt;
    font-weight: 700;
    color: #38bdf8;
    margin-bottom: 4px;
  }}
  .kpi .lbl {{
    font-size: 9pt;
    color: #cbd5e1;
  }}
  .cover-footer {{
    border-top: 1px solid rgba(148, 163, 184, 0.3);
    padding-top: 16px;
    display: flex;
    justify-content: space-between;
    font-size: 9.5pt;
    color: #cbd5e1;
  }}
  .section {{
    page-break-before: always;
  }}
  .section-title {{
    font-size: 18pt;
    font-weight: 700;
    color: #0f172a;
    border-bottom: 3px solid #0284c7;
    padding-bottom: 6px;
    margin: 0 0 14px 0;
  }}
  .summary-box {{
    background: #f8fafc;
    border-left: 4px solid #0284c7;
    padding: 16px 20px;
    border-radius: 0 8px 8px 0;
    margin-bottom: 18px;
    font-size: 10.5pt;
    line-height: 1.68;
  }}
  .summary-box p {{
    margin: 0 0 12px 0;
  }}
  .summary-box p:last-child {{
    margin-bottom: 0;
  }}
  .meta-table {{
    width: 100%;
    border-collapse: collapse;
    margin-top: 16px;
    font-size: 9.5pt;
  }}
  .meta-table th, .meta-table td {{
    border: 1px solid #cbd5e1;
    padding: 8px 12px;
    text-align: left;
  }}
  .meta-table th {{
    background: #e2e8f0;
    color: #0f172a;
    width: 28%;
  }}
  pre.sql-full {{
    background: #0f172a;
    color: #e2e8f0;
    font-family: Consolas, "Courier New", monospace;
    font-size: 6.9pt;
    line-height: 1.38;
    padding: 12px 14px;
    border-radius: 6px;
    white-space: pre-wrap;
    word-break: break-word;
    margin: 0;
  }}
  pre.code-block {{
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-left: 3px solid #0284c7;
    color: #0f172a;
    font-family: Consolas, "Courier New", monospace;
    font-size: 8.2pt;
    line-height: 1.42;
    padding: 10px 12px;
    border-radius: 4px;
    white-space: pre-wrap;
    margin: 8px 0 12px 0;
  }}
  code {{
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    font-family: Consolas, "Courier New", monospace;
    font-size: 8.8pt;
    color: #0f172a;
  }}
  .md-content h1 {{
    font-size: 14pt;
    color: #0f172a;
    margin: 8px 0 10px 0;
  }}
  .md-content h2 {{
    font-size: 11.5pt;
    color: #0369a1;
    margin: 14px 0 6px 0;
    page-break-after: avoid;
  }}
  .md-content p {{
    margin: 4px 0 8px 0;
    font-size: 9.5pt;
  }}
  .md-content ul, .md-content ol {{
    margin: 4px 0 8px 18px;
    padding: 0;
    font-size: 9.5pt;
  }}
  .md-content li {{
    margin-bottom: 3px;
  }}
  .md-content hr {{
    border: none;
    border-top: 1px solid #e2e8f0;
    margin: 10px 0;
  }}
  figure.shot {{
    margin: 0 0 16px 0;
    page-break-inside: avoid;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px;
    background: #ffffff;
  }}
  figure.shot img {{
    width: 100%;
    height: auto;
    display: block;
    border-radius: 4px;
  }}
  figure.shot figcaption {{
    margin-top: 6px;
    font-size: 8.8pt;
    color: #475569;
    font-weight: 500;
  }}
  .readme-card {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 18px 22px;
  }}
</style>
</head>
<body>

  <!-- COVER PAGE -->
  <div class="cover">
    <div>
      <div class="badge">Data Analyst Internship &bull; Task 3</div>
      <h1>SQL for Data<br/>Analysis</h1>
      <p class="subtitle">End-to-end relational querying, joins, subqueries, NULL handling, analytical views, and index-based query optimization on an ecommerce SQLite database.</p>
      <div class="kpi-grid">
        <div class="kpi">
          <div class="val">$15,490.42</div>
          <div class="lbl">Completed Revenue (2025)</div>
        </div>
        <div class="kpi">
          <div class="val">130</div>
          <div class="lbl">Ecommerce Orders Analyzed</div>
        </div>
        <div class="kpi">
          <div class="val">$553.23</div>
          <div class="lbl">Paying-User ARPU (28 users)</div>
        </div>
      </div>
    </div>
    <div class="cover-footer">
      <div><strong>Database Engine:</strong> SQLite 3.49.1 (Free &amp; Open-Source)</div>
      <div><strong>Deliverables:</strong> DB, SQL, Answers, Screenshots, README</div>
      <div><strong>Date:</strong> December 2026</div>
    </div>
  </div>

  <!-- ONE-PAGE SUMMARY -->
  <div class="section">
    <h2 class="section-title">Executive Summary: What I Built &amp; Learned</h2>
    <div class="summary-box">
      {''.join(f'<p>{p}</p>' for p in summary_paragraphs)}
    </div>
    <table class="meta-table">
      <tr><th>Database &amp; Tables</th><td><code>ecommerce.db</code> — <code>customers</code> (35 rows), <code>products</code> (18 rows), <code>orders</code> (130 rows)</td></tr>
      <tr><th>Data Quality Cases</th><td>4 customers with <code>NULL</code> region, 3 orders with <code>NULL</code> <code>unit_price</code>, 3 customers with 0 orders, 2 unsold products</td></tr>
      <tr><th>SQL Concepts Covered</th><td><code>SELECT</code>, <code>WHERE</code>, <code>ORDER BY</code>, <code>GROUP BY</code>, <code>HAVING</code>, <code>SUM</code>/<code>AVG</code>/<code>COUNT</code>, <code>INNER</code>/<code>LEFT</code>/<code>RIGHT JOIN</code>, subqueries, <code>COALESCE</code>, <code>VIEW</code>, indexes &amp; <code>EXPLAIN QUERY PLAN</code></td></tr>
      <tr><th>Top Category</th><td>Electronics — $8,939.04 (57.7% of completed revenue across 41 orders)</td></tr>
      <tr><th>Top Region</th><td>North — $8,860.74 (36 completed orders), followed by West ($2,209.51)</td></tr>
      <tr><th>Query Optimization</th><td>Composite index <code>idx_orders_date_status(status, order_date)</code> replaced full table scan &amp; temp B-tree sort with direct index range search</td></tr>
      <tr><th>How to Run</th><td><code>sqlite3 ecommerce.db &lt; task3_queries.sql</code></td></tr>
    </table>
  </div>

  <!-- FULL SQL SCRIPT -->
  <div class="section">
    <h2 class="section-title">Complete SQL Script (<code>task3_queries.sql</code>)</h2>
    <pre class="sql-full">{html.escape(sql_text)}</pre>
  </div>

  <!-- INTERVIEW ANSWERS -->
  <div class="section">
    <h2 class="section-title">Interview Questions &amp; Answers (<code>answers.md</code>)</h2>
    <div class="md-content">
      {md_to_simple_html(answers_md)}
    </div>
  </div>

  <!-- SCREENSHOTS WITH CAPTIONS -->
  <div class="section">
    <h2 class="section-title">Query Output Screenshots</h2>
    {''.join(shots_html)}
  </div>

  <!-- README CONTENT -->
  <div class="section">
    <h2 class="section-title">Repository README (<code>README.md</code>)</h2>
    <div class="readme-card md-content">
      {md_to_simple_html(readme_text)}
    </div>
  </div>

</body>
</html>
"""

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html_doc)

edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
cmd = [
    edge_exe,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={PDF_PATH}",
    HTML_PATH,
]
res = subprocess.run(cmd, capture_output=True, text=True)
print("Edge exit code:", res.returncode)
if res.stderr:
    print("Edge stderr:", res.stderr[:500])
if os.path.exists(PDF_PATH):
    print(f"PDF created: {PDF_PATH} ({os.path.getsize(PDF_PATH):,} bytes)")
else:
    print("ERROR: PDF was not created!")
