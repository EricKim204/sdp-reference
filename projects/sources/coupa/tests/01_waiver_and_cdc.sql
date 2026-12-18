-- Run once after the baseline job. Two identical approval events exercise deduplication.
INSERT INTO input_approvals VALUES (103, 1, 'BUY-103'), (103, 1, 'BUY-103');

-- NULL fields mean unchanged on UPSERT. The deleted supplier has no invoice history.
INSERT INTO input_suppliers VALUES
  (1, NULL, 'Melbourne', 3, 'UPSERT'),
  (2, NULL, NULL, 2, 'DELETE');
