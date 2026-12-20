-- RULE-002: select latest timestamp and last input row on ties; expect one selected row per valid order ID.
CREATE TEMP TABLE ranked AS
SELECT *, row_number() OVER (PARTITION BY order_id ORDER BY updated_at DESC, input_order DESC) AS selection_rank
FROM preliminary WHERE early_reason IS NULL;
