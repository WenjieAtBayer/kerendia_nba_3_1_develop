# Databricks notebook source
# MAGIC %md
# MAGIC # NBA 3.1 vs NBA 3.0 on the universe overlap - 01: overlap and predictions
# MAGIC
# MAGIC Builds, for C27 and C28, one row per HCP in the overlap of the NBA 3.0 snapshot and the NBA 3.1 HCP universe, with the NBA 3.1 lgb_tweedie (round B) forecast, the NBA 3.0 LightGBM Tweedie forecast and the actual NBRx used in NBA 3.1.
# MAGIC * NBA 3.0 snapshots: `selected_features_data_2026_08_27` -> C27, `selected_features_data_2026_09_25` -> C28 (exact duplicate rows dropped, placeholder PROVIDER_ID '0' dropped).
# MAGIC * NBA 3.0 model: `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (752 features, data prep as in 03_03_Lightgbm_Model_with_tuning_tweedie_v2_simulation_run_full_data: only `DIGITAL_BANNER_EXPOSURE_IN_LAST_1_MONTH` filled with 0).
# MAGIC * NBA 3.1: run `3f2934e4eefc4170b4844db39e97d010` (lgb_tweedie | round B) `predictions/predictions_c25_c28.parquet`: PRED_NBRX, TARGET_NBRX (actual), IS_EXISTING_WRITER (used for both models).
# MAGIC * Output (workspace only): `overlap_predictions_c27_c28.csv`, `overlap_summary.csv`.

# COMMAND ----------

# MAGIC %pip install lightgbm --quiet

# COMMAND ----------

import mlflow, numpy as np, pandas as pd, os
from pyspark.sql import functions as F
from scipy.stats import spearmanr

OUTDIR = "/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_1_develop_pg/NBA 3.1 - Dev/11_HCP_Level_Model/Iteration_5_Modeling_Ablations/Overlap with NBA 3_0"
SNAP = "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_volume/hcp_level_model/ops_pipeline_snapshots/selected_features_data/"
SNAPSHOTS = {27: SNAP + "kerendia_nba_3_hcp_selected_features_data_2026_08_27.parquet", 28: SNAP + "kerendia_nba_3_hcp_selected_features_data_2026_09_25.parquet"}
EXPECTED_OVERLAP = {27: 217_618, 28: 218_498}
UNIVERSE = "`ph-com-ai-us-prod-catalog-2553213839599380`.kerendia_nba_3_1.input_hcp_universe"
NBA30_MODEL_URI = "runs:/f583bcbc9d56477fae983d44c16f8c70/model"
NBA31_RUN = "3f2934e4eefc4170b4844db39e97d010"   # lgb_tweedie | round B
assert os.path.isdir(OUTDIR)

# COMMAND ----------

# NBA 3.0 model and its 752 input features (signature order = training order)
model30 = mlflow.sklearn.load_model(NBA30_MODEL_URI)
FEATS30 = [c.name for c in mlflow.models.Model.load(NBA30_MODEL_URI).signature.inputs.inputs]
assert len(FEATS30) == 752 and list(model30.feature_name_) == FEATS30
print(type(model30).__name__, model30.objective, len(FEATS30), "features")

# COMMAND ----------

# Overlap of each snapshot with the NBA 3.1 universe, then NBA 3.0 predictions
universe = spark.table(UNIVERSE).select("PROVIDER_ID").filter("PROVIDER_ID <> '0'").distinct()
pred30 = []
for m, path in SNAPSHOTS.items():
    snap = (spark.read.parquet(path).dropDuplicates()
            .withColumn("PROVIDER_ID", F.regexp_extract("HCP_COHORT_ID", r"^(.*)_[^_]+$", 1)).filter("PROVIDER_ID <> '0'"))
    x = snap.join(universe, "PROVIDER_ID", "inner").select("PROVIDER_ID", *FEATS30).toPandas()
    assert x.PROVIDER_ID.is_unique and len(x) == EXPECTED_OVERLAP[m], (m, len(x))
    X = x[FEATS30].astype(float)
    X["DIGITAL_BANNER_EXPOSURE_IN_LAST_1_MONTH"] = X["DIGITAL_BANNER_EXPOSURE_IN_LAST_1_MONTH"].fillna(0)
    p = model30.predict(X)
    assert np.isfinite(p).all() and (p >= 0).all()
    print(f"c{m}: {len(x):,} overlap HCPs, NaN feature cells {int(X.isna().sum().sum()):,}, NBA 3.0 forecast sum {p.sum():,.1f}")
    pred30.append(pd.DataFrame({"PROVIDER_ID": x.PROVIDER_ID.values, "COHORT_N": m, "PRED_NBRX_30": p}))
pred30 = pd.concat(pred30, ignore_index=True)

# COMMAND ----------

# NBA 3.1 forecast, actual NBRx and writer flag for the same HCPs
p31 = pd.read_parquet(mlflow.artifacts.download_artifacts(run_id=NBA31_RUN, artifact_path="predictions/predictions_c25_c28.parquet"),
                      columns=["PROVIDER_ID", "COHORT_N", "IS_EXISTING_WRITER", "TARGET_NBRX", "PRED_NBRX"])
p31 = p31[p31.COHORT_N.isin([27, 28])].rename(columns={"PRED_NBRX": "PRED_NBRX_31"})
p31["PROVIDER_ID"] = p31.PROVIDER_ID.astype(str)
ov = pred30.merge(p31, on=["PROVIDER_ID", "COHORT_N"], how="left", validate="one_to_one")
assert ov[["IS_EXISTING_WRITER", "TARGET_NBRX", "PRED_NBRX_31"]].notna().all().all(), "overlap HCP missing from NBA 3.1 predictions"
assert (ov.groupby("COHORT_N").size().to_dict() == EXPECTED_OVERLAP) and (ov.PRED_NBRX_31 >= 0).all() and (ov.TARGET_NBRX >= 0).all()
ov["IS_EXISTING_WRITER"] = ov.IS_EXISTING_WRITER.astype(int)
ov = ov[["PROVIDER_ID", "COHORT_N", "IS_EXISTING_WRITER", "TARGET_NBRX", "PRED_NBRX_31", "PRED_NBRX_30"]].sort_values(["COHORT_N", "PROVIDER_ID"]).reset_index(drop=True)
ov.to_csv(f"{OUTDIR}/overlap_predictions_c27_c28.csv", index=False)
print(ov.shape)

# COMMAND ----------

# Summary per cohort and population
rows = []
for m in (27, 28):
    for pop, flag in [("all HCPs", None), ("existing writers", 1), ("non-writers", 0)]:
        g = ov[ov.COHORT_N == m] if flag is None else ov[(ov.COHORT_N == m) & (ov.IS_EXISTING_WRITER == flag)]
        a = g.TARGET_NBRX.sum()
        rows.append({"COHORT": f"c{m}", "GROUP": pop, "HCPS": len(g), "ACTUAL_NBRX": a, "WRITERS": int((g.TARGET_NBRX > 0).sum()),
                     "FORECAST_NBRX_31": g.PRED_NBRX_31.sum(), "FORECAST_NBRX_30": g.PRED_NBRX_30.sum(),
                     "FORECAST_OVER_ACTUAL_31": g.PRED_NBRX_31.sum() / a, "FORECAST_OVER_ACTUAL_30": g.PRED_NBRX_30.sum() / a,
                     "SPEARMAN_31_VS_30": spearmanr(g.PRED_NBRX_31, g.PRED_NBRX_30).correlation})
summary = pd.DataFrame(rows)
summary.to_csv(f"{OUTDIR}/overlap_summary.csv", index=False)
display(summary)
