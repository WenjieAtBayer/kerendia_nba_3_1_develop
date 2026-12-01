# Databricks notebook source
# DBTITLE 1,Digital Engagement Features — NBA 3.1
# MAGIC %md
# MAGIC ## 24 — Features: Digital Engagement (MMX)
# MAGIC
# MAGIC Multi-channel digital engagement via triple pivot (Channel, SRC_SYS_CD, TACTIC_NAME).
# MAGIC Uses `sfOptionscdpread` connection (not Get_Data_Snowflakes). Output at NPI grain, Delta format.
# MAGIC **Source:** Non-personal skill §4 (Variant B — month-level spine).  
# MAGIC **Output:** ~665 columns after zero-variance drop.

# COMMAND ----------

# DBTITLE 1,Install Snowflake Connector
# MAGIC %pip install snowflake-connector-python --quiet
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Imports
import pyspark.sql.functions as F
from pyspark.sql.functions import col, when, lit, upper
from pyspark.sql import Window
from pyspark.sql.types import DateType
import re

# COMMAND ----------

# DBTITLE 1,Snowflake Auth + sfOptionscdpread
# Auth setup for sfOptionscdpread (different warehouse/schema from standard Get_Data_Snowflakes)
scope = "US_DSAA_PROD_GROUP_Snowflake_Key_Value_Pair"
private_key_pem = dbutils.secrets.get(scope, "snowflake-private-key")
private_key_passphrase = dbutils.secrets.get(scope, "snowflake-private-key-passphrase")
snowflake_user = dbutils.secrets.get(scope, "snowflake-user")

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

sfOptionscdpread = {
    "sfURL": "bayer_cphcdp_prod.us-east-1.snowflakecomputing.com:443",
    "sfUser": snowflake_user,
    "pem_private_key": snowflake_pem_private_key,
    "sfRole": "BAY_CPH_CDP_PROD_CR_US_EAST_1_MVXPF_MVXPF",
    "sfSchema": "PHCDW_DSAA",
    "sfDatabase": "PHCDW",
    "sfWarehouse": "PROD_DATA_SCIENCE_CYRUS_WH",
    "purge": "off",
    "autopushdown": "on",
    "sfTracing": "on"
}
SNOWFLAKE_SOURCE_NAME = "net.snowflake.spark.snowflake"
print("Snowflake connection configured (sfOptionscdpread)")

# COMMAND ----------

# DBTITLE 1,Helper Functions
def sanitize(name):
    """Sanitize column names: replace special chars for Spark compatibility."""
    name = name.replace("+", "_AND_").replace("/", "_OR_")
    name = re.sub(r'[^A-Za-z0-9_]', '_', name)
    return re.sub(r'_+', '_', name).strip('_').upper()


def step2_fill_missing(df, key_col="NPI_NUMBER", date_col="SVC_DT_M"):
    """Creates a dense monthly spine per HCP."""
    # Cast to date to ensure sequence() gets DATE type (not TIMESTAMP from Snowflake)
    date_range = df.select(
        F.min(F.col(date_col).cast("date")),
        F.max(F.col(date_col).cast("date"))
    ).first()
    all_months = spark.range(1).select(
        F.explode(F.expr(f"sequence(CAST('{date_range[0]}' AS DATE), CAST('{date_range[1]}' AS DATE), interval 1 month)")).alias(date_col)
    )
    distinct_keys = df.select(key_col).distinct()
    spine = distinct_keys.crossJoin(all_months)
    return spine.join(df, on=[key_col, date_col], how="left").fillna(0)


def step3_lag(df, key_col, date_col, last_i_month_list=[1, 3, 6]):
    """Compute rolling-window sums at monthly grain."""
    window_base = Window.partitionBy(key_col).orderBy(date_col)
    features = [c for c in df.columns if c not in [key_col, date_col]]
    lag_cols = [
        F.sum(c).over(window_base.rowsBetween(-i + 1, 0))
         .alias(f"{c}_IN_LAST_{i}_MONTH")
        for i in last_i_month_list for c in features
    ]
    return df.select("*", *lag_cols)

# COMMAND ----------

