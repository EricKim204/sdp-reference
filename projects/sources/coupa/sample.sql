-- Select a new sandbox catalog and schema. Run these statements once.
CREATE TABLE input_suppliers USING DELTA AS
SELECT * FROM VALUES
  (1, 'Example Supply', 'Sydney', 2, 'UPSERT'),
  (1, 'Old Name', 'Sydney', 1, 'UPSERT'),
  (2, 'Retiring Supply', 'Perth', 1, 'UPSERT')
AS t(supplier_id, supplier_name, city, event_version, operation);

CREATE TABLE input_orders USING DELTA AS
SELECT * FROM VALUES (10, 1, ' aud ', 100.00)
AS t(order_id, supplier_id, currency, approved_limit);

-- One immutable invoice per ID. The source supplies the limit for preliminary
-- screening. Finance compares it with the authoritative order before publication.
CREATE TABLE input_invoices USING DELTA AS
SELECT * FROM VALUES
  (101, 1, 10, 1, 'AUD', 50.00, 100.00),
  (102, 1, 10, 1, 'AUD', NULL, 100.00),
  (103, 1, 10, 1, 'AUD', 120.00, 100.00)
AS t(invoice_id, invoice_version, order_id, supplier_id, currency, amount, approved_limit);

CREATE TABLE input_invoice_lines USING DELTA AS
SELECT * FROM VALUES (101, 1, 1, 30.00), (101, 1, 2, 20.00), (103, 1, 1, 120.00)
AS t(invoice_id, invoice_version, line_id, line_amount);

-- Only an authorised reviewer should have write access in a real deployment.
CREATE TABLE input_approvals (
  invoice_id INT, invoice_version INT, approval_ticket STRING
) USING DELTA;
