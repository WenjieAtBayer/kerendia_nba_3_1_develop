# Databricks notebook source
# DBTITLE 1,ClickStream Features — NBA 3.1
# MAGIC %md
# MAGIC ## 18 — Promotional Features: ClickStream / CLM
# MAGIC
# MAGIC Duration and intensity of Closed-Loop Marketing content presented to HCPs during sales rep
# MAGIC calls. Two-source join: FACT_CALL (call filter) + ANLT_BASE_FACT_CLKSTRM (usage metrics).
# MAGIC BHID comes from the ClickStream table. Uses Variant A (day-level spine).
# MAGIC **Source:** Personal skill §6.  
# MAGIC **Output:** 26 columns (4 base × 6 windows + 2 metadata).

# COMMAND ----------

# DBTITLE 1,Install Snowflake Connector
# MAGIC %pip install snowflake-connector-python --quiet
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Imports
import pyspark.sql.functions as F
from pyspark.sql.functions import col, when, lit, concat, to_date, upper, row_number
from pyspark.sql import Window
from pyspark.sql.types import DateType

# COMMAND ----------

# DBTITLE 1,Get_Data_Snowflakes
def Get_Data_Snowflakes(query, Schema="PHCDW_CDM",
                        Role="BAY_CPH_CDP_PROD_CR_US_EAST_1_MVXPF_MVXPF"):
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
OUTPUT_PATH = f"{BASE_VOLUME}/notebook_output/kerendia_nba_3_hcp_model_clickstream_features.parquet"

# Will be set after loading cohort dates
LOOKBACK_END_DATE_YYYYMMDD = None

# COMMAND ----------

# DBTITLE 1,Load Cohort Anchor Dates
cohort_dates = (
    spark.read.option("header", True).option("inferSchema", True).csv(COHORT_PATH)
    .withColumn("LOOKBACK_START_DATE", col("LOOKBACK_START_DATE").cast(DateType()))
    .withColumn("LOOKBACK_END_DATE", col("LOOKBACK_END_DATE").cast(DateType()))
)

# Get max lookback end date for ClickStream date_id filter (yyyyMMdd integer)
max_end = cohort_dates.agg(F.max("LOOKBACK_END_DATE")).first()[0]
LOOKBACK_END_DATE_YYYYMMDD = max_end.strftime("%Y%m%d")
print(f"Cohort dates: {cohort_dates.count()} rows, max LOOKBACK_END_DATE: {max_end} ({LOOKBACK_END_DATE_YYYYMMDD})")

# COMMAND ----------

# DBTITLE 1,Load Calls Data (Source 1)
calls_query = """
SELECT DISTINCT BAYER_CUST_ID AS BHID, CALL_ID, A.STAT AS CALL_STATUS
FROM (SELECT * FROM CPH_DB_PROD.MODEL_V2.FACT_CALL) A
LEFT JOIN (SELECT source_cust_id, bayer_cust_id
           FROM CPH_DB_PROD.MODEL_V2.MAP_CUSTOMER_XREF) B
  ON A.SOURCE_CUST_ID = B.SOURCE_CUST_ID
WHERE UPPER(STAT) = 'SUBMITTED_VOD'
  AND UPPER(DETL_PROD) = 'KERENDIA'
  AND BAYER_CUST_ID NOT LIKE '%BHO%'
  AND BAYER_CUST_ID IS NOT NULL
"""

df_calls_raw = Get_Data_Snowflakes(calls_query)
# Drop BHID from calls — BHID comes from ClickStream table
df_calls_raw = df_calls_raw.drop('BHID')
print(f"Calls data: {df_calls_raw.count()} rows (CALL_ID + CALL_STATUS only)")

# COMMAND ----------

# DBTITLE 1,Load ClickStream Data (Source 2)
clickstream_query = f"""
SELECT DISTINCT CALL_ID,
       BAYER_HCP_ID AS BHID,
       DATE_ID,
       USAGE_DUR,
       PRESN_DUR
FROM CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_CLKSTRM
WHERE BAYER_PROD_NM = 'KERENDIA'
  AND date_id <= {LOOKBACK_END_DATE_YYYYMMDD}
"""

