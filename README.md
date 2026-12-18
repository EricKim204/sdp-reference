# Databricks project structure and pipeline patterns

A reference structure for organising Lakeflow Spark Declarative Pipelines (SDP) in a monorepo. One Databricks Declarative Automation Bundle (DAB) deploys five independently runnable pipelines that share a versioned Python wheel.

> **For illustrative purposes only.** The Coupa example uses synthetic data, simplified schemas and sample business rules. It assumes the data has already landed in Delta tables. It does not connect to Coupa.

## Reference structure

```text
shared/sdp_utils/             Reusable Python helpers and UDFs
pyproject.toml                Wheel version and build configuration
projects/sources/coupa/       One source project
├── databricks.yml            Bundle target, variables and wheel build
├── resources/                One YAML file per pipeline and one for the job
├── src/                     One directory per pipeline
│   ├── suppliers/
│   ├── procurement/
│   ├── payables/
│   ├── finance/
│   └── gold/
└── tests/                   Local tests and SQL exercises
design/                       Table inventory and grouping worksheet
patterns/                     Illustrated implementation guides
```

Use the **repository** to share code across projects. Put resources that release together in one [bundle](projects/sources/coupa/databricks.yml). Split **pipelines** when schedules differ or one feed must continue if another fails. Each pipeline loads its own table definitions and business rules.

## Implemented patterns

Each guide includes a Mermaid diagram, a code excerpt and a worked example.

| Pattern | What it does |
| --- | --- |
| [Shared Python wheel](patterns/shared-wheel/README.md) | Share Python helpers across pipelines and make UDFs available on Spark workers. |
| [Parallel execution](patterns/parallel-execution/README.md) | Run independent sources together and wait for all three before running Finance checks. |
| [AUTO CDC target expectations](patterns/auto-cdc/README.md) | Enforce required fields on the resulting supplier record. |
| [Quarantine](patterns/quarantine/README.md) | Keep rejected invoices and the names of every rule they failed. |
| [Waiver releases](patterns/waivers/README.md) | Append an approved invoice version to Silver and retain the original rejection. |
| [Reconciliation](patterns/reconciliation/README.md) | Block publication when keys, references, row counts or invoice lines fail validation. |
| [Gold aggregation](patterns/gold/README.md) | Use a temporary view for staging and materialise one supplier summary. |
| [SQL consumer view](patterns/consumer-view/README.md) | Calculate average invoice value per currency from total spend and invoice counts. |

[Plan your table groups](design/README.md) · [Run the example](QUICKSTART.md)
