"""Commit reconciliation counts and the exact invoice rows they validate together."""

from pyspark import pipelines as dp


@dp.materialized_view()
@dp.expect_all_or_fail(
    {
        "route_balance": "raw_count = auto_count + rejected_count",
        "release_balance": "accepted_count = auto_count + released_count",
        "unique_invoices": "accepted_count = distinct_ids",
        "unique_keys": "accepted_count = distinct_keys",
        "unique_orders": "duplicate_orders = 0",
        "approved_versions": "bad_approvals = 0",
        "valid_references": "orphan_count = 0",
        "complete_lines": "bad_lines = 0",
        "hold_limit": "rejected_count - released_count BETWEEN 0 AND 2",
    }
)
def reconciliation_gate():
    # LEFT JOIN preserves the control row even on an empty invoice set.
    return spark.sql("""
        WITH totals AS (
          SELECT count(*) accepted_count,
                 count_if(clearance = 'AUTO') auto_count,
                 count_if(clearance = 'WAIVER') released_count,
                 count(DISTINCT invoice_id) distinct_ids,
                 count(DISTINCT supplier_id, order_id, invoice_id) distinct_keys
          FROM silver_invoices
        ), lines AS (
          SELECT invoice_id, invoice_version, sum(line_amount) total,
                 count(*) n, count(DISTINCT line_id) ids, count(line_amount) amounts
          FROM invoice_lines GROUP BY invoice_id, invoice_version
        ), checks AS (
          SELECT count_if(o.order_id IS NULL OR s.supplier_id IS NULL) orphan_count,
                 count_if(l.total IS NULL OR l.total <> i.amount
                          OR l.n <> l.ids OR l.n <> l.amounts) bad_lines
          FROM silver_invoices i
          LEFT JOIN silver_orders o
            ON i.order_id = o.order_id AND i.supplier_id = o.supplier_id
            AND i.currency = o.currency AND i.approved_limit = o.approved_limit
          LEFT JOIN silver_suppliers s ON i.supplier_id = s.supplier_id
          LEFT JOIN lines l ON i.invoice_id = l.invoice_id
                           AND i.invoice_version = l.invoice_version
        ), approvals AS (
          SELECT count(*) bad_approvals
          FROM input_approvals a LEFT ANTI JOIN silver_invoices i
            ON a.invoice_id = i.invoice_id AND a.invoice_version = i.invoice_version
            AND a.approval_ticket = i.approval_ticket AND i.clearance = 'WAIVER'
        ), metrics AS (
          SELECT t.*, c.*, a.*,
                 (SELECT count(*) FROM bronze_invoices) raw_count,
                 (SELECT count(*) FROM rejected_invoices) rejected_count,
                 (SELECT count(*) - count(DISTINCT order_id) FROM silver_orders)
                   duplicate_orders
          FROM totals t CROSS JOIN checks c CROSS JOIN approvals a
        )
        SELECT m.*, i.invoice_id, i.supplier_id, i.currency, i.amount, i.clearance
        FROM metrics m LEFT JOIN silver_invoices i ON true
    """)
