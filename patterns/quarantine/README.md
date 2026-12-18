# Quarantine

Capture the original header in Bronze before deciding whether to accept it. A failed check then leaves an auditable record.

```mermaid
flowchart TD
    A["Bronze invoices"] --> B["Temporary view builds failed_rules"]
    B --> C{"Any failed rules?"}
    C -->|No| D["Auto-cleared invoices in Silver"]
    C -->|Yes| E["Rejected invoices with reasons"]
```

## How it works

The [rule dictionary](../../projects/sources/coupa/src/payables/definitions.py#L7-L16) defines a predicate for each failure reason. `F.when` emits the rule name on failure and `array_compact` removes empty entries. The expectation records quality metrics. The [reject filter](../../projects/sources/coupa/src/payables/definitions.py#L53-L55) and [automatic append flow](../../projects/sources/coupa/src/payables/definitions.py#L67-L74) route the rows.

A missing amount fails `invalid_amount`. The limit comparison defers to that rule when an amount is missing so an incomplete invoice cannot qualify for an over-limit waiver.

[src/payables/definitions.py](../../projects/sources/coupa/src/payables/definitions.py#L39-L50)

```python
@dp.temporary_view()
@dp.expect("valid_invoice", "size(failed_rules) = 0")
def checked_invoices():
    failures = F.array(
        *[
            F.when(~F.expr(required(predicate)), F.lit(name))
            for name, predicate in RULES.items()
        ]
    )
    return spark.readStream.table("bronze_invoices").withColumn(
        "failed_rules", F.array_compact(failures)
    )
```

## In the sample

Invoice 101 clears, 102 has `invalid_amount` and 103 has `over_limit`. Editing a rule does not replay committed rows. The [waiver flow](../waivers/README.md) handles eligible exceptions.

[All patterns](../../README.md#implemented-patterns) · [Run the example](../../QUICKSTART.md)
