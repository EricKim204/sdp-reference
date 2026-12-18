"""Capture invoices independently of the order and supplier pipelines."""

from pyspark import pipelines as dp
from pyspark.sql import functions as F
from sdp_utils.quality import required

RULES = {
    "missing_key": (
        "invoice_id IS NOT NULL AND invoice_version > 0 "
        "AND order_id IS NOT NULL AND supplier_id IS NOT NULL"
    ),
    "invalid_amount": "amount > 0",
    "invalid_currency": "currency RLIKE '^[A-Z]{3}$'",
    "invalid_limit": "approved_limit > 0",
    "over_limit": "coalesce(amount <= approved_limit, true)",
}


@dp.table()
def bronze_invoices():
    return spark.readStream.table("input_invoices").select(
        "invoice_id",
        "invoice_version",
        "order_id",
        "supplier_id",
        "currency",
        "amount",
        "approved_limit",
    )


@dp.table()
def invoice_lines():
    return spark.readStream.table("input_invoice_lines").select(
        "invoice_id", "invoice_version", "line_id", "line_amount"
    )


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


@dp.table()
def rejected_invoices():
    return spark.readStream.table("checked_invoices").where("size(failed_rules) > 0")


dp.create_streaming_table(
    name="silver_invoices",
    expect_all_or_fail={
        "keys": required(RULES["missing_key"]),
        "positive_amount": required(RULES["invalid_amount"]),
    },
)


@dp.append_flow(target="silver_invoices", name="auto_cleared")
def auto_cleared():
    return (
        spark.readStream.table("checked_invoices")
        .where("size(failed_rules) = 0")
        .withColumn("clearance", F.lit("AUTO"))
        .withColumn("approval_ticket", F.lit(None).cast("string"))
    )


@dp.append_flow(target="silver_invoices", name="approved_releases")
def approved_releases():
    # Stream both sides so a different arrival order cannot silently lose a match.
    keys = ["invoice_id", "invoice_version"]
    approvals = (
        spark.readStream.table("input_approvals")
        .where("length(trim(approval_ticket)) > 0")
        .dropDuplicates(keys)
    )
    eligible = spark.readStream.table("rejected_invoices").where(
        "failed_rules = array('over_limit')"
    )
    return (
        eligible.join(approvals, keys, "inner")
        .withColumn("clearance", F.lit("WAIVER"))
        .select(
            "invoice_id",
            "invoice_version",
            "order_id",
            "supplier_id",
            "currency",
            "amount",
            "approved_limit",
            "failed_rules",
            "clearance",
            "approval_ticket",
        )
    )
