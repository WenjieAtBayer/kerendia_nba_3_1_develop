# Databricks notebook source
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization, step 03_03 (iteration 9): existing-writer alerts and full-universe backtest
# MAGIC
# MAGIC Copy of `03_03_capped_existing_writer_alerts_iter7` (iteration 9, 21 Dec 2026), reading the global plan of `03_02_..._iter9`.
# MAGIC * Cells 1-3: alerts capped at 35 per territory and the alert summary, logic unchanged.
# MAGIC * Cell 4: `call_metric_backtest_existing_writers`, the grid for **all** existing writers in the universe (roster and `NOT_IN_ROSTER`), by PRESCRIBER_CATEGORY x TOTAL_F2F x IN_ROSTER x CALL_FLAG. **Missing doctors (IN_ROSTER 0) are always `Not Called`**; their real call status is kept in `ACTUALLY_CALLED_HCPS`.
# MAGIC * Cell 5: `call_metric_backtest_new_writers_full_universe`, the grid for **all** non-writers in the universe. Roster non-writers keep the plan of run `NW_PLAN_SUFFIX` (Strikers: empty = this run's 04_02 plan, top_pred 45 per territory; the job runs 03_03 after 04_02). A missing non-writer gets 1 call when its predicted NBRx with 1 call (scenario 2) is at least the median across territories of the 11th-pick score, with total non-writer calls at most `NW_CALL_BUDGET` (15,000, highest predictions kept). Missing non-writers are always `Not Called`.
# MAGIC * Units are BH_ID (PROVIDER_ID when a missing HCP has no BH_ID).

# COMMAND ----------

# DBTITLE 1,Settings and backtest helpers
# MAGIC %run "./00_settings"

# COMMAND ----------

# DBTITLE 1,1. Recommended existing writers with actual NBRx and writer flags
check_lrx_table()
from pyspark.sql.window import Window
from pyspark.sql.functions import coalesce
NO_TERR = "NOT_IN_ROSTER"
oo = spark.read.format("delta").load(opt_path("nbrx_results_after_optimization_w_pred_value_only_existing_writers"))
n_all = oo.select("BH_ID").distinct().count()
oo = oo.filter(col("TOTAL_F2F") != 0)
oo = oo.groupBy("BH_ID", "TERR_ID").agg(*[first(c).alias(c) for c in oo.columns if c not in ["BH_ID", "TERR_ID"]])
oo = add_actuals_and_flags(oo.withColumnRenamed("PRED_VALUE", "PREDICTED_NBRX"))
print(f"{n_all:,} HCPs in the optimizer output; {oo.select('BH_ID').distinct().count():,} with at least 1 call")
hist = kerendia_writer_history()

# COMMAND ----------

# DBTITLE 1,2. Cap: top 35 per territory among HCPs with NBRx in the lookback
dbutils.widgets.text("CAP_PER_TERRITORY", "35")
CAP = int(dbutils.widgets.get("CAP_PER_TERRITORY"))
w_terr = Window.partitionBy("TERR_ID").orderBy(col("PREDICTED_NBRX").desc())
capped = (oo.filter(col("ACTUAL_NBRX_LOOKBACK") > 0).withColumn("_RANK", F.rank().over(w_terr))
            .filter(col("_RANK") <= CAP).drop("_RANK"))
keep = ALERT_COLS + ["PRESCRIBER_CATEGORY", "NBA_HCP_FLAG", "ACTUAL_NBRX_LOOKBACK", "ACTUAL_NBRX_PREDICTION",
                     "Existing_Writer", "New_Writer"]
capped = capped.select(*keep)
n = save_delta(capped, "nbrx_results_after_optimization_and_capping_only_existing_writers_capped_35_per_terr")
back = spark.read.format("delta").load(opt_path("nbrx_results_after_optimization_and_capping_only_existing_writers_capped_35_per_terr"))
max_per_terr = back.groupBy("TERR_ID").count().agg(F.max("count")).first()[0] if n else 0
print(f"capped list: {n:,} rows, {back.select('BH_ID').distinct().count():,} HCPs, max {max_per_terr} rows per territory (rank ties can exceed {CAP})")

# COMMAND ----------

