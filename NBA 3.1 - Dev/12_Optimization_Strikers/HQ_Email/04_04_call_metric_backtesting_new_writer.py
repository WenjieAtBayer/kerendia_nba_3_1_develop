# Databricks notebook source
# DBTITLE 1,Title
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization, step 04_04: call backtest for new writers
# MAGIC
# MAGIC 3.1 version of 3.0 `04_04_call_metric_backtesting_new_writer`. Same method as 3.0:
# MAGIC * New-writer HCPs with at least 1 recommended call (from 04_03).
# MAGIC * Were they actually called in the prediction window (call data)? Did they write Kerendia (Kerendia NBRx in the prediction month from the **target variable**, `00_settings` `actual_nbrx_windows`; since 18 Dec 2026, before: V7 Rx table; 3.0: V6)?
# MAGIC * Predicted / actual new, reactivated (wrote Kerendia before) and brand-new writers, and conversion rates, for called vs not called HCPs.
# MAGIC
# MAGIC Changes: the cohort's own windows; the reactivated-writer date is the cohort's lookback end (3.0: hard-coded 2025-07-30); the extra Snowflake BH_ID mapping join is dropped (the 3.1 results already carry PROVIDER_ID and BH_ID); the grid is saved as `call_metric_backtest_new_writers`.

# COMMAND ----------

# DBTITLE 1,Settings and backtest helpers
# MAGIC %run "./00_settings"

# COMMAND ----------

# DBTITLE 1,1. New writers with calls: actual calls, NBRx and writer types
check_lrx_table()
oo = (spark.read.format("delta").load(opt_path("nbrx_results_after_optimization_w_pred_value_only_new_writers_without_capping"))
      .filter(col("TOTAL_F2F") != 0)
      .drop("ACTUAL_NBRX_LOOKBACK", "ACTUAL_NBRX_PREDICTION", "Existing_Writer", "New_Writer", "Predicted_Existing_Writer", "Predicted_New_Writer"))
oo = add_actuals_and_flags(oo)   # refreshed actuals (same helper as 04_03)
hist = kerendia_writer_history()
oo = (oo.join(hist.select("PROVIDER_ID", "REACTIVATED_WRITER"), "PROVIDER_ID", "left").fillna(0, subset=["REACTIVATED_WRITER"])
        .withColumn("PREDICTED_REACTIVATED_WRITER", when((col("Predicted_New_Writer") == 1) & (col("REACTIVATED_WRITER") == 1), 1).otherwise(0))
        .withColumn("ACTUAL_REACTIVATED_WRITER", when((col("New_Writer") == 1) & (col("REACTIVATED_WRITER") == 1), 1).otherwise(0))
        .withColumn("PREDICTED_BRAND_NEW_WRITER", when((col("Predicted_New_Writer") == 1) & (col("REACTIVATED_WRITER") == 0), 1).otherwise(0))
        .withColumn("ACTUAL_BRAND_NEW_WRITER", when((col("New_Writer") == 1) & (col("REACTIVATED_WRITER") == 0), 1).otherwise(0)))
print(f"new-writer HCPs with at least 1 recommended call: {oo.select('BH_ID').distinct().count():,}")

# COMMAND ----------

# DBTITLE 1,2. Called vs not called grid (3.0) and save
per_hcp = oo.groupBy("BH_ID").agg(
    F.sum("ACTUAL_NBRX_PREDICTION").alias("NBRx"),
    *[when(F.sum(c) > 0, lit(1)).otherwise(lit(0)).alias(c) for c in
      ["Predicted_New_Writer", "New_Writer", "PREDICTED_REACTIVATED_WRITER", "ACTUAL_REACTIVATED_WRITER",
       "PREDICTED_BRAND_NEW_WRITER", "ACTUAL_BRAND_NEW_WRITER"]])
per_hcp = per_hcp.join(called_hcps_in_prediction_window(), "BH_ID", "left").fillna({"CALL_FLAG": "Not Called"})
grid = (per_hcp.groupBy("CALL_FLAG").agg(
            F.sum("Predicted_New_Writer").alias("PREDICTED_NEW_WRITER"),
            F.sum("New_Writer").alias("ACTUAL_NEW_WRITER"),
            F.sum("PREDICTED_REACTIVATED_WRITER").alias("PREDICTED_REACTIVATED_WRITER"),
            F.sum("ACTUAL_REACTIVATED_WRITER").alias("ACTUAL_REACTIVATED_WRITER"),
            F.sum("PREDICTED_BRAND_NEW_WRITER").alias("PREDICTED_BRAND_NEW_WRITER"),
            F.sum("ACTUAL_BRAND_NEW_WRITER").alias("ACTUAL_BRAND_NEW_WRITER"),
            F.sum("NBRx").alias("ACTUAL_NBRX"))
        .withColumn("NEW_WRITER_CONVERSION_RATE", col("ACTUAL_NEW_WRITER") / col("PREDICTED_NEW_WRITER"))
        .withColumn("REACTIVATED_CONVERSION_RATE", col("ACTUAL_REACTIVATED_WRITER") / col("PREDICTED_REACTIVATED_WRITER"))
        .withColumn("BRAND_NEW_CONVERSION_RATE", col("ACTUAL_BRAND_NEW_WRITER") / col("PREDICTED_BRAND_NEW_WRITER"))
        .withColumn("COHORT_ID", lit(COHORT)).orderBy("CALL_FLAG"))
