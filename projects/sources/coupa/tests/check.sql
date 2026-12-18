-- Read-only checks. Run in the same sandbox after each publication attempt.
SELECT supplier_id, supplier_name, city, event_version FROM silver_suppliers;
SELECT order_id, currency FROM silver_orders;
SELECT invoice_id, invoice_version, failed_rules FROM rejected_invoices;
SELECT invoice_id, clearance, approval_ticket FROM silver_invoices;
SELECT DISTINCT raw_count, accepted_count, rejected_count, released_count,
       orphan_count, bad_lines, bad_approvals FROM reconciliation_gate;
SELECT * FROM supplier_spend;
SELECT * FROM spend_by_currency;