# DBTITLE 1,3. Summary: writers, NBRx, reactivated writers, called vs not called
calls = called_hcps_in_prediction_window()
def summary(df, stage):
    d = (df.join(hist.select("PROVIDER_ID", "REACTIVATED_WRITER"), "PROVIDER_ID", "left")
           .join(calls, "BH_ID", "left").fillna({"CALL_FLAG": "Not Called"}))
    return (d.groupBy("CALL_FLAG").agg(
                countDistinct("BH_ID").alias("hcps"),
                countDistinct(when(col("Existing_Writer") == 1, col("BH_ID"))).alias("existing_writers"),
                countDistinct(when(col("New_Writer") == 1, col("BH_ID"))).alias("new_writers"),
                countDistinct(when((col("New_Writer") == 1) & (col("REACTIVATED_WRITER") == 1), col("BH_ID"))).alias("new_writers_reactivated"),
                countDistinct(when((col("New_Writer") == 1) & col("REACTIVATED_WRITER").isNull(), col("BH_ID"))).alias("new_writers_brand_new"),
                F.sum("TOTAL_F2F").alias("recommended_calls"))
              .withColumn("STAGE", lit(stage)).withColumn("COHORT_ID", lit(COHORT)))
summ = summary(oo, "before cap").unionByName(summary(back, f"capped at {CAP} per territory"))
save_delta(summ, "existing_writer_alerts_summary")
display(spark.read.format("delta").load(opt_path("existing_writer_alerts_summary")).orderBy("STAGE", "CALL_FLAG"))

# COMMAND ----------

# DBTITLE 1,4. Existing-writer grid for the whole universe (missing doctors forced Not Called)
# One row per BH_ID (recommended calls = max over its territories; NBRx summed over its PROVIDER_IDs), then grouped by
# PRESCRIBER_CATEGORY x TOTAL_F2F x IN_ROSTER x CALL_FLAG. IN_ROSTER = 1 if any of the doctor's rows is on a roster territory.
# Iteration 9 rule: a doctor missing from the roster (IN_ROSTER 0) is always 'Not Called'; ACTUAL_CALL_FLAG keeps FACT_CALL.
src = spark.read.format("delta").load(opt_path("nbrx_results_after_optimization_w_pred_value_only_existing_writers"))
base = src.groupBy("BH_ID", "TERR_ID").agg(first("PROVIDER_ID").alias("PROVIDER_ID"), first("TOTAL_F2F").alias("TOTAL_F2F"),
                                            first("PRESCRIBER_CATEGORY").alias("PRESCRIBER_CATEGORY"))
hcp = base.groupBy("BH_ID").agg(
    F.max("TOTAL_F2F").alias("TOTAL_F2F"),
    F.max(when(col("TERR_ID") != NO_TERR, 1).otherwise(0)).alias("IN_ROSTER"),
    when(F.max(when(col("PRESCRIBER_CATEGORY") == "High Prescriber", 1).otherwise(0)) == 1, lit("High Prescriber"))
        .otherwise(lit("Medium Prescriber")).alias("PRESCRIBER_CATEGORY"))
prov = (base.select("BH_ID", "PROVIDER_ID").distinct()
        .join(actual_nbrx_windows(), "PROVIDER_ID", "left").fillna(0, subset=["ACTUAL_NBRX_LOOKBACK", "ACTUAL_NBRX_PREDICTION"])
        .join(hist.select("PROVIDER_ID", "REACTIVATED_WRITER"), "PROVIDER_ID", "left").fillna(0, subset=["REACTIVATED_WRITER"]))
per_hcp = (prov.groupBy("BH_ID").agg(F.sum("ACTUAL_NBRX_LOOKBACK").alias("NBRX_LOOKBACK"),
                                     F.sum("ACTUAL_NBRX_PREDICTION").alias("NBRX"),
                                     F.max("REACTIVATED_WRITER").alias("REACTIVATED_WRITER"))
           .join(hcp, "BH_ID", "inner")
           .join(calls.withColumnRenamed("CALL_FLAG", "ACTUAL_CALL_FLAG"), "BH_ID", "left").fillna({"ACTUAL_CALL_FLAG": "Not Called"})
           .withColumn("CALL_FLAG", when(col("IN_ROSTER") == 0, lit("Not Called")).otherwise(col("ACTUAL_CALL_FLAG")))
           .withColumn("Existing_Writer", when((col("NBRX_LOOKBACK") > 0) & (col("NBRX") > 0), 1).otherwise(0))
           .withColumn("New_Writer", when((col("NBRX") > 0) & (col("Existing_Writer") == 0), 1).otherwise(0))
           .withColumn("Predicted_Existing_Writer", when(col("NBRX_LOOKBACK") > 0, 1).otherwise(0))
           .withColumn("Predicted_New_Writer", when(col("NBRX_LOOKBACK") == 0, 1).otherwise(0)))
