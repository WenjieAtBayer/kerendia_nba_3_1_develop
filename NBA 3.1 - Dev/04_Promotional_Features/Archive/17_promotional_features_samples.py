# Databricks notebook source
# DBTITLE 1,Samples Features — NBA 3.1
# MAGIC %md
# MAGIC ## 17 — Promotional Features: Samples
# MAGIC
# MAGIC Frequency, type, and quantity of drug sample distribution to HCPs. Produces **dual** feature
# MAGIC types per dimension: binary flags (event counts) and quantity sums (units distributed).
# MAGIC Uses Variant A (day-level spine).
# MAGIC **Source:** Non-personal skill §8.  
# MAGIC **Output:** 122 columns (20 base × 6 windows + 2 metadata).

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
OUTPUT_PATH = f"{BASE_VOLUME}/notebook_output/kerendia_nba_3_hcp_model_samples_features.parquet"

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

# DBTITLE 1,Load Samples Data
# Source: CPH_DB_PROD — BHID comes directly, no NPI crosswalk needed
samples_query = """
SELECT DISTINCT BHID,
       SMPLE_CALL_DT,
       SMPLE_CALL_DT AS MONTH_ID,
       SMPLE_CALL_NM,
       UPPER(SMPLE_NM) AS UPPER_SMPLE_NM,
       SMPLE_QTY,
       SAMPLE_FLAG
FROM CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_KERENDIA_SAMPLES_SHIPPED_DROPPED_KER
"""

df_raw = Get_Data_Snowflakes(samples_query)
df_raw = df_raw.withColumn("MONTH_ID", col("MONTH_ID").cast(DateType()))
print(f"Raw samples data: {df_raw.count()} rows")
df_raw.show(5)

# COMMAND ----------

# DBTITLE 1,Create Dual Features: Binary Flags + Quantity Sums
# --- Shortname map: UPPER(SMPLE_NM) -> shortname (KERENDIA prefix retained) ---
sample_name_map = {
    "KERENDIA 20MG":                    "KERENDIA_20MG",
    "KERENDIA 10MG":                    "KERENDIA_10MG",
    "KERENDIA 10MG BRC":                "KERENDIA_10MG_BRC",
    "KERENDIA 20MG BRC":                "KERENDIA_20MG_BRC",
    "KERENDIA 40MG BRC":                "KERENDIA_40MG_BRC",
    "KERENDIA SAMPLING KIT BRC":        "KERENDIA_SAMPLING_KIT_BRC",
    "KERENDIA SAMPLE HOUSING BOX BRC":  "KERENDIA_SAMPLE_HOUSING_BOX_BRC",
}

EXCLUDED = "KERENDIA PATIENT BROCHURES BRC"
not_brochure = col("UPPER_SMPLE_NM") != EXCLUDED

# Build all feature columns in a single dict, then apply with .withColumns()
# to avoid chained .withColumn() in loops (RecursionError risk on Spark Connect).
new_cols = {}

# --- Per sample name: dual FLAG + QTY ---
for smple_nm, shortname in sample_name_map.items():
    matches = (col("UPPER_SMPLE_NM") == smple_nm) & not_brochure
    new_cols[f"SAMPLE_FLAG_{shortname}"] = when(matches, lit(1)).otherwise(lit(0))
    new_cols[f"SAMPLE_QTY_{shortname}"] = when(matches, col("SMPLE_QTY")).otherwise(lit(0))

# --- Delivery status: dual FLAG + QTY ---
for status in ["DROPPED", "SHIPPED"]:
    matches = (col("SAMPLE_FLAG") == status) & not_brochure
    new_cols[f"SAMPLE_FLAG_{status}"] = when(matches, lit(1)).otherwise(lit(0))
    new_cols[f"SAMPLE_QTY_{status}"] = when(matches, col("SMPLE_QTY")).otherwise(lit(0))

# --- Overall: dual FLAG + QTY ---
new_cols["SAMPLE_FLAG_OVERALL"] = when(not_brochure, lit(1)).otherwise(lit(0))
new_cols["SAMPLE_QTY_OVERALL"] = when(not_brochure, col("SMPLE_QTY")).otherwise(lit(0))

df = df_raw.withColumns(new_cols)

# Collect all feature column names (20 total: 7+7+2+2+1+1)
feature_cols = [c for c in df.columns
                if c.startswith("SAMPLE_FLAG_") or c.startswith("SAMPLE_QTY_")]
print(f"{len(feature_cols)} base features created:")
for fc in sorted(feature_cols):
    cnt = df.filter(col(fc) > 0).count()
    print(f"  {fc}: {cnt} non-zero rows")

# COMMAND ----------

# DBTITLE 1,Cross-Join with Cohort Dates & Aggregate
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