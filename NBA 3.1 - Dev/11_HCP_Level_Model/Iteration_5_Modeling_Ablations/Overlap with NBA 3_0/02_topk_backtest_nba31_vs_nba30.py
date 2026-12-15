# Databricks notebook source
# MAGIC %md
# MAGIC # NBA 3.1 vs NBA 3.0 on the universe overlap - 02: Top-K backtest
# MAGIC
# MAGIC Top-K lists for C27 and C28, ranked by each model's forecast (ties by PROVIDER_ID), on the overlap HCPs only (C27 217,618; C28 218,498). Actual NBRx and the existing-writer flag come from NBA 3.1 for both models.
# MAGIC * Populations: existing writers, non-writers (NBRx = new writers), all HCPs. K = 5k/10k/15k/20k (all HCPs also 25k/50k).
# MAGIC * NOISE_BAND = 2*sqrt(sum of squared captured values) (per-HCP compound variance; equals 2*sqrt(count) for writers).
# MAGIC * Input: `overlap_predictions_c27_c28.csv` from notebook 01. Outputs: `backtest_topk_long_c27_c28.csv`, `backtest_topk_nba31_vs_nba30_c27_c28.csv`.

# COMMAND ----------

import numpy as np, pandas as pd, math
OUTDIR = "/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_1_develop_pg/NBA 3.1 - Dev/11_HCP_Level_Model/Iteration_5_Modeling_Ablations/Overlap with NBA 3_0"
ov = pd.read_csv(f"{OUTDIR}/overlap_predictions_c27_c28.csv", dtype={"PROVIDER_ID": str})
assert ov.groupby("COHORT_N").size().to_dict() == {27: 217_618, 28: 218_498}
MODELS = {"NBA 3.1": "PRED_NBRX_31", "NBA 3.0": "PRED_NBRX_30"}
POPS = [("existing writers", 1, [5000, 10000, 15000, 20000]), ("non-writers", 0, [5000, 10000, 15000, 20000]),
        ("all HCPs", None, [5000, 10000, 15000, 20000, 25000, 50000])]

# COMMAND ----------

rows = []
for m in (27, 28):
    for pop, flag, ks in POPS:
        g0 = ov[ov.COHORT_N == m] if flag is None else ov[(ov.COHORT_N == m) & (ov.IS_EXISTING_WRITER == flag)]
        for model, col in MODELS.items():
            g = g0.sort_values([col, "PROVIDER_ID"], ascending=[False, True])
            y = g.TARGET_NBRX.to_numpy(float); w = (y > 0).astype(float); f = g[col].to_numpy(float); n = len(g)
            for K in ks:
                k = min(K, n)
                for metric, v in [("NBRX", y), ("WRITERS", w)]:
                    val, tot = float(v[:k].sum()), float(v.sum())
                    rnd = tot * k / n
                    rows.append({"COHORT": f"c{m}", "GROUP": pop, "MODEL": model, "METRIC": metric, "K": K, "K_USED": k, "GROUP_HCPS": n,
                                 "VALUE": val, "GROUP_TOTAL": tot, "SHARE_OF_TOTAL": val / tot if tot else np.nan,
                                 "HIT_RATE": val / k if metric == "WRITERS" else np.nan, "RANDOM_LIST_VALUE": rnd,
                                 "LIFT_VS_RANDOM": val / rnd if rnd else np.nan, "NOISE_BAND": 2 * math.sqrt(float((v[:k] ** 2).sum())),
                                 "FORECAST_IN_LIST": float(f[:k].sum())})
long = pd.DataFrame(rows)
long.to_csv(f"{OUTDIR}/backtest_topk_long_c27_c28.csv", index=False)
print(long.shape)

# COMMAND ----------

keys = ["COHORT", "GROUP", "METRIC", "K", "K_USED", "GROUP_HCPS", "GROUP_TOTAL"]
a = long[long.MODEL == "NBA 3.1"].set_index(keys)[["VALUE", "SHARE_OF_TOTAL", "LIFT_VS_RANDOM", "NOISE_BAND"]]
b = long[long.MODEL == "NBA 3.0"].set_index(keys)[["VALUE", "SHARE_OF_TOTAL", "LIFT_VS_RANDOM"]]
wide = a.add_suffix("_NBA31").join(b.add_suffix("_NBA30"), how="inner").reset_index()
assert len(wide) == len(long) // 2
wide["DIFF_31_MINUS_30"] = wide.VALUE_NBA31 - wide.VALUE_NBA30
wide["DIFF_SHARE_31_MINUS_30"] = wide.SHARE_OF_TOTAL_NBA31 - wide.SHARE_OF_TOTAL_NBA30
wide["WITHIN_NOISE"] = wide.DIFF_31_MINUS_30.abs() <= wide.NOISE_BAND_NBA31
wide.to_csv(f"{OUTDIR}/backtest_topk_nba31_vs_nba30_c27_c28.csv", index=False)
display(wide)
