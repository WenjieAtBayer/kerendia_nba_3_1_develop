# Databricks notebook source
# DBTITLE 1,Title
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization, step 04_03: new-writer alerts and backtest
# MAGIC
# MAGIC 3.1 version of 3.0 `04_03_new_writer_alerts`. Same rules as 3.0:
# MAGIC * New-writer optimizer results (no cap); `NBA_HCP_FLAG` renamed `NW_HCP_FLAG` (3.0).
# MAGIC * Actual Kerendia NBRx and the lookback writer flag from the **target variable** (`00_settings` `actual_nbrx_windows`; since 18 Dec 2026, before: V7 Rx table; 3.0: V6) and the writer flags; HCPs per territory.
# MAGIC
# MAGIC Changes: the cohort's own windows; **the result is saved** as `nbrx_results_after_optimization_w_pred_value_only_new_writers_without_capping` (the save was commented out in 3.0, but 04_04 reads this table), plus `new_writer_alerts_by_territory`. All rows are kept (04_04 keeps only HCPs with at least 1 call, as in 3.0).

# COMMAND ----------

# DBTITLE 1,Settings and backtest helpers
# MAGIC %run "./00_settings"

# COMMAND ----------

# DBTITLE 1,1. New-writer results with actual NBRx and writer flags; save
check_lrx_table()
oo = (spark.read.format("delta").load(opt_path("nbrx_results_after_optimization_w_pred_value_only_new_writers"))
      .withColumnRenamed("NBA_HCP_FLAG", "NW_HCP_FLAG").withColumnRenamed("PRED_VALUE", "PREDICTED_NBRX"))
oo = add_actuals_and_flags(oo)
keep = ALERT_COLS + ["NW_HCP_FLAG", "ACTUAL_NBRX_LOOKBACK", "ACTUAL_NBRX_PREDICTION", "Existing_Writer", "New_Writer",
                     "Predicted_Existing_Writer", "Predicted_New_Writer"]
n = save_delta(oo.select(*keep), "nbrx_results_after_optimization_w_pred_value_only_new_writers_without_capping")
back = spark.read.format("delta").load(opt_path("nbrx_results_after_optimization_w_pred_value_only_new_writers_without_capping"))
# Candidates were chosen as non-writers in the target variable; this shows how many are existing writers there (expected 0)
print(f"{n:,} rows, {back.select('BH_ID').distinct().count():,} HCPs; existing writers by the target variable: "
      f"{back.filter(col('ACTUAL_NBRX_LOOKBACK') > 0).select('BH_ID').distinct().count():,}")

# COMMAND ----------

# DBTITLE 1,2. HCPs per territory (3.0 view)
by_terr = (back.groupBy("TERR_ID").agg(
               countDistinct(when(col("ACTUAL_NBRX_LOOKBACK") > 0, col("BH_ID"))).alias("PREDICTED_EW"),
               countDistinct(when(col("ACTUAL_NBRX_LOOKBACK") == 0, col("BH_ID"))).alias("PREDICTED_NW"),
               countDistinct(when(col("TOTAL_F2F") > 0, col("BH_ID"))).alias("HCPS_WITH_CALLS"),
               F.sum("TOTAL_F2F").alias("recommended_calls"),
               countDistinct(when(col("New_Writer") == 1, col("BH_ID"))).alias("ACTUAL_NEW_WRITERS"))
             .withColumn("COHORT_ID", lit(COHORT)))
save_delta(by_terr, "new_writer_alerts_by_territory")
display(spark.read.format("delta").load(opt_path("new_writer_alerts_by_territory")).orderBy(col("recommended_calls").desc()))