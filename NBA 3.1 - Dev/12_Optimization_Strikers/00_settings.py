# Databricks notebook source
# DBTITLE 1,3.0 Snowflake connection (read only)
# MAGIC %run "/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline/00_Helper_Notebooks/00_connection"

# COMMAND ----------

# DBTITLE 1,3.0 reference file paths (roster, ZIP-territory, specialty; read only)
# MAGIC %run "/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline/00_Helper_Notebooks/00_config"

# COMMAND ----------

# DBTITLE 1,3.1 optimization settings, paths and cohort dates
# Shared by notebooks 03_01-05 of 12_Optimization_Shared (loaded with %run). Notebooks 01-02 have their own settings cell.
import pandas as pd, numpy as np, os, json, time
from pyspark.sql import functions as F
from pyspark.sql.functions import col, lit, when, count, countDistinct, first, regexp_replace

VOL31 = "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/"
DEV   = VOL31 + "hcp_level_model/dev_pipeline/notebook_output/"

dbutils.widgets.text("RUN_NAME", "combined_2026_11_26_full")
dbutils.widgets.text("MODEL_DIR", DEV + "combined_2026_11_26_full/modelling/all_hcps_top1500_from_all_hcps_24_train_months/xgb_tweedie_optuna_v1/")
dbutils.widgets.text("COHORT", "c27")
dbutils.widgets.text("LRX_TABLE", "PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7")   # 3.0 used ..._V6
dbutils.widgets.text("TOP_FIXED_EXISTING_WRITERS", "5000")   # existing writers fixed at 1 call before the optimizer (3.0: 5,000)
dbutils.widgets.text("OPT_SUFFIX", "")   # optional: experiment outputs go to <model>_<suffix>/ instead of <model>/ (e.g. top7k)
dbutils.widgets.dropdown("CHANNEL", "f2f", ["f2f", "speaker", "hq_email"])   # f2f calls | speaker programs | HQ emails

RUN_NAME  = dbutils.widgets.get("RUN_NAME").strip()
MODEL_DIR = dbutils.widgets.get("MODEL_DIR").strip().rstrip("/") + "/"
COHORT    = dbutils.widgets.get("COHORT").strip()
LRX_TABLE = dbutils.widgets.get("LRX_TABLE").strip()
TOP_FIXED_EXISTING_WRITERS = int(dbutils.widgets.get("TOP_FIXED_EXISTING_WRITERS"))
OPT_SUFFIX = dbutils.widgets.get("OPT_SUFFIX").strip()
CHANNEL    = dbutils.widgets.get("CHANNEL")
CH_FOLDER  = {"f2f": "f2f_optimization", "speaker": "speaker_programs_optimization", "hq_email": "hq_email_optimization"}[CHANNEL]
# 3.0 optimizer rules per channel (used by 03_02 / 04_02 when their job settings are left empty).
# NATIONAL: one budget for the whole country, no territory limit (3.0 speaker programs: 20% of the doctors in the optimizer).
CHANNEL_RULES = {
    "f2f":      dict(NATIONAL=False, EW_TERR_LIMIT=40, EW_BUDGET=15000, NW_TERR_LIMIT=6, NW_BUDGET=3000),
    "speaker":  dict(NATIONAL=True,  NATIONAL_SHARE=0.2),
    "hq_email": dict(NATIONAL=False, EW_TERR_LIMIT=40, EW_BUDGET=20000, NW_TERR_LIMIT=9, NW_BUDGET=5000),
}[CHANNEL]
import re
assert COHORT in ("c27", "c28"), "optimization cohorts are c27 / c28"
assert re.fullmatch(r"[A-Z0-9_]+\.[A-Z0-9_]+\.[A-Z0-9_]+", LRX_TABLE), "LRX_TABLE must be DATABASE.SCHEMA.TABLE"
assert re.fullmatch(r"[A-Za-z0-9_]*", OPT_SUFFIX), "OPT_SUFFIX: letters, digits and _ only"

_parts = MODEL_DIR.rstrip("/").split("/")
if _parts[-1] == "model_files":   # iteration 5 layout: .../<sample>/<approach>/round_<X>/model_files/
    MODEL_SAMPLE, MODEL_NAME = _parts[-4], f"{_parts[-3]}_{_parts[-2]}"
