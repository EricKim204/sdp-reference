# AUTO CDC target expectations

A change event can omit an unchanged field. Put the supplier name check on the AUTO CDC target so it evaluates the resulting record. The expectation applies during pipeline updates and leaves the physical Delta schema unchanged.

```mermaid
flowchart TD
    A["Supplier event"] --> B["Bronze checks key, operation and version"]
    B --> C{"AUTO CDC operation"}
    C -->|Upsert| D{"Resulting name present?"}
    D -->|Yes| E["Keep latest supplier"]
    D -->|No| F["Fail update"]
    C -->|Delete| G["Remove supplier"]
```

## How it works

`expect_all_or_fail` attaches `name_present` to `silver_suppliers`. The [required helper](../../shared/sdp_utils/quality.py) turns an unknown SQL result into `FALSE`. Trimming the name also rejects whitespace-only values.

The [CDC flow](../../projects/sources/coupa/src/suppliers/definitions.py#L25-L34) orders events by version and keeps the latest row per supplier. With `ignore_null_updates=True`, a NULL field in an update preserves the existing value. A new supplier with no name has no previous value to preserve.

[src/suppliers/definitions.py](../../projects/sources/coupa/src/suppliers/definitions.py#L21-L24)

```python
dp.create_streaming_table(
    name="silver_suppliers",
    expect_all_or_fail={"name_present": required("trim(supplier_name) <> ''")},
)
```

## In the sample

The [change fixture](../../projects/sources/coupa/tests/01_waiver_and_cdc.sql) moves supplier 1 to Melbourne while keeping its name, then deletes supplier 2. These cases exercise updates and deletes. The fixture does not include an invalid insert.

[All patterns](../../README.md#implemented-patterns) · [Run the example](../../QUICKSTART.md)
