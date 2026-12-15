# Task 3: SQL for Data Analysis (Olist Brazilian E-Commerce)

**Objective:** Extract, join, aggregate, and optimize queries on the Olist Brazilian E-Commerce schema using SQLite.

**Tools:** SQLite 3.49.1, Python (free/open-source).

**Dataset:** `ecommerce.db` mirrors all 8 core Olist tables from the uploaded notebook with a realistic self-contained sample: 60 customers (5 `NULL` states), 12 sellers, 10 category translations, 20 products (2 `NULL` categories), 150 orders (2016–2018), 174 items, 150 payments, and 140 reviews.

**Files:** `ecommerce.db`, `task3_queries.sql`, `answers.md`, `screenshots/` (10 PNGs), `task3_submission.pdf`.

**How to Run:**
```bash
sqlite3 ecommerce.db < task3_queries.sql
```

**Key Findings:**
1. **Top cities:** São Paulo (R$ 5,638.67), Belo Horizonte (R$ 5,394.90), and Rio de Janeiro (R$ 3,805.58).
2. **Top category:** `computers_accessories` led revenue at R$ 7,629.48 (20 items).
3. **ARPU & payments:** R$ 651.91 paying-user ARPU; `credit_card` drove 73.3% of orders (R$ 26,955.00).
