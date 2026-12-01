# Databricks notebook source
# DBTITLE 1,HQ Email Features — NBA 3.1
# MAGIC %md
# MAGIC ## 15 — Promotional Features: HQ Emails
# MAGIC
# MAGIC Frequency of HQ-triggered mass email campaigns to HCPs, decomposed by email event type.
# MAGIC Uses Variant A (day-level spine).
# MAGIC **Source:** Non-personal skill §5.  
# MAGIC **Output:** 32 columns (5 base × 6 windows + 2 metadata).

# COMMAND ----------

# DBTITLE 1,Install Snowflake Connector
# MAGIC %pip install snowflake-connector-python --quiet
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Imports
import pyspark.sql.functions as F
from pyspark.sql.functions import col, when, lit, concat, to_date, upper
from pyspark.sql import Window
from pyspark.sql.types import DateType

# COMMAND ----------

# DBTITLE 1,Get_Data_Snowflakes
def Get_Data_Snowflakes(query, Schema="PHCDW_CDM",
                        Role="BAY_CPH_CDP_PROD_CR_US_EAST_1_MVXPF_MVXPF"):
    """Execute a SQL query against Snowflake and return a Spark DataFrame."""
    scope = "US_DSAA_PROD_GROUP_Snowflake_Key_Value_Pair"
    private_key_pem = dbutils.secrets.get(scope, "snowflake-private-key")
    private_key_passphrase = dbutils.secrets.get(scope, "snowflake-private-key-passphrase")
    snowflake_user = dbutils.secrets.get(scope, "snowflake-user")
    snowflake_account = dbutils.secrets.get(scope, "snowflake-account")

    from cryptography.hazmat.primitives import serialization
    p_key = serialization.load_pem_private_key(
        private_key_pem.encode("utf-8"),
        password=private_key_passphrase.encode("utf-8"),
    )
    snowflake_pem_private_key = (
        p_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
        .decode("utf-8")
        .replace("-----BEGIN PRIVATE KEY-----", "")
        .replace("-----END PRIVATE KEY-----", " ")
        .replace("\n", " ")
        .strip()
    )

    sfOptions = {
        "sfURL": "bayer_cphcdp_prod.us-east-1.snowflakecomputing.com:443",
        "sfUser": snowflake_user,
        "pem_private_key": snowflake_pem_private_key,
        "sfRole": Role,
        "sfSchema": Schema,
        "sfDatabase": "PHCDW",
        "sfWarehouse": "PROD_CYRUS_BI_WH",
        "purge": "off",
        "autopushdown": "on",
    }
    return (
        spark.read.format("net.snowflake.spark.snowflake")
        .options(**sfOptions)
        .option("query", query)
        .load()
    )

# COMMAND ----------

# DBTITLE 1,step2_fill_missing_dates + step3_lag_date
def step2_fill_missing_dates(df):
    """Expand each HCP-cohort to one row per day in the lookback window."""
    cohort_ranges_df = (
        df.select("HCP_COHORT_ID", "LOOKBACK_START_DATE", "LOOKBACK_END_DATE")
        .dropDuplicates()
        .withColumn("EXPANDED_DATE",
            F.explode(F.expr("sequence(LOOKBACK_START_DATE, LOOKBACK_END_DATE, interval 1 day)")))
    )
    cohort_dates_df = cohort_ranges_df.withColumnRenamed("EXPANDED_DATE", "MONTH_ID").drop("LOOKBACK_START_DATE")
    df_filled = (
        cohort_dates_df
        .join(df.drop("LOOKBACK_START_DATE", "LOOKBACK_END_DATE"),
              on=["HCP_COHORT_ID", "MONTH_ID"], how="left")
        .orderBy("HCP_COHORT_ID", "MONTH_ID")
    )
    return df_filled


def step3_lag_date(df, key_col, date_col, last_i_days_list):
    """Compute rolling-window sums at daily grain."""
    window_base = Window.partitionBy(key_col).orderBy(date_col)
    features = [col for col in df.columns
                if col not in [key_col, date_col, 'LOOKBACK_END_DATE']]
    last_i_month = [
        F.sum(col).over(window_base.rowsBetween(-i + 1, 0))
         .alias(f"{col}_IN_LAST_{int(i / 30)}_MONTH")
        for i in last_i_days_list for col in features
    ]
    return df.select("*", *last_i_month)

# COMMAND ----------

# DBTITLE 1,Config: Paths
BASE_VOLUME = (
    "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/"
    "kerendia_nba_3_volume/hcp_level_model/dev_folder"
)
COHORT_PATH = f"{BASE_VOLUME}/query_output/promotional_features_hcp_model_cohort_anchor_dates.csv"
OUTPUT_PATH = f"{BASE_VOLUME}/notebook_output/kerendia_nba_3_hcp_model_hq_email_features.parquet"

