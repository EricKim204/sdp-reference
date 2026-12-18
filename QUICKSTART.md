# Run the Coupa example in a sandbox

Use Python 3.12+, uv, Databricks CLI 1.25+ and a serverless workspace. Choose an empty Unity Catalog schema where you can create tables, views and materialized views.

From the repo root, replace the three placeholders and validate the target.

```sh
cd projects/sources/coupa
PROFILE='<your-profile>'
export BUNDLE_VAR_catalog='<catalog>'
export BUNDLE_VAR_schema='<empty-schema>'
databricks bundle validate --strict -t dev --profile "$PROFILE"
```

Run [sample.sql](projects/sources/coupa/sample.sql) **once** in the SQL editor with the same catalog and schema selected. Then deploy and run the job.

```sh
databricks bundle deploy -t dev --profile "$PROFILE"
databricks bundle run publication -t dev --profile "$PROFILE"
```

## Verify the result

Start with [check.sql](projects/sources/coupa/tests/check.sql). For each optional exercise below, run the SQL once, rerun the job and check the result before continuing.

| Step | Expected result | Published AUD |
| --- | --- | ---: |
| Initial run | Invoice 101 clears. Invoices 102 and 103 stay in quarantine. | 50 |
| [1. Approve 103](projects/sources/coupa/tests/01_waiver_and_cdc.sql) | Two identical approvals release one invoice. | 170 |
| [2. Omit a line](projects/sources/coupa/tests/02_incomplete.sql) | **Expected failure.** Finance blocks Gold. [Find invoice 104](projects/sources/coupa/tests/diagnose_lines.sql). | 170 |
| [3. Add the line](projects/sources/coupa/tests/03_complete.sql) | Gold publishes three invoices without a full refresh. | 195 |

This synthetic example allows two unresolved holds. Before production, define feed cutoffs, approval permissions, hold limits and how long to retain streaming state.
