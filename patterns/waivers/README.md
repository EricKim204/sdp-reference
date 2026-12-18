# Waiver releases

Release a purchase-order limit exception without rebuilding Silver. Keep the original reason and approval ticket so the decision can be audited.

```mermaid
flowchart TD
    A["Rejected invoices"] --> B{"Only over_limit failed?"}
    B -->|No| C["Remain on hold"]
    B -->|Yes| D["Match invoice ID and version"]
    E["Approvals with a ticket"] --> F["Deduplicate by ID and version"]
    F --> D
    D -->|Match| G["Append to Silver with WAIVER"]
```

## How it works

Two append flows write to the same streaming table. The first accepts clean invoices. The [second flow](../../projects/sources/coupa/src/payables/definitions.py#L77-L104) joins two streams so the approval and reject can arrive in either order. Only a reject whose entire rule list equals `['over_limit']` is eligible.

The join assumes one immutable header and one authorised ticket per invoice version. Restrict approval writes and define a retention policy before scaling the example. The join and deduplication keep state without a time limit.

[src/payables/definitions.py](../../projects/sources/coupa/src/payables/definitions.py#L80-L88)

```python
keys = ["invoice_id", "invoice_version"]
approvals = (
    spark.readStream.table("input_approvals")
    .where("length(trim(approval_ticket)) > 0")
    .dropDuplicates(keys)
)
eligible = spark.readStream.table("rejected_invoices").where(
    "failed_rules = array('over_limit')"
)
```

## In the sample

The [approval fixture](../../projects/sources/coupa/tests/01_waiver_and_cdc.sql) submits `BUY-103` twice. Invoice 103 enters Silver once, bringing accepted spend from AUD 50 to AUD 170. Invoice 102 still needs a corrected amount.

[All patterns](../../README.md#implemented-patterns) · [Run the example](../../QUICKSTART.md)