save_delta(grid, "call_metric_backtest_new_writers")
display(spark.read.format("delta").load(opt_path("call_metric_backtest_new_writers")))

# COMMAND ----------

# DBTITLE 1,3. New writers by recommended calls (0 / 1+), called status and writer type, with NBRx
# Added 17 Dec 2026: all new-writer candidates after the optimizer (0 AND 1+ recommended calls), not existing writers in the target variable
# (= predicted new writers, as above). One row per BH_ID: recommended calls = max over its territories, NBRx summed over its
# distinct PROVIDER_IDs (no double count across territories), reactivated = any PROVIDER_ID with a Kerendia claim by the lookback end.
# Output rows: CALL_GROUP (0 / 1+) x CALL_FLAG x WRITER_TYPE (ALL / REACTIVATED / BRAND_NEW). The grid of cell 2 is unchanged.
src_nw = spark.read.format("delta").load(opt_path("nbrx_results_after_optimization_w_pred_value_only_new_writers_without_capping"))
base_nw = src_nw.groupBy("BH_ID", "TERR_ID").agg(first("PROVIDER_ID").alias("PROVIDER_ID"), first("TOTAL_F2F").alias("TOTAL_F2F"))
rec_nw = base_nw.groupBy("BH_ID").agg(F.max("TOTAL_F2F").alias("TOTAL_F2F"))
prov_nw = (base_nw.select("BH_ID", "PROVIDER_ID").distinct()
           .join(actual_nbrx_windows(), "PROVIDER_ID", "left").fillna(0, subset=["ACTUAL_NBRX_LOOKBACK", "ACTUAL_NBRX_PREDICTION"])
           .join(hist.select("PROVIDER_ID", "REACTIVATED_WRITER"), "PROVIDER_ID", "left").fillna(0, subset=["REACTIVATED_WRITER"]))
hcp_nw = (prov_nw.groupBy("BH_ID").agg(F.sum("ACTUAL_NBRX_LOOKBACK").alias("NBRX_LOOKBACK"),
                                       F.sum("ACTUAL_NBRX_PREDICTION").alias("NBRX"),
                                       F.max("REACTIVATED_WRITER").alias("REACTIVATED_WRITER"))
          .join(rec_nw, "BH_ID", "inner"))
n_cand, n_lb = hcp_nw.count(), hcp_nw.filter(col("NBRX_LOOKBACK") > 0).count()
hcp_nw = (hcp_nw.filter(col("NBRX_LOOKBACK") == 0)
          .join(called_hcps_in_prediction_window(), "BH_ID", "left").fillna({"CALL_FLAG": "Not Called"})
          .withColumn("CALL_GROUP", when(col("TOTAL_F2F") > 0, lit("1+")).otherwise(lit("0")))
          .withColumn("WRITER_TYPE", when(col("REACTIVATED_WRITER") == 1, lit("REACTIVATED")).otherwise(lit("BRAND_NEW"))))
n_pop = hcp_nw.count()
print(f"{n_cand:,} new-writer candidates (BH_ID); {n_lb:,} dropped as existing writers in the target variable; {n_pop:,} kept")

def _aggs():
    return [countDistinct("BH_ID").alias("HCPS"),
            F.sum(when(col("NBRX") > 0, 1).otherwise(0)).alias("HCPS_WROTE"),
            F.sum("NBRX").alias("ACTUAL_NBRX")]
keys = ["CALL_GROUP", "CALL_FLAG"]
grid_nw = (hcp_nw.groupBy(*keys, "WRITER_TYPE").agg(*_aggs())
           .unionByName(hcp_nw.groupBy(*keys).agg(*_aggs()).withColumn("WRITER_TYPE", lit("ALL")))
           .withColumn("AVG_NBRX", F.try_divide(col("ACTUAL_NBRX"), col("HCPS")))
           .withColumn("CONVERSION_RATE", F.try_divide(col("HCPS_WROTE"), col("HCPS")))
           .withColumn("COHORT_ID", lit(COHORT))
           .orderBy("CALL_GROUP", "CALL_FLAG", "WRITER_TYPE"))
save_delta(grid_nw, "call_metric_backtest_new_writers_by_calls")
back_nw = spark.read.format("delta").load(opt_path("call_metric_backtest_new_writers_by_calls"))
assert back_nw.filter(col("WRITER_TYPE") == "ALL").agg(F.sum("HCPS")).first()[0] == n_pop, "ALL rows must cover every kept HCP"
assert back_nw.filter(col("WRITER_TYPE") != "ALL").agg(F.sum("HCPS")).first()[0] == n_pop, "reactivated + brand new must equal ALL"
display(back_nw)