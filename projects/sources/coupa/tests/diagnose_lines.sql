-- The gate checks a portfolio-wide count. Its exception can display any invoice
-- in that snapshot. Use this query to find the actual missing or invalid lines.
WITH lines AS (
  SELECT invoice_id, invoice_version, sum(line_amount) AS total,
         count(*) AS n, count(DISTINCT line_id) AS ids, count(line_amount) AS amounts
  FROM invoice_lines
  GROUP BY invoice_id, invoice_version
)
SELECT i.invoice_id, i.invoice_version, i.amount AS header_amount,
       l.total AS line_total, coalesce(l.n, 0) AS line_count
FROM silver_invoices i
LEFT JOIN lines l USING (invoice_id, invoice_version)
WHERE l.total IS NULL OR l.total <> i.amount OR l.n <> l.ids OR l.n <> l.amounts;
