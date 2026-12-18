from pyspark import pipelines as dp
from pyspark.sql import functions as F
from sdp_utils.quality import required


@dp.table()
@dp.expect_all_or_fail(
    {
        "key_present": "supplier_id IS NOT NULL",
        "valid_op": required("operation IN ('UPSERT', 'DELETE')"),
        "valid_version": required("event_version > 0"),
    }
)
def bronze_suppliers():
    return spark.readStream.table("input_suppliers").select(
        "supplier_id", "supplier_name", "city", "event_version", "operation"
    )


# Each key/version pair must represent exactly one immutable change.
dp.create_streaming_table(
    name="silver_suppliers",
    expect_all_or_fail={"name_present": required("trim(supplier_name) <> ''")},
)
dp.create_auto_cdc_flow(
    target="silver_suppliers",
    source="bronze_suppliers",
    keys=["supplier_id"],
    sequence_by="event_version",
    ignore_null_updates=True,
    apply_as_deletes=F.expr("operation = 'DELETE'"),
    except_column_list=["operation"],
    stored_as_scd_type=1,
)