# DBTITLE 1,Config: Paths
BASE_VOLUME = (
    "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/"
    "kerendia_nba_3_volume/hcp_level_model/dev_folder"
)
COHORT_PATH = f"{BASE_VOLUME}/query_output/promotional_features_hcp_model_cohort_anchor_dates.csv"
OUTPUT_PATH = f"{BASE_VOLUME}/notebook_output/kerendia_nba_3_0_hcp_model_paid_search_features.parquet"

# COMMAND ----------

# DBTITLE 1,Load Cohort Dates (for digital_start filter)
cohort_dates = (
    spark.read.option("header", True).option("inferSchema", True).csv(COHORT_PATH)
    .withColumn("LOOKBACK_START_DATE", col("LOOKBACK_START_DATE").cast(DateType()))
    .withColumn("LOOKBACK_END_DATE", col("LOOKBACK_END_DATE").cast(DateType()))
)

digital_start = cohort_dates.agg(F.min("LOOKBACK_START_DATE")).first()[0]
print(f"Digital start date: {digital_start}")

# COMMAND ----------

# DBTITLE 1,Load Digital/MMX Data
digital_query = f"""
SELECT NPI_NUMBER, SVC_DT_M,
       UPPER(CHANNEL) AS CHANNEL,
       UPPER(SRC_SYS_CD) AS SRC_SYS_CD,
       TACTIC_NAME,
       SUM(DEEP_ENGAGEMENT)  AS DEEP_ENGAGEMENT,
       SUM(LIGHT_ENGAGEMENT) AS LIGHT_ENGAGEMENT,
       SUM(TOTAL_ENGAGEMENT) AS TOTAL_ENGAGEMENT,
       SUM(EXPOSURE)         AS EXPOSURE
FROM (
    SELECT NPI_NUM AS NPI_NUMBER,
           DATE_ACT,
           DATE_TRUNC('MONTH', DATE_ACT) AS SVC_DT_M,
           CHANNEL, SRC_SYS_CD, TACTIC_NAME, BRND_NM,
           DEEP_ENGAGEMENT, LIGHT_ENGAGEMENT, TOTAL_ENGAGEMENT, EXPOSURE
    FROM PHCDW.PHCDW_CDM.MMX_FNL_COMBINED_AGGR_TAB
    WHERE UPPER(BRND_NM) = 'KERENDIA'
      AND NPI_NUM IS NOT NULL
      AND DATE_TRUNC('MONTH', DATE_ACT) >= '{digital_start}'
)
GROUP BY NPI_NUMBER, SVC_DT_M, CHANNEL, SRC_SYS_CD, TACTIC_NAME
ORDER BY NPI_NUMBER, SVC_DT_M DESC, CHANNEL, SRC_SYS_CD, TACTIC_NAME
"""

df_raw = (
    spark.read.format(SNOWFLAKE_SOURCE_NAME)
    .options(**sfOptionscdpread)
    .option("query", digital_query)
    .load()
)
df_raw = df_raw.withColumn("SVC_DT_M", col("SVC_DT_M").cast(DateType()))
print(f"Raw digital data: {df_raw.count()} rows")
df_raw.show(5)

# COMMAND ----------

# DBTITLE 1,Triple Pivot: Channel, SRC_SYS_CD, TACTIC_NAME
metrics = ["DEEP_ENGAGEMENT", "LIGHT_ENGAGEMENT", "TOTAL_ENGAGEMENT", "EXPOSURE"]

def prefix_pivot_cols(df, prefix, key_cols=("NPI_NUMBER", "SVC_DT_M")):
    """Prefix all non-key columns to avoid name collisions across pivots."""
    for c in df.columns:
        if c not in key_cols:
            df = df.withColumnRenamed(c, f"{prefix}_{c}")
    return df

# ----- Pivot 1: By CHANNEL -----
channels = [row.CHANNEL for row in df_raw.select("CHANNEL").distinct().collect() if row.CHANNEL is not None]
pivot1 = df_raw.groupBy("NPI_NUMBER", "SVC_DT_M").pivot("CHANNEL", channels).agg(
    *[F.sum(m).alias(m) for m in metrics]
)
pivot1 = prefix_pivot_cols(pivot1, "CH")