else:                             # earlier layout: .../<sample>/<model>/
    MODEL_SAMPLE, MODEL_NAME = _parts[-2], _parts[-1]
SMOKE        = MODEL_SAMPLE.endswith("_smoke")
OPT_DIR      = f"{DEV}{RUN_NAME}/{CH_FOLDER}/{MODEL_SAMPLE}/{MODEL_NAME}{'_' + OPT_SUFFIX if OPT_SUFFIX else ''}/{COHORT}/"
assert OPT_DIR.startswith(VOL31) and "kerendia_nba_3_volume" not in OPT_DIR, "3.1 outputs only"

def opt_path(name):
    return OPT_DIR + name

def save_delta(df, name):
    """Overwrite a Delta output of this cohort / model and return the row count read back."""
    df.write.mode("overwrite").format("delta").option("overwriteSchema", "true").save(opt_path(name))
    n = spark.read.format("delta").load(opt_path(name)).count()
    print(f"saved {n:,} rows: {name}")
    return n

# Cohort dates (replace the 3.0 'I01' row of hcp_model_inference_anchor_dates.csv)
_coh = spark.read.parquet(VOL31 + "cohorts/claims/cohorts.parquet").filter(F.col("cohort_id") == COHORT).first()
LOOKBACK_START_DATE = pd.Timestamp(_coh["lookback_start_date"]).strftime("%Y-%m-%d")
LOOKBACK_END_DATE   = (pd.Timestamp(_coh["lookback_end_date"]) + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d")   # last day of the last data month
_pred = (spark.read.format("delta").load(VOL31 + "notebook_output/target_variable/target_variable")
         .filter(F.col("HCP_COHORT_ID").endswith("_" + COHORT))
         .select(F.to_date("PREDICTION_START_DATE").alias("s"), F.to_date("PREDICTION_END_DATE").alias("e")).distinct().collect())
assert len(_pred) == 1, f"{COHORT}: prediction window is not unique in the target table: {_pred}"
PREDICTION_START_DATE, PREDICTION_END_DATE = _pred[0]["s"].isoformat(), _pred[0]["e"].isoformat()
print(f"cohort {COHORT}: lookback {LOOKBACK_START_DATE} to {LOOKBACK_END_DATE}, prediction {PREDICTION_START_DATE} to {PREDICTION_END_DATE}")
# Backtest actual NBRx and writer flags come from the target variable (same source as step 02), not from LRX_TABLE (V7):
# NBA 3.0 jobs (model sample nba_3_0...) use the NBA 3.0 target variable file, NBA 3.1 jobs the 3.1 target table.
IS_NBA30          = MODEL_SAMPLE.startswith("nba_3_0")
TARGET_PATH_31    = VOL31 + "notebook_output/target_variable/target_variable"
TARGET_PATH_30    = DEV + "combined_2026_12_11_new38_prod/f2f_optimization/nba_3_0/target_variable_nba_3_0.parquet"   # HCP_Target_Variable_NBA_3_0
TARGET_SOURCE     = TARGET_PATH_30 if IS_NBA30 else TARGET_PATH_31
print(f"model {MODEL_SAMPLE}/{MODEL_NAME} (smoke: {SMOKE}) | actual NBRx source {TARGET_SOURCE} | outputs {OPT_DIR}")

def load_target_variable():
    """This cohort's target variable rows: PROVIDER_ID, IS_EXISTING_WRITER (12 lookback months), KERENDIA_NBRX (prediction month)."""
    if IS_NBA30:
        tv = spark.read.parquet(TARGET_PATH_30).filter(F.col("cohort_id") == COHORT)
    else:
        tv = (spark.read.format("delta").load(TARGET_PATH_31)
                .filter(F.col("HCP_COHORT_ID").endswith("_" + COHORT)).filter(F.col("PROVIDER_ID") != "0"))
    return tv.select(F.col("PROVIDER_ID").cast("string").alias("PROVIDER_ID"), "IS_EXISTING_WRITER", "KERENDIA_NBRX",
                     F.to_date("PREDICTION_START_DATE").alias("PS"), F.to_date("PREDICTION_END_DATE").alias("PE"))

def check_lrx_table():
    """Name kept for 03_03 / 04_04. Checks the target variable source: readable, one row per HCP, same prediction window."""
    tv = load_target_variable()
    n, n_ids = tv.count(), tv.select("PROVIDER_ID").distinct().count()
    win = tv.select("PS", "PE").distinct().collect()
    assert n > 0 and n == n_ids, f"target variable {TARGET_SOURCE}: {n:,} rows for {n_ids:,} HCPs in {COHORT}"
    assert len(win) == 1 and (win[0]["PS"].isoformat(), win[0]["PE"].isoformat()) == (PREDICTION_START_DATE, PREDICTION_END_DATE), \
        f"prediction window mismatch {win} vs {PREDICTION_START_DATE}-{PREDICTION_END_DATE}"
    print(f"target variable {TARGET_SOURCE}: {n:,} HCPs in {COHORT}, prediction {PREDICTION_START_DATE} to {PREDICTION_END_DATE}")

# COMMAND ----------

# DBTITLE 1,Backtest helpers: actual NBRx, Kerendia writer history, calls (used by 03_03, 04_03, 04_04)
# Actual NBRx and writer flags: target variable (see actual_nbrx_windows). Writer history and called lists: same Snowflake
# queries as 3.0 03_03 / 04_03 / 04_04, with the cohort's own windows. 3.0 shifted the 'I01' (inference)
# dates one month back in 03_03; c27 / c28 are backtest cohorts, so their lookback and prediction windows are used as they
# are (the same windows as the model's target table).

def actual_nbrx_windows():
    """PROVIDER_ID, ACTUAL_NBRX_LOOKBACK, ACTUAL_NBRX_PREDICTION from the target variable (TARGET_SOURCE; V7 is no longer used).
    ACTUAL_NBRX_LOOKBACK = existing-writer flag (1 / 0, Kerendia NBRx in the 12 lookback months; the target variable has the
    flag, not the count). ACTUAL_NBRX_PREDICTION = KERENDIA_NBRX in the prediction month."""
    tv = load_target_variable()
    return (tv.select("PROVIDER_ID",
                      F.coalesce(col("IS_EXISTING_WRITER").cast("int"), lit(0)).alias("ACTUAL_NBRX_LOOKBACK"),
                      F.coalesce(col("KERENDIA_NBRX"), lit(0)).cast("long").alias("ACTUAL_NBRX_PREDICTION"))
              .filter((col("ACTUAL_NBRX_LOOKBACK") > 0) | (col("ACTUAL_NBRX_PREDICTION") > 0)))


def kerendia_writer_history():
    """PROVIDER_ID with any paid Kerendia claim up to the end of the lookback (REACTIVATED_WRITER = 1).
    3.0 04_04 had the date hard-coded (2025-07-30); here it is the cohort's lookback end."""
    return (Get_Data_Snowflakes(f"""
        SELECT DISTINCT A.PROVIDER_ID, MIN(A.SVC_DT) AS FIRST_KERENDIA_PRESCRIPTION
        FROM (SELECT PROVIDER_ID, NDC_CD, SVC_DT FROM PHCDW.PHCDW_STG_CAR.STG_CAR_IQV_LAAD_FCT_RX WHERE CLAIM_TYPE = 'PD') A
        INNER JOIN PHCDW.PHCDW_STG_CAR.STG_CAR_IQV_LAAD_DIM_PRD C ON A.NDC_CD = C.NDC_CD
        WHERE A.PROVIDER_ID IS NOT NULL AND C.PRODUCT_GROUP = 'KERENDIA' AND A.SVC_DT <= '{LOOKBACK_END_DATE}'
        GROUP BY 1""").withColumn("PROVIDER_ID", col("PROVIDER_ID").cast("string"))
            .withColumn("REACTIVATED_WRITER", lit(1)))


def called_hcps_in_prediction_window():
    """BH_ID that really got the channel's action in the prediction window, flag 'Called' (column name kept from F2F):
    f2f = submitted Kerendia call (3.0 call query); speaker = attended a Kerendia speaker program (3.0 speaker query);
    hq_email = Kerendia HQ email sent (3.0 read PHCDW_CDM.HCP_EMAIL_LIST, no access any more; 3.1 uses the same source as
    the 3.1 HQ email features, ANLT_BASE_FACT_NONPERSONAL_PROMOTIONS, metric SENT). 3.0 speaker / email backtests read the lookback window here;
    3.1 uses the prediction window for all channels, as F2F does."""
    if CHANNEL == "speaker":
        return (Get_Data_Snowflakes(f"""
            SELECT DISTINCT CUST_HCP_ID AS BH_ID
            FROM CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM
            WHERE PROD_BRAND_NM = 'KERENDIA' AND CUST_HCP_ID LIKE '%BH%' AND UPPER(ATND) = 'ATTENDED'
              AND TO_DATE(EVNT_START_DATE) >= '{PREDICTION_START_DATE}' AND TO_DATE(EVNT_START_DATE) <= '{PREDICTION_END_DATE}'""")
                .withColumn("CALL_FLAG", lit("Called")))
    if CHANNEL == "hq_email":
        return (Get_Data_Snowflakes(f"""
            SELECT DISTINCT BAYER_CUST_ID AS BH_ID
            FROM CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_NONPERSONAL_PROMOTIONS
            WHERE UPPER(PROD_BRAND_NM) LIKE '%KERENDIA%' AND UPPER(CHNL_ID) = 'HQ EMAIL' AND UPPER(MTR_NM) = 'SENT'
              AND BAYER_CUST_ID LIKE 'BH%'
              AND TO_DATE(DATE_ID, 'YYYYMMDD') >= '{PREDICTION_START_DATE}' AND TO_DATE(DATE_ID, 'YYYYMMDD') <= '{PREDICTION_END_DATE}'""")
                .withColumn("CALL_FLAG", lit("Called")))
    return (Get_Data_Snowflakes(f"""
        SELECT DISTINCT B.BAYER_CUST_ID AS BH_ID
        FROM (SELECT * FROM CPH_DB_PROD.MODEL_V2.FACT_CALL) A
        LEFT JOIN (SELECT SOURCE_CUST_ID, BAYER_CUST_ID FROM CPH_DB_PROD.MODEL_V2.MAP_CUSTOMER_XREF) B
          ON A.SOURCE_CUST_ID = B.SOURCE_CUST_ID
        WHERE UPPER(STAT) = 'SUBMITTED_VOD' AND UPPER(DETL_PROD) = 'KERENDIA'
          AND BAYER_CUST_ID NOT LIKE '%BHO%' AND BAYER_CUST_ID IS NOT NULL
          AND TO_DATE(A.CALL_DATE) >= '{PREDICTION_START_DATE}' AND TO_DATE(A.CALL_DATE) <= '{PREDICTION_END_DATE}'""")
            .withColumn("CALL_FLAG", lit("Called")))


def add_actuals_and_flags(df):
    """3.0 flags: Existing_Writer = NBRx in lookback and prediction; New_Writer = NBRx in prediction and not Existing_Writer;
    Predicted_Existing_Writer = NBRx in lookback; Predicted_New_Writer = none in lookback."""
    df = (df.join(actual_nbrx_windows(), "PROVIDER_ID", "left")
            .fillna(0, subset=["ACTUAL_NBRX_LOOKBACK", "ACTUAL_NBRX_PREDICTION"]))
    return (df.withColumn("Existing_Writer", when((col("ACTUAL_NBRX_LOOKBACK") > 0) & (col("ACTUAL_NBRX_PREDICTION") > 0), 1).otherwise(0))
              .withColumn("New_Writer", when((col("ACTUAL_NBRX_PREDICTION") > 0) & (col("Existing_Writer") == 0), 1).otherwise(0))
              .withColumn("Predicted_Existing_Writer", when(col("ACTUAL_NBRX_LOOKBACK") > 0, 1).otherwise(0))
              .withColumn("Predicted_New_Writer", when(col("ACTUAL_NBRX_LOOKBACK") == 0, 1).otherwise(0)))


ALERT_COLS = ["PROVIDER_ID", "BH_ID", "PREDICTED_NBRX", "TERR_ID", "ZIP_CODE", "TOTAL_F2F", "SCENARIO_ID", "HCP_VALUE", "DATA_MONTH",
              "LAST_6_MONTHS_PATIENT_COUNT", "SOURCE"]