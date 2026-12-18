from pyspark import pipelines as dp
from pyspark.sql import functions as F
from sdp_utils.currency import normalize_currency
from sdp_utils.quality import required


@dp.table()
def bronze_orders():
    return spark.readStream.table("input_orders").select(
        "order_id", "supplier_id", "currency", "approved_limit"
    )


@dp.table()
@dp.expect_all_or_fail(
    {
        "keys_present": "order_id IS NOT NULL AND supplier_id IS NOT NULL",
        "currency_format": required("currency RLIKE '^[A-Z]{3}$'"),
        "positive_limit": required("approved_limit > 0"),
    }
)
def silver_orders():
    # Use native trim/upper in production. This exercises wheel imports on workers.
    normalize = F.udf(normalize_currency, "string")
    return spark.readStream.table("bronze_orders").withColumn(
        "currency", normalize("currency")
    )