# ----- Pivot 2: By SRC_SYS_CD -----
src_systems = [row.SRC_SYS_CD for row in df_raw.select("SRC_SYS_CD").distinct().collect() if row.SRC_SYS_CD is not None]
pivot2 = df_raw.groupBy("NPI_NUMBER", "SVC_DT_M").pivot("SRC_SYS_CD", src_systems).agg(
    *[F.sum(m).alias(m) for m in metrics]
)
pivot2 = prefix_pivot_cols(pivot2, "SRC")

# ----- Pivot 3: By TACTIC_NAME -----
tactics = [row.TACTIC_NAME for row in df_raw.select("TACTIC_NAME").distinct().collect() if row.TACTIC_NAME is not None]
pivot3 = df_raw.groupBy("NPI_NUMBER", "SVC_DT_M").pivot("TACTIC_NAME", tactics).agg(
    *[F.sum(m).alias(m) for m in metrics]
)
pivot3 = prefix_pivot_cols(pivot3, "TAC")

# Join all three pivots — columns are now uniquely prefixed, no ambiguity
df_pivoted = pivot1.join(pivot2, on=["NPI_NUMBER", "SVC_DT_M"], how="outer") \
                   .join(pivot3, on=["NPI_NUMBER", "SVC_DT_M"], how="outer")

print(f"After triple pivot: {len(df_pivoted.columns)} columns")

# COMMAND ----------

# DBTITLE 1,Sanitize Column Names
# Sanitize all feature column names
new_cols = []
for c in df_pivoted.columns:
    if c in ["NPI_NUMBER", "SVC_DT_M"]:
        new_cols.append(col(c))
    else:
        new_cols.append(col(f"`{c}`").alias(sanitize(c)))

df_sanitized = df_pivoted.select(*new_cols)

# Drop any duplicate column names (can happen with sanitization collisions)
df_sanitized = df_sanitized.toDF(*[c if df_sanitized.columns.count(c) == 1
    else f"{c}_{i}" for i, c in enumerate(df_sanitized.columns)])

print(f"After sanitization: {len(df_sanitized.columns)} columns")

# COMMAND ----------

# DBTITLE 1,Step 2 + Step 3 (Monthly Spine)
df_filled = step2_fill_missing(df_sanitized, key_col="NPI_NUMBER", date_col="SVC_DT_M")
print(f"After fill missing months: {df_filled.count()} rows")

df_lag = step3_lag(df_filled, key_col="NPI_NUMBER", date_col="SVC_DT_M",
                   last_i_month_list=[1, 3, 6])
print(f"After lag features: {len(df_lag.columns)} columns")

# COMMAND ----------

# DBTITLE 1,Drop Zero-Variance & Prefix with DIGITAL_
# Keep only lag features (drop raw base columns)
lag_cols = [c for c in df_lag.columns if "_IN_LAST_" in c]
df_final = df_lag.select("NPI_NUMBER", "SVC_DT_M", *lag_cols)

# Drop zero-variance columns
from functools import reduce
stats = df_final.select(
    *[F.stddev(c).alias(c) for c in lag_cols]
).first()
keep = [c for c, v in zip(lag_cols, stats) if v is not None and v > 0]
df_final = df_final.select("NPI_NUMBER", "SVC_DT_M", *keep)

# Prefix all feature columns with DIGITAL_ — batch rename via .toDF() to avoid
# RecursionError from chained .withColumnRenamed() on 665+ columns
new_names = [c if c in ("NPI_NUMBER", "SVC_DT_M") else f"DIGITAL_{c}"
             for c in df_final.columns]
df_final = df_final.toDF(*new_names)

print(f"Final output: {df_final.count()} rows, {len(df_final.columns)} columns")
df_final.show(5, truncate=False)

# COMMAND ----------

# DBTITLE 1,Write Output (Parquet)
# Write as Parquet (not Delta) — path already has existing Parquet data from NBA 3.0.
# Delta write fails with DELTA_MISSING_TRANSACTION_LOG because no _delta_log exists.
# Parquet is also consistent with all 8 other promotional feature notebooks.
df_final.write.format("parquet").mode("overwrite").save(OUTPUT_PATH)
print(f"Written to: {OUTPUT_PATH}")