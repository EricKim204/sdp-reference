-- Read-only Databricks SQL. Set the two text parameters in the SQL editor.
-- Run once per source schema. Include a full reporting cycle in the lookback.
WITH inventory AS (
  SELECT concat_ws('.', table_catalog, table_schema, table_name) AS dataset,
         table_owner AS catalog_owner
  FROM system.information_schema.tables
  WHERE table_catalog = :catalog_name AND table_schema = :schema_name
    AND NOT startswith(table_name, '__materialization_')
    AND NOT startswith(table_name, 'event_log_')
),
edges AS (
  SELECT DISTINCT source_table_full_name AS src, target_table_full_name AS dst
  FROM system.access.table_lineage
  WHERE event_date >= date_sub(current_date(), 90)
    AND source_table_full_name IS NOT NULL
    AND target_table_full_name IS NOT NULL
    AND source_table_full_name <> target_table_full_name
),
neighbours AS (
  SELECT src AS dataset, dst AS consumer, CAST(NULL AS STRING) AS upstream FROM edges
  UNION ALL
  SELECT dst, NULL, src FROM edges
)
SELECT i.dataset, i.catalog_owner,
       concat_ws(' | ', sort_array(collect_set(n.upstream))) AS observed_inputs,
       concat_ws(' | ', sort_array(collect_set(n.consumer))) AS observed_consumers
FROM inventory i LEFT JOIN neighbours n ON i.dataset = n.dataset
GROUP BY i.dataset, i.catalog_owner
ORDER BY i.dataset