assert per_hcp.count() == src.select("BH_ID").distinct().count(), "HCPs lost in the per-HCP rollup"
save_delta(per_hcp, "call_metric_backtest_existing_writers_per_hcp")

rate = lambda a, b: F.try_divide(col(a), col(b))
grid_ew = (per_hcp.groupBy("PRESCRIBER_CATEGORY", "TOTAL_F2F", "IN_ROSTER", "CALL_FLAG").agg(
               countDistinct("BH_ID").alias("HCPS"),
               F.sum(when(col("ACTUAL_CALL_FLAG") == "Called", 1).otherwise(0)).alias("ACTUALLY_CALLED_HCPS"),
               F.sum("Predicted_Existing_Writer").alias("PREDICTED_EXISTING_WRITER"),
               F.sum("Existing_Writer").alias("ACTUAL_EXISTING_WRITER"),
               F.sum("Predicted_New_Writer").alias("PREDICTED_NEW_WRITER"),
               F.sum("New_Writer").alias("ACTUAL_NEW_WRITER"),
               F.sum(when(col("NBRX") > 0, 1).otherwise(0)).alias("HCPS_WITH_NBRX"),
               F.sum("NBRX_LOOKBACK").alias("ACTUAL_NBRX_LOOKBACK"),
               F.sum("NBRX").alias("ACTUAL_NBRX"))
           .withColumn("Called", when(col("CALL_FLAG") == "Called", 1).otherwise(0))
           .withColumn("AVG_NBRX", rate("ACTUAL_NBRX", "HCPS"))
           .withColumn("CONVERSION_RATE", rate("HCPS_WITH_NBRX", "HCPS"))
           .withColumn("COHORT_ID", lit(COHORT))
           .orderBy("PRESCRIBER_CATEGORY", "TOTAL_F2F", "IN_ROSTER", "CALL_FLAG"))
save_delta(grid_ew, "call_metric_backtest_existing_writers")
back_ew = spark.read.format("delta").load(opt_path("call_metric_backtest_existing_writers"))
assert back_ew.agg(F.sum("HCPS")).first()[0] == src.select("BH_ID").distinct().count(), "grid HCPs differ from the optimizer output"
assert back_ew.filter((col("IN_ROSTER") == 0) & (col("CALL_FLAG") == "Called")).count() == 0, "a missing doctor is in a Called row"
# Universe check: every existing writer of counterfactuals_w_hcp_value is in the grid (by BH_ID, PROVIDER_ID if unmapped)
bh_map = spark.sql("""SELECT CAST(PROVIDER_ID AS STRING) AS PROVIDER_ID, MIN(BH_ID) AS BH_ID
                      FROM `ph-com-ai-us-prod-catalog-2553213839599380`.kerendia_nba_3.SOURCE_PROVIDER_BHID_NPI_MAPPING
                      GROUP BY CAST(PROVIDER_ID AS STRING)""")
cf_ids = spark.read.format("delta").load(opt_path("counterfactuals_w_hcp_value")).select("PROVIDER_ID", "WRITER_GROUP").distinct()
ew_uni = (cf_ids.filter(col("WRITER_GROUP") == "EXISTING_WRITER").select("PROVIDER_ID")
          .join(bh_map, "PROVIDER_ID", "left").withColumn("BH_ID", coalesce(col("BH_ID"), col("PROVIDER_ID"))))
n_ew_uncovered = ew_uni.join(per_hcp.select("BH_ID"), "BH_ID", "left_anti").count()
print(f"existing writers: universe {ew_uni.count():,} PROVIDER_IDs / {ew_uni.select('BH_ID').distinct().count():,} doctors; "
      f"grid {per_hcp.count():,} doctors; uncovered {n_ew_uncovered:,}")
