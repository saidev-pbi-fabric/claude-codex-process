-- RULE-001 to RULE-005: stage input rows; expect empty temporary input tables.
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (order_id TEXT, customer_id TEXT, category TEXT, quantity INTEGER, updated_at TEXT);
CREATE TEMP TABLE raw_orders (input_order INTEGER PRIMARY KEY, order_id TEXT, customer_id TEXT, category TEXT, quantity TEXT, updated_at TEXT);
CREATE TEMP TABLE raw_customers (customer_id TEXT);
CREATE TEMP TABLE raw_categories (category TEXT);