# COMMAND ----------

# DBTITLE 1,Load Cohort Anchor Dates
cohort_dates = (
    spark.read.option("header", True).option("inferSchema", True).csv(COHORT_PATH)
    .withColumn("LOOKBACK_START_DATE", col("LOOKBACK_START_DATE").cast(DateType()))
    .withColumn("LOOKBACK_END_DATE", col("LOOKBACK_END_DATE").cast(DateType()))
)
print(f"Cohort anchor dates: {cohort_dates.count()} rows")
cohort_dates.show(5)

# COMMAND ----------

# DBTITLE 1,Load HQ Email Data
hq_email_query = """
SELECT BH_ID AS BHID, EVENTDATE, EVENTTYPE
FROM PHCDW.PHCDW_CDM.HCP_EMAIL_LIST
WHERE UPPER(EMAILPRODUCTTYPE) LIKE '%KERENDIA%'
"""

df_raw = Get_Data_Snowflakes(hq_email_query)
df_raw = df_raw.withColumn("MONTH_ID", col("EVENTDATE").cast(DateType()))
print(f"Raw HQ email data: {df_raw.count()} rows")
df_raw.show(5)

# COMMAND ----------

# DBTITLE 1,Create Binary Flags
# 5 email event types
df = df_raw \
    .withColumn("TOTAL_BOUNCE", when(col("EVENTTYPE") == "Bounce", 1).otherwise(0)) \
    .withColumn("TOTAL_CLICK", when(col("EVENTTYPE") == "Click", 1).otherwise(0)) \
    .withColumn("TOTAL_OPEN", when(col("EVENTTYPE") == "Open", 1).otherwise(0)) \
    .withColumn("TOTAL_SENT", when(col("EVENTTYPE") == "Sent", 1).otherwise(0)) \
    .withColumn("TOTAL_UNSUBSCRIBE", when(col("EVENTTYPE") == "Unsubscribe", 1).otherwise(0))

print("Flag distribution:")
for fc in ["TOTAL_BOUNCE", "TOTAL_CLICK", "TOTAL_OPEN", "TOTAL_SENT", "TOTAL_UNSUBSCRIBE"]:
    cnt = df.filter(col(fc) == 1).count()
    print(f"  {fc}: {cnt}")

# COMMAND ----------

# DBTITLE 1,Cross-Join with Cohort Dates & Aggregate
feature_cols = ["TOTAL_BOUNCE", "TOTAL_CLICK", "TOTAL_OPEN", "TOTAL_SENT", "TOTAL_UNSUBSCRIBE"]
df_features = df.select("BHID", "MONTH_ID", *feature_cols)

df_cohort = df_features.crossJoin(F.broadcast(cohort_dates))
df_cohort = df_cohort.filter(
    (col("MONTH_ID") >= col("LOOKBACK_START_DATE")) &
    (col("MONTH_ID") <= col("LOOKBACK_END_DATE"))
)
df_cohort = df_cohort.withColumn(
    "HCP_COHORT_ID", concat(col("BHID"), lit("_"), col("COHORT"))
)

agg_exprs = [F.sum(c).alias(c) for c in feature_cols]
df_agg = df_cohort.groupBy(
    "HCP_COHORT_ID", "LOOKBACK_START_DATE", "LOOKBACK_END_DATE", "MONTH_ID"
).agg(*agg_exprs)

print(f"Aggregated: {df_agg.count()} rows")

# COMMAND ----------

# DBTITLE 1,Step 2 + Step 3 + Filter to Anchor Date
df_filled = step2_fill_missing_dates(df_agg)
df_filled = df_filled.fillna(0)

last_i_days_list = [30, 60, 90, 120, 150, 180]
df_lag = step3_lag_date(df_filled, "HCP_COHORT_ID", "MONTH_ID", last_i_days_list)

df_final = df_lag.filter(col("MONTH_ID") == col("LOOKBACK_END_DATE"))
lag_cols = [c for c in df_final.columns if "_IN_LAST_" in c]
df_final = df_final.select("HCP_COHORT_ID", col("MONTH_ID").alias("SVC_DT"), *lag_cols)

print(f"Final output: {df_final.count()} rows, {len(df_final.columns)} columns")
df_final.show(5, truncate=False)

# COMMAND ----------

# DBTITLE 1,Write Output
df_final.write.format("parquet").mode("overwrite").save(OUTPUT_PATH)
print(f"Written to: {OUTPUT_PATH}")