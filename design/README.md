# Group tables by what must finish together

Use [grouping.csv](grouping.csv) as a worked example. All names, owners and deadlines are illustrative. The repo keeps the three source pipelines, the Finance check and Gold publication in one bundle for a single release team. Move Finance into its own bundle if ownership or release approvals diverge. The worksheet also includes potential datasets beyond this sample.

## 1. Start from the outputs

Pick one report or process with an agreed deadline. Ask the consumer what must be complete before they use it. For example, a 09:00 matched invoice report needs the supplier, order and invoice feeds for the same business date. Invoice capture itself may only need the invoice feed.

Run [inventory.sql](inventory.sql) in the Databricks SQL editor with access to the listed system tables. Set catalog_name and schema_name. Export and combine results for each relevant schema. Keep fully qualified names and map each table to its definition in Git. The query lists observed table relationships, including consumers outside the schema. System lineage can lag. Blank inputs mean no observed edges in the selected window. Check the pipeline graph before declaring a table independent. The query excludes generated materialisation and event log names. Check temporary views, raw file inputs, private datasets, infrequent jobs and missing lineage against the code. Confirm the accountable team separately from the catalog owner.

## 2. Mark each dependency

Use one worksheet row per dataset and input. Repeat a dataset for multiple inputs. Add the source extraction schedule, business date, time zone and maximum allowable age when known. Mark unknowns for owner review.

| If the upstream feed is late | Decision |
| --- | --- |
| The output would be incomplete or wrong | Require the same cycle. Group tightly coupled tables with matching schedules and owners, such as order headers and lines. |
| A previous complete snapshot is acceptable | Read the published snapshot within an agreed maximum age. Hold or flag the output when it expires. |
| Only the key is needed during capture | Retain the key. Move the lookup to the downstream step that needs it. |

## 3. Review every dependency crossing a proposed boundary

Give each published table one writer. Keep its Bronze, Silver and reject handling in the same group where practical. For each cross-group read, agree on the published Unity Catalog name, key, cutoff, completeness signal and response to late input. Group related tables together if every update would otherwise wait on another group with the same owner and schedule.

For independent ingestion, schedule producers separately. For a coordinated batch, Lakeflow Jobs can run three pipeline tasks in parallel. Make the finance check depend on all three succeeding. For independent schedules, check the latest complete batch of each feed against the required cutoff. A successful update alone can contain no new data. The example commits metrics and accepted rows together so Gold reads the checked data. In production, also record the input versions and confirm the business date of each feed. Keep the last complete report clearly dated if the check fails.

## 4. Pilot the smallest useful split

Start with invoice headers and lines in a separate development pipeline. Leave the rest together. Use isolated schemas and separate state for the baseline and candidate. Compare identical input snapshots, including a late supplier extract and an incomplete invoice batch. Do not point both pipelines at the same targets or transfer production checkpoints.

| Trial | Expected result |
| --- | --- |
| Normal day | Same keys, row counts, rejected rows and totals by currency as the baseline. |
| Supplier extract late | Invoice ingestion meets its deadline. Matched invoices wait for supplier data. |
| Invoice line batch incomplete | Raw input remains available. No incomplete invoice set reaches finance. |
| Late input arrives | Publication resumes for the correct date with no duplicates. |

Compare repeated cold and warm runs, end-to-end availability and total compute cost. Accept the split if it meets the agreed deadline or isolation goal within budget and preserves correctness. Otherwise keep the simpler layout. Repeat for procurement only if it has an independent requirement.