df_clickstream = Get_Data_Snowflakes(clickstream_query)
print(f"ClickStream data: {df_clickstream.count()} rows")

# COMMAND ----------

# DBTITLE 1,Deduplicate & Join
# Deduplicate ClickStream: keep highest usage/presn dur per CALL_ID
w = Window.partitionBy('CALL_ID').orderBy(
    col('USAGE_DUR').desc(), col('PRESN_DUR').desc()
)
df_clickstream_dedup = (
    df_clickstream
    .select('*', row_number().over(w).alias('row_number'))
    .filter('row_number = 1')
    .drop('row_number')
)

# Inner join: ClickStream × Calls (drops unmatched ClickStream events by design)
df_joined = df_clickstream_dedup.join(df_calls_raw, on='CALL_ID', how='inner')

# Parse DATE_ID (yyyyMMdd int) to date
df_joined = df_joined.withColumn(
    "MONTH_ID", to_date(col("DATE_ID").cast("string"), "yyyyMMdd")
)

# Filter valid BHID
df_joined = df_joined.filter(
    col("BHID").isNotNull() & ~col("BHID").like("%BHO%")
)

print(f"Joined ClickStream-Calls: {df_joined.count()} rows")

# COMMAND ----------

# DBTITLE 1,Create Metric Features & Aggregate
# Aggregate per BHID × MONTH_ID: 4 duration metrics
df_agg_base = df_joined.groupBy("BHID", "MONTH_ID").agg(
    F.sum("USAGE_DUR").alias("TOTAL_USAGE_DURATION"),
    F.sum("PRESN_DUR").alias("TOTAL_PRESN_DURATION"),
    F.avg("USAGE_DUR").alias("AVG_USAGE_DURATION"),
    F.avg("PRESN_DUR").alias("AVG_PRESN_DURATION")
)
print(f"Base metrics: {df_agg_base.count()} rows")

# COMMAND ----------

# DBTITLE 1,Cross-Join with Cohort Dates & Aggregate
df_cohort = df_agg_base.crossJoin(F.broadcast(cohort_dates))
df_cohort = df_cohort.filter(
    (col("MONTH_ID") >= col("LOOKBACK_START_DATE")) &
    (col("MONTH_ID") <= col("LOOKBACK_END_DATE"))
)
df_cohort = df_cohort.withColumn(
    "HCP_COHORT_ID", concat(col("BHID"), lit("_"), col("COHORT"))
)

df_agg = df_cohort.groupBy(
    "HCP_COHORT_ID", "LOOKBACK_START_DATE", "LOOKBACK_END_DATE", "MONTH_ID"
).agg(
    F.sum("TOTAL_USAGE_DURATION").alias("TOTAL_USAGE_DURATION"),
    F.sum("TOTAL_PRESN_DURATION").alias("TOTAL_PRESN_DURATION"),
    F.avg("AVG_USAGE_DURATION").alias("AVG_USAGE_DURATION"),
    F.avg("AVG_PRESN_DURATION").alias("AVG_PRESN_DURATION"),
)
print(f"Aggregated: {df_agg.count()} rows")

# COMMAND ----------

# DBTITLE 1,Step 2 + Step 3 + Filter + Prefix
df_filled = step2_fill_missing_dates(df_agg).fillna(0)

last_i_days_list = [30, 60, 90, 120, 150, 180]
df_lag = step3_lag_date(df_filled, "HCP_COHORT_ID", "MONTH_ID", last_i_days_list)

df_final = df_lag.filter(col("MONTH_ID") == col("LOOKBACK_END_DATE"))

# Keep lag features, prefix with CLICKSTREAM_
lag_cols = [c for c in df_final.columns if "_IN_LAST_" in c]
df_final = df_final.select(
    "HCP_COHORT_ID",
    col("MONTH_ID").alias("SVC_DT"),
    *[col(c).alias(f"CLICKSTREAM_{c}") for c in lag_cols]
)

print(f"Final output: {df_final.count()} rows, {len(df_final.columns)} columns")
df_final.show(5, truncate=False)

# COMMAND ----------

# DBTITLE 1,Write Output
df_final.write.format("parquet").mode("overwrite").save(OUTPUT_PATH)
print(f"Written to: {OUTPUT_PATH}")