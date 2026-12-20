-- RULE-001, RULE-002: trim and validate required fields and timestamps; expect one preliminary status per input row.
CREATE TEMP TABLE prepared AS
SELECT input_order,
       trim(coalesce(order_id, ''), char(9)||char(10)||char(11)||char(12)||char(13)||' ') AS order_id,
       trim(coalesce(customer_id, ''), char(9)||char(10)||char(11)||char(12)||char(13)||' ') AS customer_id,
       trim(coalesce(category, ''), char(9)||char(10)||char(11)||char(12)||char(13)||' ') AS category,
       trim(coalesce(quantity, ''), char(9)||char(10)||char(11)||char(12)||char(13)||' ') AS quantity,
       trim(coalesce(updated_at, ''), char(9)||char(10)||char(11)||char(12)||char(13)||' ') AS updated_at
FROM raw_orders;
CREATE TEMP TABLE preliminary AS
SELECT *, CASE
    WHEN order_id = '' OR customer_id = '' OR category = '' OR quantity = '' OR updated_at = '' THEN 'MISSING_FIELD'
    WHEN length(updated_at) != 20
      OR updated_at NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9]Z'
      OR substr(updated_at, 1, 4) = '0000'
      OR CAST(substr(updated_at, 12, 2) AS INTEGER) > 23
      OR CAST(substr(updated_at, 15, 2) AS INTEGER) > 59
      OR CAST(substr(updated_at, 18, 2) AS INTEGER) > 59
      OR date(substr(updated_at, 1, 10), '+0 days') IS NOT substr(updated_at, 1, 10)
      THEN 'INVALID_TIMESTAMP'
    END AS early_reason
FROM prepared;
CREATE TEMP TABLE rejects (input_order INTEGER, order_id TEXT, rule TEXT, reason TEXT);
INSERT INTO rejects SELECT input_order, order_id,
    CASE WHEN early_reason = 'MISSING_FIELD' THEN 'RULE-001' ELSE 'RULE-002' END, early_reason
FROM preliminary WHERE early_reason IS NOT NULL;
