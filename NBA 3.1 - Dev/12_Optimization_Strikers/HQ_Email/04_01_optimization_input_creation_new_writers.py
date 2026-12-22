# Databricks notebook source
# DBTITLE 1,Title
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization, step 04_01: optimization input for new writers (predicted)
# MAGIC
# MAGIC 3.1 version of 3.0 `04_01_optimization_input_creation_new_writers`.
# MAGIC * **New-writer candidates** = HCPs with no Kerendia NBRx in the cohort's 12 lookback months (writer flag from notebook 02; 3.0 called them non-writers and re-queried the V6 Rx table).
# MAGIC * Kept when any of the 3 call scenarios predicts more than `NEW_WRITER_THRESHOLD` NBRx (3.0: 0.01); all 3 scenarios of a kept HCP stay.
# MAGIC * Territory, BH_ID and ZIP from `00_territory_alignment` (same sources and rules as 3.0); only roster territories are kept.
# MAGIC * Outputs (cohort / model folder): `counterfactuals_w_hcp_value_w_geo_only_new_writers`, `new_writers_terr_alignment_not_found`, `new_writers_not_found_in_roster` (3.0 names: `non_writers_...`).

# COMMAND ----------

# DBTITLE 1,Settings
# MAGIC %run "./00_settings"

# COMMAND ----------

# DBTITLE 1,Territory alignment functions
# MAGIC %run "./00_territory_alignment"

# COMMAND ----------

# DBTITLE 1,1. New-writer candidates above the threshold, with territory
dbutils.widgets.text("NEW_WRITER_THRESHOLD", "0.01")
THRESHOLD = float(dbutils.widgets.get("NEW_WRITER_THRESHOLD"))
CF_COLS = ["PROVIDER_ID", "PRED_VALUE", "HCP_VALUE", "SCENARIO_ID", "TOTAL_F2F_IN_LAST_1_MONTH", "SVC_DT_M",
           "LAST_6_MONTHS_PATIENT_COUNT", "ACTUAL_F2F_IN_LAST_1_MONTH", "ACTUAL_NBRX", "WRITER_GROUP"]
cf = spark.read.format("delta").load(opt_path("counterfactuals_w_hcp_value")).select(*CF_COLS)
new = cf.filter(col("WRITER_GROUP") == "NEW_WRITER")
kept = new.filter(col("PRED_VALUE") > THRESHOLD).select("PROVIDER_ID").distinct()
new_kept = new.join(kept, on="PROVIDER_ID", how="inner")
print(f"new-writer candidates: {new.select('PROVIDER_ID').distinct().count():,} HCPs; "
      f"{kept.count():,} with a scenario above {THRESHOLD} NBRx")
w_geo = align_to_territories(new_kept, "new_writers")
n = save_delta(w_geo, "counterfactuals_w_hcp_value_w_geo_only_new_writers")
chk = spark.read.format("delta").load(opt_path("counterfactuals_w_hcp_value_w_geo_only_new_writers"))
bad = chk.filter(col("WRITER_GROUP") != "NEW_WRITER").count()
scen = chk.groupBy("PROVIDER_ID", "TERR_ID").agg(countDistinct("SCENARIO_ID").alias("n")).agg(F.min("n"), F.max("n")).first()
print(f"{n:,} rows, {chk.select('PROVIDER_ID').distinct().count():,} HCPs, {chk.select('TERR_ID').distinct().count():,} territories; scenarios per HCP x territory {tuple(scen)}")
N_SCEN = cf.select("SCENARIO_ID").distinct().count()   # 3 for F2F (0/1/2 calls); 2 speaker programs; 4 HQ emails
assert bad == 0 and (n == 0 or tuple(scen) == (N_SCEN, N_SCEN)), f"only new-writer candidates, {N_SCEN} scenarios each"