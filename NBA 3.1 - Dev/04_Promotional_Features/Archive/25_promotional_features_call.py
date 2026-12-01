# Databricks notebook source
# DBTITLE 1,F2F Call Features — NBA 3.1
# MAGIC %md
# MAGIC ## 25 — Promotional Features: F2F Sales Rep Calls
# MAGIC
# MAGIC Direct sales rep interactions with HCPs for Kerendia, decomposed across channel type,
# MAGIC call type, and call purpose. Includes 20 cross-product features. Uses Variant A (day-level spine).
# MAGIC **Source:** Personal skill §4.  
# MAGIC **Output:** 212 columns (35 base × 6 windows + 2 metadata).

# COMMAND ----------

# DBTITLE 1,Install Snowflake Connector
# MAGIC %pip install snowflake-connector-python --quiet
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Imports
import pyspark.sql.functions as F
from pyspark.sql.functions import col, when, lit, concat, to_date, upper, least
from pyspark.sql import Window
from pyspark.sql.types import DateType, FloatType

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
OUTPUT_PATH = f"{BASE_VOLUME}/notebook_output/kerendia_nba_3_hcp_model_call_features.parquet"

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

# DBTITLE 1,Load Calls Data
calls_query = """
SELECT B.BAYER_CUST_ID AS BHID,
       to_date(A.CALL_DATE) as MONTH_ID,
       CASE WHEN CALL_REC_TYP_NM LIKE '%BPH_Face2Face_SIG%' THEN 'F2F'
            WHEN CALL_REC_TYP_NM LIKE '%BPH_Non_Face2Face%' THEN 'PHONE'
            WHEN UPPER(CALL_REC_TYP_NM) IN ('BPH_GROUP_CALL_SIG','EVENT_VOD') THEN 'GROUP_CALL'
            WHEN CALL_REC_TYP_NM LIKE '%BPH_Remote%' THEN 'REMOTE_CALL'
            ELSE CALL_REC_TYP_NM END AS CHNNL_NM,
       CALL_TYP AS CALL_TYP_CD,
       CALL_DUR AS CALL_DURTN,
       CALL_PURPS AS CALL_PRPSE
FROM CPH_DB_PROD.MODEL_V2.FACT_CALL A
LEFT JOIN CPH_DB_PROD.MODEL_V2.MAP_CUSTOMER_XREF B ON A.SOURCE_CUST_ID = B.SOURCE_CUST_ID
WHERE UPPER(STAT) = 'SUBMITTED_VOD'
  AND UPPER(DETL_PROD) = 'KERENDIA'
  AND BAYER_CUST_ID NOT LIKE '%BHO%'
  AND BAYER_CUST_ID IS NOT NULL
"""

df_raw = Get_Data_Snowflakes(calls_query)
df_raw = df_raw.withColumn("MONTH_ID", col("MONTH_ID").cast(DateType()))
print(f"Raw calls data: {df_raw.count()} rows")
df_raw.show(5)

# COMMAND ----------

# DBTITLE 1,Create Binary Flags
# ----- Dimension 1: Channel Type (4 flags) -----
df = df_raw \
    .withColumn("F2F", when(col("CHNNL_NM") == "F2F", 1).otherwise(0)) \
    .withColumn("PHONE", when(col("CHNNL_NM") == "PHONE", 1).otherwise(0)) \
    .withColumn("GROUP_CALL", when(col("CHNNL_NM") == "GROUP_CALL", 1).otherwise(0)) \
    .withColumn("REMOTE_CALL", when(col("CHNNL_NM") == "REMOTE_CALL", 1).otherwise(0))

# ----- Dimension 2: Call Type (5 flags) -----
df = df \
    .withColumn("DETAIL_ONLY", when(col("CALL_TYP_CD") == "Detail Only", 1).otherwise(0)) \
    .withColumn("DETAIL_WITH_SAMPLE", when(col("CALL_TYP_CD") == "Detail with Sample", 1).otherwise(0)) \
    .withColumn("GROUP_DETAIL", when(col("CALL_TYP_CD") == "Group Detail", 1).otherwise(0)) \
    .withColumn("GROUP_DETAIL_WITH_SAMPLE", when(col("CALL_TYP_CD") == "Group Detail with Sample", 1).otherwise(0)) \
    .withColumn("EVENT_DETAIL", when(col("CALL_TYP_CD") == "Event Detail", 1).otherwise(0))

