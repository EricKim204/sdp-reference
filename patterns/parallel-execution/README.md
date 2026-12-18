# Parallel execution

Use one deployment bundle when the team releases the resources together. Make execution dependencies explicit in the job so a late supplier feed does not stop invoice capture.

```mermaid
flowchart TD
    A["Suppliers"] --> D{"All three succeeded?"}
    B["Procurement"] --> D
    C["Payables"] --> D
    D -->|Yes| E{"Finance checks pass?"}
    D -->|No| F["Keep previous Gold"]
    E -->|Yes| G["Refresh Gold"]
    E -->|No| F
```

## How it works

The [three source tasks](../../projects/sources/coupa/resources/publication.job.yml#L8-L19) have no dependencies on one another. Each task references a pipeline by its bundle resource key. `depends_on` lists the tasks Finance must wait for. `ALL_SUCCESS` requires each to succeed.

[Gold](../../projects/sources/coupa/resources/publication.job.yml#L29-L35) depends only on Finance. Publishing a Unity Catalog table makes it readable, but does not schedule its producer.

[resources/publication.job.yml](../../projects/sources/coupa/resources/publication.job.yml#L20-L28)

```yaml
- task_key: finance
  depends_on:
    - task_key: suppliers
    - task_key: procurement
    - task_key: payables
  run_if: ALL_SUCCESS
  pipeline_task:
    pipeline_id: ${resources.pipelines.finance.id}
    full_refresh: false
```

## In the sample

If the supplier task fails, Payables can still capture invoices. Finance and Gold wait for a successful run. For a financial close, also verify the business date and expected feeds. A task can succeed with no new data.

Use the [grouping worksheet](../../design/grouping.csv) to identify which outputs can run independently.

[All patterns](../../README.md#implemented-patterns) · [Run the example](../../QUICKSTART.md)