assert n_ew_uncovered == 0, "an existing writer of the universe is missing from the grid"
display(back_ew)

# COMMAND ----------

# DBTITLE 1,5. Non-writer grid for the whole universe (plan of NW_PLAN_SUFFIX plus missing non-writers)
dbutils.widgets.text("NW_PLAN_SUFFIX", "")     # Strikers: empty = new-writer plan of this run (04_02 in the same OPT_SUFFIX folder)
dbutils.widgets.text("NW_CALL_BUDGET", "15000")
NW_PLAN_SUFFIX = dbutils.widgets.get("NW_PLAN_SUFFIX").strip()
NW_CALL_BUDGET = int(dbutils.widgets.get("NW_CALL_BUDGET").strip())
if NW_PLAN_SUFFIX in ("", OPT_SUFFIX):
    NW_PLAN_SUFFIX, NW_DIR = OPT_SUFFIX, OPT_DIR
else:
    NW_DIR = OPT_DIR.replace(f"_{OPT_SUFFIX}/{COHORT}/", f"_{NW_PLAN_SUFFIX}/{COHORT}/")
print(f"new-writer plan read from {NW_DIR}")
nwo = spark.read.format("delta").load(NW_DIR + "nbrx_results_after_optimization_w_pred_value_only_new_writers")
nw_plan = (nwo.groupBy("BH_ID").agg(F.max("TOTAL_F2F").alias("TOTAL_F2F"))
           .withColumn("IN_ROSTER", lit(1)).withColumn("PREDICTED_NBRX_1_CALL", lit(None).cast("double")))
nw_plan_prov = nwo.select("BH_ID", "PROVIDER_ID").distinct()
plan_calls = int(nwo.agg(F.sum("TOTAL_F2F")).first()[0])
# Cut-off: median over territories of the lowest predicted NBRx among the territory's picks (the 11th pick)
cut = (nwo.filter(col("TOTAL_F2F") > 0).groupBy("TERR_ID").agg(F.min("PRED_VALUE").alias("c"))
       .agg(F.percentile_approx("c", 0.5, 100000)).first()[0])

cf_nw = spark.read.format("delta").load(opt_path("counterfactuals_w_hcp_value")).filter(col("WRITER_GROUP") == "NEW_WRITER")
miss = (cf_nw.select("PROVIDER_ID").distinct().join(nw_plan_prov.select("PROVIDER_ID"), "PROVIDER_ID", "left_anti")
        .join(bh_map, "PROVIDER_ID", "left").withColumn("BH_ID", coalesce(col("BH_ID"), col("PROVIDER_ID"))))
n_miss_prov = miss.count()
n_miss_in_nw_plan = miss.join(nw_plan.select("BH_ID"), "BH_ID").select("PROVIDER_ID").distinct().count()
n_miss_in_ew = miss.join(per_hcp.select("BH_ID"), "BH_ID").select("PROVIDER_ID").distinct().count()
miss = miss.join(nw_plan.select("BH_ID"), "BH_ID", "left_anti").join(per_hcp.select("BH_ID"), "BH_ID", "left_anti")
pred1 = (cf_nw.filter(col("TOTAL_F2F_IN_LAST_1_MONTH") == 1).join(miss, "PROVIDER_ID")
         .groupBy("BH_ID").agg(F.max("PRED_VALUE").alias("PREDICTED_NBRX_1_CALL")))
extra = NW_CALL_BUDGET - plan_calls
w = Window.orderBy(col("PREDICTED_NBRX_1_CALL").desc(), col("BH_ID"))
miss_hcp = (miss.select("BH_ID").distinct().join(pred1, "BH_ID", "left")
            .withColumn("_rk", F.row_number().over(w))
            .withColumn("TOTAL_F2F", when((col("PREDICTED_NBRX_1_CALL") >= lit(cut)) & (col("_rk") <= lit(extra)), 1).otherwise(0))
            .drop("_rk").withColumn("IN_ROSTER", lit(0)))
nw_hcp = nw_plan.unionByName(miss_hcp.select(*nw_plan.columns))
prov_nw = nw_plan_prov.unionByName(miss.select("BH_ID", "PROVIDER_ID")).distinct()
nbrx_nw = (prov_nw.join(actual_nbrx_windows(), "PROVIDER_ID", "left").fillna(0, subset=["ACTUAL_NBRX_PREDICTION"])
           .groupBy("BH_ID").agg(F.sum("ACTUAL_NBRX_PREDICTION").alias("NBRX")))
