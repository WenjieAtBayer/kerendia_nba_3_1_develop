# Databricks notebook source
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization, Strikers (CR4/CR5): copy the iteration 10 counterfactuals
# MAGIC
# MAGIC First step of the Strikers job. Copies `counterfactuals_w_hcp_value` (predicted NBRx per HCP x call scenario, not territory dependent) from the iteration 10 folder (`SOURCE_OPT_SUFFIX` = `best_v1_iter10`) into the Strikers `OPT_SUFFIX` folder, so 03_01 / 04_01 read it unchanged and the iteration 10 folder is only read.
# MAGIC * `SMOKE_HCPS` > 0: keeps only that many PROVIDER_IDs (all their scenarios), sampled with a fixed seed, for the smoke run.
# MAGIC * Guard: `OPT_SUFFIX` must start with `strikers`, so no older output folder can be written.

# COMMAND ----------

# DBTITLE 1,Settings
# MAGIC %run "./00_settings"

# COMMAND ----------

# DBTITLE 1,Copy (or smoke-sample) the iteration 10 counterfactuals
from pyspark.sql import functions as F
dbutils.widgets.text("SOURCE_OPT_SUFFIX", "best_v1_iter10")
dbutils.widgets.text("SMOKE_HCPS", "0")
SOURCE_OPT_SUFFIX = dbutils.widgets.get("SOURCE_OPT_SUFFIX").strip()
SMOKE_HCPS = int(dbutils.widgets.get("SMOKE_HCPS").strip() or 0)
assert OPT_SUFFIX.startswith("strikers"), f"Strikers job must write to a strikers* OPT_SUFFIX, got {OPT_SUFFIX!r}"
assert f"_{OPT_SUFFIX}/" in OPT_DIR, OPT_DIR
SRC = OPT_DIR.replace(f"_{OPT_SUFFIX}/", f"_{SOURCE_OPT_SUFFIX}/") + "counterfactuals_w_hcp_value"
assert SRC != opt_path("counterfactuals_w_hcp_value"), "source and target are the same folder"
cf = spark.read.format("delta").load(SRC)
if SMOKE_HCPS > 0:
    # half existing writers, half new writers, fixed seed (hash of PROVIDER_ID)
    ids = cf.select("PROVIDER_ID", "WRITER_GROUP").distinct().withColumn("_h", F.xxhash64(F.col("PROVIDER_ID").cast("string"), F.lit(42)))
    pick = None
    for g in ["EXISTING_WRITER", "NEW_WRITER"]:
        p = ids.filter(F.col("WRITER_GROUP") == g).orderBy("_h").limit(SMOKE_HCPS // 2).select("PROVIDER_ID")
        pick = p if pick is None else pick.unionByName(p)
    cf = cf.join(pick.distinct(), "PROVIDER_ID", "inner")
n = save_delta(cf, "counterfactuals_w_hcp_value")
chk = spark.read.format("delta").load(opt_path("counterfactuals_w_hcp_value"))
print(f"{COHORT}: copied {chk.count():,} rows, {chk.select('PROVIDER_ID').distinct().count():,} HCPs from {SRC}\n -> {opt_path('counterfactuals_w_hcp_value')} (SMOKE_HCPS={SMOKE_HCPS})")
display(chk.groupBy("WRITER_GROUP").agg(F.countDistinct("PROVIDER_ID").alias("hcps"), F.count("*").alias("rows")))
assert chk.count() > 0