# ----- Dimension 3: Call Purpose (5 flags) -----
# Note: Source values are exact-case from Veeva
known_purposes = ["Promotional Activity", "Promotional Activity with meal",
                  "Event related Promotional Activity",
                  "Other non-promotional Activity"]
df = df \
    .withColumn("CALL_PURPOSE_PROMOTIONAL_ACTIVITY",
        when(col("CALL_PRPSE") == "Promotional Activity", 1).otherwise(0)) \
    .withColumn("CALL_PURPOSE_PROMOTIONAL_ACTIVITY_WITH_MEAL",
        when(col("CALL_PRPSE") == "Promotional Activity with meal", 1).otherwise(0)) \
    .withColumn("CALL_PURPOSE_EVENT_RELATED_PROMOTIONAL_ACTIVITY",
        when(col("CALL_PRPSE") == "Event related Promotional Activity", 1).otherwise(0)) \
    .withColumn("CALL_PURPOSE_NON_PROMOTIONAL_ACTIVITY",
        when(col("CALL_PRPSE") == "Other non-promotional Activity", 1).otherwise(0)) \
    .withColumn("CALL_PURPOSE_MISCELLANEOUS",
        when(~col("CALL_PRPSE").isin(*known_purposes), 1).otherwise(0))

# ----- Dimension 4: Call Duration -----
# Safe-cast: ~45% empty strings, ~10% null. Must filter empty strings BEFORE casting.
df = df.withColumn("CALL_DURATION",
    when(
        (col("CALL_DURTN").isNotNull()) & (F.trim(col("CALL_DURTN")) != lit("")),
        col("CALL_DURTN").cast(FloatType())
    ).otherwise(lit(0.0))
).withColumn("CALL_DURATION",
    when(col("CALL_DURATION") > 0, col("CALL_DURATION")).otherwise(lit(0.0))
)

print("Base flags created")

# COMMAND ----------

# DBTITLE 1,Cross-Product Features + Aggregate
# Generate cross-product features: channel_type x call_type (4 x 5 = 20)
channel_flags = ["F2F", "PHONE", "GROUP_CALL", "REMOTE_CALL"]
call_type_flags = ["DETAIL_ONLY", "DETAIL_WITH_SAMPLE", "GROUP_DETAIL",
                   "GROUP_DETAIL_WITH_SAMPLE", "EVENT_DETAIL"]

# Batch cross-product via .withColumns() to avoid chained .withColumn() in nested loop
cross_cols = {
    f"{ch}_AND_{ct}": least(col(ch), col(ct))
    for ch in channel_flags for ct in call_type_flags
}
df = df.withColumns(cross_cols)

# All feature columns
purpose_flags = ["CALL_PURPOSE_PROMOTIONAL_ACTIVITY", "CALL_PURPOSE_PROMOTIONAL_ACTIVITY_WITH_MEAL",
                 "CALL_PURPOSE_EVENT_RELATED_PROMOTIONAL_ACTIVITY",
                 "CALL_PURPOSE_NON_PROMOTIONAL_ACTIVITY", "CALL_PURPOSE_MISCELLANEOUS"]
cross_flags = [f"{ch}_AND_{ct}" for ch in channel_flags for ct in call_type_flags]
all_flags = channel_flags + call_type_flags + purpose_flags + ["CALL_DURATION"] + cross_flags

df_features = df.select("BHID", "MONTH_ID", *all_flags)

# Cross-join + aggregate
df_cohort = df_features.crossJoin(F.broadcast(cohort_dates))
df_cohort = df_cohort.filter(
    (col("MONTH_ID") >= col("LOOKBACK_START_DATE")) &
    (col("MONTH_ID") <= col("LOOKBACK_END_DATE"))
)
df_cohort = df_cohort.withColumn(
    "HCP_COHORT_ID", concat(col("BHID"), lit("_"), col("COHORT"))
)

agg_exprs = [F.sum(c).alias(f"TOTAL_{c}") for c in all_flags]
df_agg = df_cohort.groupBy(
    "HCP_COHORT_ID", "LOOKBACK_START_DATE", "LOOKBACK_END_DATE", "MONTH_ID"
).agg(*agg_exprs)

print(f"Aggregated: {df_agg.count()} rows, {len(df_agg.columns)} columns")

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