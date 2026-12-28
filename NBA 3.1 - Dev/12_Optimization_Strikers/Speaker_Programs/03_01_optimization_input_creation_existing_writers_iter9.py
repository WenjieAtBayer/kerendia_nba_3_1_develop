# Databricks notebook source
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization, step 03_01 (iteration 9): optimization input for all existing writers
# MAGIC
# MAGIC Copy of `03_01_optimization_input_creation_existing_writers_iter7` (no Low group) that also keeps the **existing writers missing from the roster** (iteration 9, 21 Dec 2026).
# MAGIC * **Roster existing writers**: territory, BH_ID and ZIP from `00_territory_alignment`, only roster territories (as in iteration 7).
# MAGIC * **Missing existing writers** (no territory, or territory not on the roster): added with `TERR_ID = NOT_IN_ROSTER`, `SOURCE = NOT_IN_ROSTER`, BH_ID from `SOURCE_PROVIDER_BHID_NPI_MAPPING` (else PROVIDER_ID). Skipped if their BH_ID is already on a roster territory. `MISSING_REASON` = `NO_TERRITORY` or `NOT_IN_ROSTER`.
# MAGIC * **High Prescriber:** the top `TOP_FIXED_EXISTING_WRITERS` rows (5,000) by predicted NBRx with **1 call** (scenario 2), ranked over roster and missing writers together, fixed at 1 call.
# MAGIC * **Medium Prescriber:** everyone else goes to the global optimizer (`03_02_..._iter9`, 0 / 1 / 2 calls).
# MAGIC * Outputs (`OPT_SUFFIX` = `best_v1_iter9a` / `best_v1_iter9b`): `counterfactuals_w_hcp_value_w_geo_only_existing_writers` (roster + missing rows), `existing_writers_missing_from_roster`, `top_5k_hcp_df_only_existing_writers`, `other_counterfactual_hcp_df_only_existing_writers`, `existing_writers_terr_alignment_not_found`, `existing_writers_not_found_in_roster`.

# COMMAND ----------

# DBTITLE 1,Settings
# MAGIC %run "./00_settings"

# COMMAND ----------

# DBTITLE 1,Territory alignment functions
# MAGIC %run "./00_territory_alignment"

# COMMAND ----------

# DBTITLE 1,1. Existing writers with territory, plus the ones missing from the roster
from pyspark.sql.functions import coalesce, when, lit, col, first, countDistinct
CF_COLS = ["PROVIDER_ID", "PRED_VALUE", "HCP_VALUE", "SCENARIO_ID", "TOTAL_F2F_IN_LAST_1_MONTH", "SVC_DT_M",
           "LAST_6_MONTHS_PATIENT_COUNT", "ACTUAL_F2F_IN_LAST_1_MONTH", "ACTUAL_NBRX", "WRITER_GROUP"]
cf = spark.read.format("delta").load(opt_path("counterfactuals_w_hcp_value")).select(*CF_COLS)
existing = cf.filter(col("WRITER_GROUP") == "EXISTING_WRITER")
n_universe = existing.select("PROVIDER_ID").distinct().count()
print(f"existing writers: {n_universe:,} of {cf.select('PROVIDER_ID').distinct().count():,} HCPs")
roster_rows = align_to_territories(existing, "existing_writers")

# Iteration 9: existing writers missing from the roster stay in the plan under TERR_ID NOT_IN_ROSTER
bh_map = spark.sql("""SELECT CAST(PROVIDER_ID AS STRING) AS PROVIDER_ID, MIN(BH_ID) AS BH_ID
                      FROM `ph-com-ai-us-prod-catalog-2553213839599380`.kerendia_nba_3.SOURCE_PROVIDER_BHID_NPI_MAPPING
                      GROUP BY CAST(PROVIDER_ID AS STRING)""")
no_terr = spark.read.format("delta").load(opt_path("existing_writers_terr_alignment_not_found")).select("PROVIDER_ID").distinct()
missing = (existing.select("PROVIDER_ID").distinct()
           .join(roster_rows.select("PROVIDER_ID").distinct(), "PROVIDER_ID", "left_anti")
           .join(bh_map, "PROVIDER_ID", "left")
           .withColumn("BH_ID", coalesce(col("BH_ID"), col("PROVIDER_ID")))
           .join(no_terr.withColumn("_nt", lit(1)), "PROVIDER_ID", "left")
           .withColumn("MISSING_REASON", when(col("_nt") == 1, "NO_TERRITORY").otherwise("NOT_IN_ROSTER")).drop("_nt"))
