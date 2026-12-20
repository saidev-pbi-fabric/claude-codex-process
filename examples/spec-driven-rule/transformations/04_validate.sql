-- RULE-001, RULE-004: reject above-maximum quantities first and trim only specified lookup whitespace.
-- Requires ranked orders and raw_customers; run via load.py; produces one reason per rejected selected row.
CREATE TEMP TABLE validated AS
SELECT *, CASE
    WHEN (CASE WHEN substr(quantity, 1, 1) = '-' THEN substr(quantity, 2) ELSE quantity END) = ''
      OR (CASE WHEN substr(quantity, 1, 1) = '-' THEN substr(quantity, 2) ELSE quantity END) GLOB '*[^0-9]*' THEN 'INVALID_QTY'
    WHEN substr(quantity, 1, 1) != '-' AND (length(ltrim(quantity, '0')) > 10
      OR (length(ltrim(quantity, '0')) = 10 AND ltrim(quantity, '0') > '2147483647')) THEN 'INVALID_QTY'
    WHEN substr(quantity, 1, 1) = '-' AND ltrim(substr(quantity, 2), '0') != '' THEN 'NEGATIVE_QTY'
    WHEN ltrim(quantity, '-0') = '' THEN 'ZERO_QTY'
    WHEN NOT EXISTS (SELECT 1 FROM raw_customers c WHERE trim(coalesce(c.customer_id, ''), char(9)||char(10)||' ') = ranked.customer_id) THEN 'UNKNOWN_CUSTOMER'
    END AS reason
FROM ranked WHERE selection_rank = 1;
INSERT INTO rejects SELECT input_order, order_id,
    CASE WHEN reason = 'UNKNOWN_CUSTOMER' THEN 'RULE-004' ELSE 'RULE-001' END, reason
FROM validated WHERE reason IS NOT NULL;
