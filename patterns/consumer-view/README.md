# SQL consumer view

When suppliers have different invoice counts, averaging their averages gives each supplier equal weight. Divide the combined spend by the combined invoice count to give each invoice equal weight.

```mermaid
flowchart TD
    A["Supplier totals and counts"] --> B["Group by currency"]
    B --> C["Sum spend"]
    B --> D["Sum invoice counts"]
    C --> E["Divide spend by count"]
    D --> E
    E --> F["View: spend_by_currency"]
```

## How it works

The SQL file sits alongside the [Gold materialized view](../../projects/sources/coupa/src/gold/definitions.py#L10-L20). `CREATE VIEW` publishes a reusable Unity Catalog query without storing another copy of the summary. `try_divide` returns NULL if the invoice count is zero.

[src/gold/spend.sql](../../projects/sources/coupa/src/gold/spend.sql#L1-L6)

```sql
CREATE VIEW spend_by_currency AS
SELECT currency, sum(total_amount) AS total_amount,
       sum(invoice_count) AS invoice_count,
       try_divide(sum(total_amount), sum(invoice_count)) AS average_invoice
FROM supplier_spend
GROUP BY currency;
```

## In the sample

The final run gives AUD 195 ÷ 3 = AUD 65 per invoice.

For a two-supplier illustration, consider one invoice of AUD 100 and nine invoices of AUD 10. Averaging the supplier averages gives AUD 55. The view calculates AUD 190 ÷ 10 = AUD 19.

[All patterns](../../README.md#implemented-patterns) · [Run the example](../../QUICKSTART.md)
