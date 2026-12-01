# Databricks notebook source
# DBTITLE 1,FTP Features — NBA 3.1
# MAGIC %md
# MAGIC ## 19 — Promotional Features: Free Trial Program (FTP)
# MAGIC
# MAGIC Patient copay/voucher redemptions mapped to prescribing HCPs. Includes reversal handling
# MAGIC and a running cumulative total. Uses Variant A (day-level spine).
# MAGIC **Source:** Non-personal skill §10.  
# MAGIC **Output:** 9 columns (1 base × 6 windows + RUNNING_TOTAL + HCP_COHORT_ID + PULL_DT).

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
NPI_BHID_PATH = (
    "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/"
    "kerendia_nba_3_volume/hcp_level_features/query_output/"
    "kerendia_nba_3_0_npi_bhid_mapping.parquet"
)
OUTPUT_PATH = f"{BASE_VOLUME}/notebook_output/kerendia_nba_3_hcp_model_ftp_features.parquet"

# COMMAND ----------

# DBTITLE 1,Load Cohort Dates & NPI-BHID Mapping
cohort_dates = (
    spark.read.option("header", True).option("inferSchema", True).csv(COHORT_PATH)
    .withColumn("LOOKBACK_START_DATE", col("LOOKBACK_START_DATE").cast(DateType()))
    .withColumn("LOOKBACK_END_DATE", col("LOOKBACK_END_DATE").cast(DateType()))
)

npi_bhid = spark.read.parquet(NPI_BHID_PATH)
print(f"Cohort dates: {cohort_dates.count()}, NPI-BHID: {npi_bhid.count()}")

# COMMAND ----------

# DBTITLE 1,Load FTP Data
# NOTE: Skill §10 documents columns as PROVIDER_ID, MONTH_ID, ROW_COUNT.
# Actual view columns are PRSC_NPI, RX_FILL_DT, CLAIM_COUNT_NBR.
ftp_query = """
SELECT PRSC_NPI AS PROVIDER_ID,
       RX_FILL_DT AS MONTH_ID,
       DAY_SUPPLY,
       CLAIM_COUNT_NBR AS ROW_COUNT,
       ORGN_CLM_AUTH_NUM
FROM PHCDW.PHCDW_SANDBOX.VIEW_RB_KERENDIA_VOUCHER_FTP
WHERE USE_SLS = 'Y'
"""

df_raw = Get_Data_Snowflakes(ftp_query, Schema="PHCDW_SANDBOX")
df_raw = (
    df_raw
    .withColumn("MONTH_ID", to_date(col("MONTH_ID"), "MM/dd/yyyy HH:mm:ss"))
    .withColumn("DAY_SUPPLY", col("DAY_SUPPLY").cast("int"))
    .withColumn("ROW_COUNT", col("ROW_COUNT").cast("int"))
)
print(f"Raw FTP data: {df_raw.count()} rows")
df_raw.show(5)

# COMMAND ----------

# DBTITLE 1,Reversal Handling
# Identify net-zero or net-negative claim groups (reversals)
reversal_groups = (
    df_raw.groupBy("ORGN_CLM_AUTH_NUM")
    .agg(F.sum("DAY_SUPPLY").alias("NET_SUPPLY"),
         F.sum("ROW_COUNT").alias("NET_COUNT"))
    .filter((col("NET_SUPPLY") <= 0) | (col("NET_COUNT") == 0))
)

# Anti-join to remove reversed claims
df_clean = df_raw.join(
    reversal_groups.select("ORGN_CLM_AUTH_NUM"),
    on="ORGN_CLM_AUTH_NUM", how="left_anti"
)
print(f"After reversal removal: {df_clean.count()} rows (removed {df_raw.count() - df_clean.count()})")

# COMMAND ----------

# DBTITLE 1,NPI to BHID Resolution & Aggregate
# Rename PROVIDER_ID to NPI_NUMBER for crosswalk join
df_clean = df_clean.withColumnRenamed("PROVIDER_ID", "NPI_NUMBER")
df_clean = df_clean.join(F.broadcast(npi_bhid), on="NPI_NUMBER", how="inner")

# Aggregate: count of valid voucher redemptions per HCP per day
df_agg_base = df_clean.groupBy("BHID", "MONTH_ID").agg(
    F.count(F.lit(1)).alias("TOTAL_RX_FTP")
)
print(f"Base FTP metrics: {df_agg_base.count()} rows")

# COMMAND ----------

# DBTITLE 1,Cross-Join with Cohort Dates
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
).agg(F.sum("TOTAL_RX_FTP").alias("TOTAL_RX_FTP"))

print(f"Aggregated: {df_agg.count()} rows")

# COMMAND ----------

# DBTITLE 1,Step 2 + Step 3 (with RUNNING_TOTAL) + Filter
df_filled = step2_fill_missing_dates(df_agg).fillna(0)

# --- Lag features (rolling windows) ---
last_i_days_list = [30, 60, 90, 120, 150, 180]
df_lag = step3_lag_date(df_filled, "HCP_COHORT_ID", "MONTH_ID", last_i_days_list)

# --- Running total (cumulative sum, computed BEFORE anchor-date filter) ---
window_running = (
    Window.partitionBy("HCP_COHORT_ID")
    .orderBy("MONTH_ID")
    .rowsBetween(Window.unboundedPreceding, Window.currentRow)
)
df_lag = df_lag.withColumn(
    "RUNNING_TOTAL_RX_FTP",
    F.sum("TOTAL_RX_FTP").over(window_running)
)

# Filter to anchor date
df_final = df_lag.filter(col("MONTH_ID") == col("LOOKBACK_END_DATE"))

# Select lag + running total features, rename date to PULL_DT (FTP convention)
lag_cols = [c for c in df_final.columns if "_IN_LAST_" in c or c.startswith("RUNNING_")]
df_final = df_final.select("HCP_COHORT_ID", col("MONTH_ID").alias("PULL_DT"), *lag_cols)

print(f"Final output: {df_final.count()} rows, {len(df_final.columns)} columns")
print(f"Columns: {df_final.columns}")
df_final.show(5, truncate=False)

# COMMAND ----------

# DBTITLE 1,Write Output
df_final.write.format("parquet").mode("overwrite").save(OUTPUT_PATH)
print(f"Written to: {OUTPUT_PATH}")