n_missing = missing.count()
missing = missing.join(roster_rows.select("BH_ID").distinct(), "BH_ID", "left_anti")   # doctor already on a roster territory
print(f"missing existing writers: {n_missing:,}; kept after BH_ID de-dup: {missing.count():,}")
save_delta(missing, "existing_writers_missing_from_roster")
missing_rows = (existing.join(missing.select("PROVIDER_ID", "BH_ID"), "PROVIDER_ID", "inner")
                .withColumn("TERR_ID", lit("NOT_IN_ROSTER")).withColumn("ZIP_CODE", lit(None).cast("string"))
                .withColumn("SOURCE", lit("NOT_IN_ROSTER"))
                .select(*roster_rows.columns))
w_geo = roster_rows.unionByName(missing_rows)
save_delta(w_geo, "counterfactuals_w_hcp_value_w_geo_only_existing_writers")
n_plan = w_geo.select("PROVIDER_ID").distinct().count()
print(f"existing writers in the plan input: {n_plan:,} (roster {roster_rows.select('PROVIDER_ID').distinct().count():,} + missing {missing.count():,})")

# COMMAND ----------

# DBTITLE 1,2. Fixed High (1 call) existing writers, the rest for the optimizer
df = spark.read.format("delta").load(opt_path("counterfactuals_w_hcp_value_w_geo_only_existing_writers"))
keys = ["BH_ID", "TERR_ID", "SCENARIO_ID"]
df = df.groupBy(*keys).agg(*[first(c).alias(c) for c in df.columns if c not in keys])   # 3.0: remove repeated rows

# High Prescriber: the top rows by predicted NBRx with 1 call (scenario 2), roster and missing writers ranked together
top = (df.filter(col("SCENARIO_ID") == 2).orderBy(col("PRED_VALUE").desc(), col("PROVIDER_ID"))
         .limit(TOP_FIXED_EXISTING_WRITERS))
# No Low group: every other existing writer goes to the optimizer
rest = df.join(top.select("PROVIDER_ID").distinct(), on="PROVIDER_ID", how="left_anti")
n_top = save_delta(top, "top_5k_hcp_df_only_existing_writers")
n_rest = save_delta(rest, "other_counterfactual_hcp_df_only_existing_writers")

t = spark.read.format("delta").load(opt_path("top_5k_hcp_df_only_existing_writers"))
r = spark.read.format("delta").load(opt_path("other_counterfactual_hcp_df_only_existing_writers"))
_ids = lambda d: d.select("PROVIDER_ID").distinct()
overlap = _ids(t).join(_ids(r), "PROVIDER_ID").count()
n_lost = _ids(df).join(_ids(t).unionByName(_ids(r)), "PROVIDER_ID", "left_anti").count()
scen_per_hcp = r.groupBy("PROVIDER_ID", "TERR_ID").agg(countDistinct("SCENARIO_ID").alias("n")).agg(F.min("n"), F.max("n")).first()
n_top_missing = t.filter(col("TERR_ID") == "NOT_IN_ROSTER").count()
print(f"fixed high: {n_top:,} rows ({n_top_missing:,} NOT_IN_ROSTER) | optimizer: {r.select('PROVIDER_ID').distinct().count():,} HCPs, "
      f"{n_rest:,} rows, {r.select('TERR_ID').distinct().count():,} territories incl. NOT_IN_ROSTER, "
      f"{r.filter(col('TERR_ID') == 'NOT_IN_ROSTER').select('PROVIDER_ID').distinct().count():,} NOT_IN_ROSTER HCPs | scenarios per HCP x territory {tuple(scen_per_hcp)}")
assert overlap == 0, "an HCP is both fixed and in the optimizer input"
assert n_lost == 0, "an existing writer is neither High nor in the optimizer input"
assert n_top == 0 or t.agg(F.min("TOTAL_F2F_IN_LAST_1_MONTH"), F.max("TOTAL_F2F_IN_LAST_1_MONTH")).first() == (1, 1), "High rows must have 1 call"   # Strikers: High may be empty (TOP_FIXED_EXISTING_WRITERS=0)
N_SCEN = df.select("SCENARIO_ID").distinct().count()   # 3 for F2F (0/1/2 calls)
assert n_rest == 0 or tuple(scen_per_hcp) == (N_SCEN, N_SCEN), f"each HCP x territory in the optimizer input needs its {N_SCEN} scenarios"
# Universe check: every existing writer is in the plan input, or its doctor (BH_ID) is already there via another PROVIDER_ID
uni = existing.select("PROVIDER_ID").distinct().join(bh_map, "PROVIDER_ID", "left").withColumn("BH_ID", coalesce(col("BH_ID"), col("PROVIDER_ID")))
n_uncovered = uni.join(df.select("BH_ID").distinct(), "BH_ID", "left_anti").count()
print(f"universe existing writers {n_universe:,}; plan input PROVIDER_IDs {_ids(df).count():,}, BH_IDs {df.select('BH_ID').distinct().count():,}; uncovered {n_uncovered:,}")
assert n_uncovered == 0, "an existing writer in the universe is not covered by the plan input"
