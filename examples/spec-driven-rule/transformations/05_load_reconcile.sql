-- RULE-003, RULE-005: trim only specified category lookup whitespace, then load and reconcile counts.
-- Requires validated orders and raw_categories; run via load.py; produces mapped categories and load counts.
CREATE TEMP TABLE loadable AS
SELECT *, EXISTS (SELECT 1 FROM raw_categories c WHERE trim(coalesce(c.category, ''), char(9)||char(10)||' ') = validated.category) AS known_category
FROM validated WHERE reason IS NULL;
-- Fail instead of silently clamping integers that SQLite cannot represent.
CREATE TEMP TABLE quantity_range_check (valid INTEGER CHECK (valid = 1));
INSERT INTO quantity_range_check
SELECT CASE WHEN length(ltrim(quantity, '0')) < 19 OR
    (length(ltrim(quantity, '0')) = 19 AND ltrim(quantity, '0') <= '9223372036854775807') THEN 1 ELSE 0 END
FROM loadable;
INSERT INTO orders SELECT order_id, customer_id, CASE WHEN known_category THEN category ELSE 'Unmapped' END,
    CAST(quantity AS INTEGER), updated_at FROM loadable;
CREATE TEMP VIEW load_counts AS SELECT
    (SELECT count(*) FROM orders) AS loaded,
    (SELECT count(*) FROM rejects) AS rejected,
    (SELECT count(*) FROM ranked WHERE selection_rank > 1) AS superseded,
    (SELECT count(*) FROM loadable WHERE NOT known_category) AS warnings;
