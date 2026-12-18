# Reconciliation

Finance checks the complete set of accepted invoices before Gold reads it. A missing line can stop publication even when all source pipelines succeed.

```mermaid
flowchart TD
    A["Headers, lines and approvals"] --> C["Calculate control totals"]
    B["Orders and suppliers"] --> C
    C --> D{"All expectations pass?"}
    D -->|Yes| E["Commit checked invoices and totals"]
    E --> F["Gold reads this snapshot"]
    D -->|No| G["Fail Finance and skip Gold"]
```

## How it works

The [query](../../projects/sources/coupa/src/finance/definitions.py#L23-L59) compares each accepted header with its line sum, purchase order and supplier. It also checks uniqueness, approval tickets and row counts. The sample permits up to two unresolved holds.

[`dp.expect_all_or_fail`](../../projects/sources/coupa/src/finance/definitions.py#L6-L20) applies the rules below to the materialized view. The view stores the accepted rows and their control totals together. Gold reads that checked snapshot. Use `SELECT DISTINCT` for the repeated totals, as in [check.sql](../../projects/sources/coupa/tests/check.sql).

[src/finance/definitions.py](../../projects/sources/coupa/src/finance/definitions.py#L8-L18)

```python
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
```

## In the sample

[Invoice 104](../../projects/sources/coupa/tests/02_incomplete.sql) arrives without a line. `complete_lines` fails and Gold stays at AUD 170. A batch-level failure can display any row, so use [diagnose_lines.sql](../../projects/sources/coupa/tests/diagnose_lines.sql) to find the actual invoice. [Adding its line](../../projects/sources/coupa/tests/03_complete.sql) brings the next successful total to AUD 195.

[All patterns](../../README.md#implemented-patterns) · [Run the example](../../QUICKSTART.md)
