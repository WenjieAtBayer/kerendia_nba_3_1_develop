# Databricks notebook source
# DBTITLE 1,iRep Email Features — NBA 3.1
# MAGIC %md
# MAGIC ## 16 — Promotional Features: iRep Emails
# MAGIC
# MAGIC Rep-triggered approved emails sent to HCPs via Veeva iRep, decomposed by delivery status
# MAGIC and approved document content category. Uses Variant A (day-level spine).
# MAGIC **Source:** Personal skill §5.  
# MAGIC **Output:** 86 columns (14 base × 6 windows + 2 metadata).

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
OUTPUT_PATH = f"{BASE_VOLUME}/notebook_output/kerendia_nba_3_hcp_model_irep_features.parquet"

# COMMAND ----------

# DBTITLE 1,Load Cohort Anchor Dates
cohort_dates = (
    spark.read.option("header", True).option("inferSchema", True).csv(COHORT_PATH)
    .withColumn("LOOKBACK_START_DATE", col("LOOKBACK_START_DATE").cast(DateType()))
    .withColumn("LOOKBACK_END_DATE", col("LOOKBACK_END_DATE").cast(DateType()))
)
print(f"Cohort anchor dates: {cohort_dates.count()} rows")

# COMMAND ----------

# DBTITLE 1,Load iRep Email Data
irep_query = # Update 2025-10-29: New Table & Query received from Data Team. 
df_irep_raw = f'''
                SELECT DISTINCT 
                B.BH_ID AS ACCT_IDNTFR, 
                A.EMAIL_SNT_DATE AS EMAIL_SENT_DT,
                A.CLICKED AS EMAIL_CLCKD_FLG,
                A.OPENED AS EMAIL_OPND_FLG,
                A.STAT AS EMAIL_STATUS, 
                DOC.NM AS APPRVD_DOC_NM
                FROM CPH_DB_PROD.MODEL_V2.FACT_SENT_EMAIL A
                LEFT JOIN CPH_DB_PROD.MODEL_V2.DIM_APPROVED_DOCUMENT DOC
                ON A.APV_EMAIL_TEMPLATE = DOC.APV_DOC_ID
                LEFT OUTER JOIN
                (
                    SELECT * FROM PHCDW.PHCDW_STG.MDM_STG_HCP_XREF
                    WHERE SOURCE_CD IN ('K2_AC2','VAULT_CRM_AC2')
                ) B
                ON A.SOURCE_CUST_ID = B.SOURCE_ID
                LEFT OUTER JOIN
                PHCDW.PHCDW_STG.MDM_STG_HCP_PRFL C
                ON B.BH_ID = C.BH_ID 
                WHERE A.EMAIL_SNT_DATE IS NOT NULL 
                AND UPPER(DOC.NM) LIKE '%KERENDIA%' 
                AND UPPER(EMAIL_STATUS) LIKE 'DELIVERED%'
                AND ACCT_IDNTFR NOT LIKE 'BHO%'
                AND TO_DATE(DATE_TRUNC('MONTH', A.EMAIL_SNT_DATE)) <= TO_DATE('{LOOKBACK_END_DATE}')
'''

df_raw = Get_Data_Snowflakes(irep_query)
df_raw = df_raw.withColumn("MONTH_ID", col("EMAIL_SENT_DT").cast(DateType()))
print(f"Raw iRep data: {df_raw.count()} rows")
df_raw.show(5)

# COMMAND ----------

# DBTITLE 1,Create Binary Flags
# ----- Delivery Status (3 flags) -----
df = df_raw \
    .withColumn("IREP_EMAIL_DELIVERED_FLAG",
        when(col("EMAIL_STATUS") == "Delivered", 1).otherwise(0)) \
    .withColumn("IREP_EMAIL_CLICKED_FLAG",
        when(col("EMAIL_CLCKD_FLG") == 1, 1).otherwise(0)) \
    .withColumn("IREP_EMAIL_OPENED_FLAG",
        when(col("EMAIL_OPND_FLG") == 1, 1).otherwise(0))

# ----- Approved Document Name Categories (11 flags) -----
df = df \
    .withColumn("IREP_APPRVD_DOC_NM_FDA",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia FDA-Approved Announcement",
            "Kerendia FDA-Approved iRep Email Announcement"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_PSP_PRESCRIBING",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia Patient Support Program iRep Email",
            "Kerendia Prescribing Information Email"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_BRANDED_ASSET",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia Branded Asset Share Email"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_NATIONAL_BROADCAST",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia National Broadcast Email"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_KIDNEY",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia CKD Screening iRep Email",
            "Kerendia Kidney Profile iRep Email"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_INVITE",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia Meeting Invite Email",
            "Kerendia Remote Meeting Engage or Zoom Invitation"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_EDUCATION",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia NACE Educational Event iRep Email",
            "Kerendia Virtual Educational Event iRep Email"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_BACC_ACCESS",
        when(col("APPRVD_DOC_NM").isin(
            "BACC - Kerendia - Commercial Access_12.21",
            "BACC - Kerendia - Medicare Access",
            "BACC - Kerendia - Medicare Access_12.21",
            "Kerendia - Commercial Access",
            "Kerendia - Commercial Access Update"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_EXCLUSIVE_BROADCAST",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia Neph Exclusive Broadcast Email 1"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_TRIAL",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia Free Trial Conversion iRep Email"
        ), 1).otherwise(0)) \
    .withColumn("IREP_APPRVD_DOC_NM_MISCELLANEOUS",
        when(col("APPRVD_DOC_NM").isin(
            "Kerendia Speaker Program Thank You iRep Email",
            "MAC-FINE-US-0036-1 Adding Kerendia to Preference List for Epic",
            "MAC-FINE-US-0052-1 iRep Adding Kerendia to Favorite List for Cerner"
        ), 1).otherwise(0))

# TODO: Doc-name classification captures only ~42.5% of APPRVD_DOC_NM volume.
# 49 uncategorized values exist (PP-code prefixed variants, BACC date-stamped
# variants). Domain team should decide on bucket expansion.

print("Flag distribution:")
flag_cols = [c for c in df.columns if c.startswith("IREP_")]
for fc in flag_cols:
    cnt = df.filter(col(fc) == 1).count()
    print(f"  {fc}: {cnt}")

# COMMAND ----------

# DBTITLE 1,Cross-Join with Cohort Dates & Aggregate
feature_cols = [c for c in df.columns if c.startswith("IREP_")]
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