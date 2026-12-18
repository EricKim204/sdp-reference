from pyspark import pipelines as dp
from pyspark.sql import functions as F


@dp.temporary_view()
def matched_invoices():
    return spark.read.table("reconciliation_gate").where("invoice_id IS NOT NULL")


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
