# Task 3: SQL for Data Analysis — Interview Questions & Answers

---

## 1. What is the difference between `WHERE` and `HAVING`?

Both filter data, but at different stages of SQL execution:

- **`WHERE`** filters **individual rows before** `GROUP BY` and aggregation. It cannot reference aggregate functions like `SUM()`, `COUNT()`, or `AVG()`.
- **`HAVING`** filters **grouped results after** `GROUP BY` has been applied and can filter directly on aggregates.

**Example (Olist schema):**
```sql
SELECT COALESCE(t.product_category_name_english, 'uncategorized') AS category,
       COUNT(i.order_item_id) AS items_sold,
       ROUND(SUM(i.price), 2) AS total_revenue
FROM olist_order_items i
INNER JOIN olist_orders o ON i.order_id = o.order_id
INNER JOIN olist_products_dataset pr ON i.product_id = pr.product_id
LEFT JOIN product_category_name_translation t ON pr.product_category_name = t.product_category_name
WHERE o.order_status = 'delivered'      -- Filters rows BEFORE grouping
GROUP BY category
HAVING COUNT(i.order_item_id) >= 10;    -- Filters groups AFTER aggregation
```

---

## 2. What are the different types of joins?

Joins combine rows from two or more tables using a related column:

- **`INNER JOIN`**: Returns only rows with matching keys in **both** tables.
- **`LEFT JOIN`**: Returns **all** rows from the left table and matching rows from the right (`NULL` when unmatched) — used to find customers with zero orders.
- **`RIGHT JOIN`**: Returns **all** rows from the right table and matching rows from the left (`NULL` when unmatched). Supported natively in SQLite 3.39+ — used to find unsold products.
- **`FULL OUTER JOIN`**: Returns all rows from both tables, filling unmatched sides with `NULL`.
- **`CROSS JOIN`**: Returns the Cartesian product of both tables.
- **`SELF JOIN`**: Joins a table to itself (e.g., comparing records within the same hierarchy).

---

## 3. How do you calculate Average Revenue Per User (ARPU) in SQL?

Divide total delivered revenue by the count of unique users (`customer_unique_id` in Olist, since `customer_id` is per order):

```sql
SELECT
    ROUND(SUM(u.total_spend), 2) AS total_delivered_revenue,
    COUNT(u.customer_unique_id) AS paying_unique_customers,
    (SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers) AS total_unique_customers,
    ROUND(AVG(u.total_spend), 2) AS arpu_paying_users,
    ROUND(SUM(u.total_spend) / (SELECT COUNT(DISTINCT customer_unique_id) FROM olist_customers), 2) AS arpu_all_customers
FROM (
    SELECT c.customer_unique_id, SUM(p.payment_value) AS total_spend
    FROM olist_customers c
    INNER JOIN olist_orders o ON c.customer_id = o.customer_id
    INNER JOIN olist_order_payments p ON o.order_id = p.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
) AS u;
```

In our Olist sample database, delivered revenue is **R$ 29,336.15** across **45 paying unique customers** (54 total unique), yielding **R$ 651.91** ARPU for paying users and **R$ 543.26** across all users.

---

## 4. What are subqueries?

A **subquery** (nested/inner query) is a `SELECT` statement embedded inside another query (`SELECT`, `FROM`, `WHERE`, or `HAVING`):

- **Scalar subquery**: Returns one value (e.g., `WHERE i.price > (SELECT AVG(price) FROM olist_order_items)`).
- **Multi-row subquery**: Returns multiple rows for `IN`, `ANY`, `ALL`, or `EXISTS`.
- **Derived table (inline view)**: Acts as a temporary table inside `FROM` (e.g., `u` in the ARPU query above).
- **Correlated subquery**: References an outer-query column and runs per outer row.

---

## 5. How do you optimize a SQL query?

1. **Add targeted indexes** on columns used in `WHERE`, `JOIN`, and `ORDER BY` (e.g., `idx_olist_orders_status_date(order_status, order_purchase_timestamp)`).
2. **Verify with `EXPLAIN QUERY PLAN`** (SQLite) or `EXPLAIN ANALYZE` (PostgreSQL/MySQL) to eliminate full table scans and temporary B-tree sorts.
3. **Select only needed columns** instead of `SELECT *`.
4. **Filter early** with `WHERE` before joining or aggregating; avoid wrapping indexed columns in functions.
5. **Replace slow correlated subqueries** with `JOIN`s or `EXISTS`.
6. **Avoid unnecessary `DISTINCT` / `ORDER BY`**, and paginate with `LIMIT`.

---

## 6. What is a view in SQL?

A **view** is a saved virtual table defined by a `SELECT` query. It executes dynamically whenever queried without duplicating raw storage.

**Benefits:**
- **Reusability**: Centralizes complex 7-table joins like `v_olist_order_summary`.
- **Readability**: Simplifies downstream analyst reporting.
- **Security**: Exposes only approved columns/rows.
- **Maintainability**: Business logic updates happen in one place.

---

## 7. How would you handle NULL values in SQL?

`NULL` means **unknown/missing**, never zero or an empty string:

- **Filter with `IS NULL` / `IS NOT NULL`** (never `= NULL`).
- **Replace defaults using `COALESCE()` or `IFNULL()`**: e.g., `COALESCE(customer_state, 'Unknown')` or `COALESCE(product_category_name_english, 'uncategorized')`.
- **Use `CASE WHEN` for counting missing values**: e.g., `SUM(CASE WHEN order_delivered_customer_date IS NULL THEN 1 ELSE 0 END)`.
- **Know aggregate behavior**: `COUNT(*)` includes `NULL`s; `COUNT(col)`, `SUM(col)`, and `AVG(col)` ignore them.
- **Enforce `NOT NULL` constraints** at the schema level where appropriate.