per_nw = (nw_hcp.join(nbrx_nw, "BH_ID", "left").fillna(0, subset=["NBRX"])
          .join(calls.withColumnRenamed("CALL_FLAG", "ACTUAL_CALL_FLAG"), "BH_ID", "left").fillna({"ACTUAL_CALL_FLAG": "Not Called"})
          .withColumn("CALL_FLAG", when(col("IN_ROSTER") == 0, lit("Not Called")).otherwise(col("ACTUAL_CALL_FLAG")))
          .withColumn("CALL_GROUP", when(col("TOTAL_F2F") > 0, lit("1+")).otherwise(lit("0"))))
save_delta(per_nw, "call_metric_backtest_new_writers_full_universe_per_hcp")
grid_nw = (per_nw.groupBy("CALL_GROUP", "IN_ROSTER", "CALL_FLAG").agg(
               countDistinct("BH_ID").alias("HCPS"),
               F.sum(when(col("ACTUAL_CALL_FLAG") == "Called", 1).otherwise(0)).alias("ACTUALLY_CALLED_HCPS"),
               F.sum("TOTAL_F2F").alias("RECOMMENDED_CALLS"),
               F.sum(when(col("NBRX") > 0, 1).otherwise(0)).alias("HCPS_WROTE"),
               F.sum("NBRX").alias("ACTUAL_NBRX"))
           .withColumn("AVG_NBRX", rate("ACTUAL_NBRX", "HCPS")).withColumn("CONVERSION_RATE", rate("HCPS_WROTE", "HCPS"))
           .withColumn("NW_PLAN_SUFFIX", lit(NW_PLAN_SUFFIX)).withColumn("NW_CUTOFF", lit(float(cut)))
           .withColumn("COHORT_ID", lit(COHORT)).orderBy("CALL_GROUP", "IN_ROSTER", "CALL_FLAG"))
save_delta(grid_nw, "call_metric_backtest_new_writers_full_universe")
back_nw = spark.read.format("delta").load(opt_path("call_metric_backtest_new_writers_full_universe"))
nw_calls = int(back_nw.agg(F.sum("RECOMMENDED_CALLS")).first()[0])
n_nw_uni = cf_nw.select("PROVIDER_ID").distinct().count()
print(f"non-writers: universe {n_nw_uni:,} PROVIDER_IDs; plan {nw_plan.count():,} doctors ({plan_calls:,} calls); missing {n_miss_prov:,} "
      f"PROVIDER_IDs, of which {n_miss_in_nw_plan:,} share a doctor with the plan and {n_miss_in_ew:,} with the existing-writer grid; "
      f"cut-off {cut:.4f}; missing recommended {int(miss_hcp.agg(F.sum('TOTAL_F2F')).first()[0]):,}; non-writer calls {nw_calls:,}")
assert nw_calls <= NW_CALL_BUDGET, "non-writer calls above the budget"
assert back_nw.filter((col("IN_ROSTER") == 0) & (col("CALL_FLAG") == "Called")).count() == 0
n_nw_uncovered = (cf_nw.select("PROVIDER_ID").distinct().join(bh_map, "PROVIDER_ID", "left")
                  .withColumn("BH_ID", coalesce(col("BH_ID"), col("PROVIDER_ID")))
                  .join(per_nw.select("BH_ID").unionByName(per_hcp.select("BH_ID")), "BH_ID", "left_anti").count())
n_total = back_nw.agg(F.sum("HCPS")).first()[0] + back_ew.agg(F.sum("HCPS")).first()[0]
print(f"universe {cf_ids.select('PROVIDER_ID').distinct().count():,} PROVIDER_IDs; grids {n_total:,} doctors "
      f"(existing {back_ew.agg(F.sum('HCPS')).first()[0]:,} + non-writers {back_nw.agg(F.sum('HCPS')).first()[0]:,}); uncovered non-writers {n_nw_uncovered:,}")
assert n_nw_uncovered == 0, "a non-writer of the universe is missing from the grids"
display(back_nw)
