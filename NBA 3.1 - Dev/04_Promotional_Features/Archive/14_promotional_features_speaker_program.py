# Databricks notebook source
# DBTITLE 1,Speaker Program Features — NBA 3.1
# MAGIC %md
# MAGIC ## 14 — Promotional Features: Speaker Programs
# MAGIC
# MAGIC HCP attendance at Kerendia speaker program events, decomposed by event format, event type,
# MAGIC and topic. Uses Variant A (day-level spine).
# MAGIC **Source:** Non-personal skill §9.  
# MAGIC **Output:** 68 columns (11 base × 6 windows + 2 metadata).

# COMMAND ----------

# DBTITLE 1,Install Snowflake Connector
# MAGIC %pip install snowflake-connector-python --quiet
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Imports
import pyspark.sql.functions as F
from pyspark.sql.functions import col, when, lit, concat, to_date, upper, row_number
from pyspark.sql import Window
from pyspark.sql.types import DateType, FloatType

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
    """Compute rolling-window sums at daily grain. Windows = [30,60,90,120,150,180] days."""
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
OUTPUT_PATH = f"{BASE_VOLUME}/notebook_output/kerendia_nba_3_hcp_model_speaker_program.parquet"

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

# DBTITLE 1,Load Speaker Program Data
speaker_query = """
SELECT BAYER_HCP_ID AS BHID, EVNT_START_DATE AS MONTH_ID,
       EVNT_FMT, EVNT_TYP, EVNT_TPIC_NM, ATND
FROM CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM
WHERE UPPER(ATND) = 'ATTENDED'
  AND UPPER(PROD_BRAND_NM) = 'KERENDIA'
  AND EVNT_START_DATE BETWEEN '2022-03-17' AND '2025-04-16'
"""

df_raw = Get_Data_Snowflakes(speaker_query)
df_raw = df_raw.withColumn("MONTH_ID", col("MONTH_ID").cast(DateType()))
print(f"Raw speaker data: {df_raw.count()} rows")
df_raw.show(5)

# COMMAND ----------

# DBTITLE 1,Create Binary Flags
# ----- Dimension 1: Event Format (4 flags + 1 other) -----
df = df_raw \
    .withColumn("SPKR_EVNT_FMT_F2F",
        when(col("EVNT_FMT") == "Face-to-Face", 1).otherwise(0)) \
    .withColumn("SPKR_EVNT_FMT_REMOTE",
        when(col("EVNT_FMT") == "Remote", 1).otherwise(0)) \
    .withColumn("SPKR_EVNT_FMT_HYBRID",
        when(col("EVNT_FMT") == "Hybrid", 1).otherwise(0)) \
    .withColumn("SPKR_EVNT_FMT_IN_OFFC_MEAL",
        when(col("EVNT_FMT") == "In-Office Meal", 1).otherwise(0)) \
    .withColumn("SPKR_EVNT_FMT_OTHER",
        when(col("EVNT_TPIC_NM").isNull(), 1).otherwise(0))

# ----- Dimension 2: Event Type (2 flags) -----
# CRITICAL: Source data uses Title Case singular "Speaker Program" (93% of records).
# NBA 3.0 used "SPEAKER PROGRAMS" (ALL CAPS) which matched nothing (zero-variance bug).
df = df \
    .withColumn("SPKR_EVNT_TYP_SPKR_PRGM",
        when(col("EVNT_TYP") == "Speaker Program", 1).otherwise(0)) \
    .withColumn("SPKR_EVNT_TYP_NON_SPKR_PRGM",
        when(col("EVNT_TYP") != "Speaker Program", 1).otherwise(0))

# ----- Dimension 3: Event Topic (4 flags) -----
df = df \
    .withColumn("SPKR_TOPIC_CKD",
        when(col("EVNT_TPIC_NM").isin(
            "Recognizing The Gap Diagnosis and Treatment of CKD Associated with T2D PP-KER-US-02241",
            "***Discover More About Kidney and Heart Outcomes with a Treatment for CKD Associated with T2D PP-KER-US-0225-1",
            "Discover More About Kidney and Heart Outcomes with a Treatment for CKD Associated with T2D PP-KER-US-0225-1"
        ), 1).otherwise(0)) \
    .withColumn("SPKR_TOPIC_CVR",
        when(col("EVNT_TPIC_NM").isin(
            "KERENDIA Cardiorenal Connection PP-KER-US-1038-1",
            "KERENDIA Heart of the Matter PP-KER-US-0743-1"
        ), 1).otherwise(0)) \
    .withColumn("SPKR_TOPIC_INTRO",
        when(col("EVNT_TPIC_NM").isin(
            "SHORT Introduction to KERENDIA CONDENSED (PP-FINE-US-0620-2)",
            "Introduction to KERENDIA (PP-FINE-US-0626-4)",
            "KERENDIA Recognizing The Gap PP-KER-US-1039-2",
            "KERENDIA Exploring a Fundamental Pillar PP-KER-US-1455-1",
            "Introduction to KERENDIA (PP-FINE-US-0626-3)",
            "KERENDIA CONDENSED PP-KER-US-1340-1",
            "SHORT Introduction to KERENDIA CONDENSED (PP-FINE-US-0620-1)",
            "Kerendia Case Based Learning Program PP-KER-US-0044-1",
            "***Kerendia Case Based Learning Program PP-KER-US-0044-1",
            "KERENDIA Case Based Learning Program PP-KER-US-1040-1"
        ), 1).otherwise(0)) \
    .withColumn("SPKR_TOPIC_OTHER",
        when(
            col("EVNT_TPIC_NM").isin("Display/Exhibit") | col("EVNT_TPIC_NM").isNull(),
            1
        ).otherwise(0))

# TODO: Topic classification captures only ~50.2% of EVNT_TPIC_NM volume.
# 49 uncategorized values exist (asterisk-prefix variants, new topics like
# Dual Dilemma, HF/LVEF>=40%, Guideline Directed Therapy).
# Domain team should decide on bucket expansion before next iteration.

print("Flag distribution:")
flag_cols = [c for c in df.columns if c.startswith("SPKR_")]
for fc in flag_cols:
    cnt = df.filter(col(fc) == 1).count()
    print(f"  {fc}: {cnt}")

# COMMAND ----------

# DBTITLE 1,Cross-Join with Cohort Dates & Aggregate
feature_cols = [c for c in df.columns if c.startswith("SPKR_")]
df_features = df.select("BHID", "MONTH_ID", *feature_cols)

df_cohort = df_features.crossJoin(F.broadcast(cohort_dates))
df_cohort = df_cohort.filter(
    (col("MONTH_ID") >= col("LOOKBACK_START_DATE")) &
    (col("MONTH_ID") <= col("LOOKBACK_END_DATE"))
)
df_cohort = df_cohort.withColumn(
    "HCP_COHORT_ID", concat(col("BHID"), lit("_"), col("COHORT"))
)

agg_exprs = [F.sum(c).alias(f"TOTAL_{c}") for c in feature_cols]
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