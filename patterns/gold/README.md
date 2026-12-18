# Gold aggregation

Keep the transformation steps readable without storing every intermediate result. Persist the summary that consumers reuse.

```mermaid
flowchart TD
    A["Checked Finance snapshot"] --> B["Temporary view: matched_invoices"]
    B --> C["Group by supplier and currency"]
    C --> D["Materialized view: supplier_spend"]
```

## How it works

Finance preserves a row of control totals even when there are no accepted invoices. The [temporary view](../../projects/sources/coupa/src/gold/definitions.py#L5-L7) filters out that row using `invoice_id IS NOT NULL`.

The materialized view groups by supplier and currency so amounts in different currencies stay separate. It counts invoices and waivers alongside total spend. The refresh planner can choose an incremental update or a full recomputation.

[src/gold/definitions.py](../../projects/sources/coupa/src/gold/definitions.py#L10-L20)

```python
@dp.materialized_view()
def supplier_spend():
    return (
        spark.read.table("matched_invoices")
        .groupBy("supplier_id", "currency")
        .agg(
            F.count("*").alias("invoice_count"),
            F.sum("amount").alias("total_amount"),
            F.sum(F.expr("int(clearance = 'WAIVER')")).alias("waiver_count"),
        )
    )
```

## In the sample

After the [late line arrives](../../projects/sources/coupa/tests/03_complete.sql), supplier 1 has three accepted invoices totalling AUD 195, including one waiver. The [consumer view](../consumer-view/README.md) uses the counts and totals to calculate an average.

[All patterns](../../README.md#implemented-patterns) · [Run the example](../../QUICKSTART.md)
