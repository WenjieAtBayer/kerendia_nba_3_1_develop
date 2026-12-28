# Databricks notebook source
# MAGIC %md
# MAGIC # NBA 3.1 vs NBA 3.0 on the universe overlap - 03: lift and gain, 40 groups
# MAGIC
# MAGIC 40 equal-HCP groups (2.5% each) by rank position of each model's forecast (ties by PROVIDER_ID), for all HCPs, existing writers and non-writers, C27 and C28, overlap HCPs only. Lift = NBRx (or writers) per HCP in the group / population average (random = 1); gain = cumulative share captured; writers = HCPs with NBRx > 0.
# MAGIC * Input: `overlap_predictions_c27_c28.csv` (notebook 01). Outputs: `lift_gain_40_nba31_vs_nba30_c27_c28.csv` (480 rows), `lift_gain_40_c{27,28}_{existing_writers,non_writers,all_hcps}.png`, `README.md`.

# COMMAND ----------

import os, numpy as np, pandas as pd, matplotlib.pyplot as plt
OUTDIR = "/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_1_develop_pg/NBA 3.1 - Dev/11_HCP_Level_Model/Iteration_5_Modeling_Ablations/Overlap with NBA 3_0"
ov = pd.read_csv(f"{OUTDIR}/overlap_predictions_c27_c28.csv", dtype={"PROVIDER_ID": str})
MODELS = {"NBA 3.1": "PRED_NBRX_31", "NBA 3.0": "PRED_NBRX_30"}
POPS = [("existing_writers", "existing writers", 1), ("non_writers", "non-writers", 0), ("all_hcps", "all HCPs", None)]
N_BINS = 40

def lift_gain(g, col, n_bins=N_BINS):
    g = g.sort_values([col, "PROVIDER_ID"], ascending=[False, True])
    y = g.TARGET_NBRX.to_numpy(float); w = (y > 0).astype(float); f = g[col].to_numpy(float); n = len(g)
    t = (pd.DataFrame({"GROUP_N": (np.arange(n) * n_bins) // n + 1, "f": f, "y": y, "w": w}).groupby("GROUP_N")
         .agg(HCPS=("y", "size"), FORECAST_NBRX=("f", "sum"), ACTUAL_NBRX=("y", "sum"), HCPS_WITH_NBRX=("w", "sum")).reset_index())
    ty, tw = y.sum(), w.sum()
    t["HCPS_WITH_NBRX"] = t.HCPS_WITH_NBRX.astype(int); t["CUM_HCP_SHARE"] = t.HCPS.cumsum() / n
    t["LIFT_NBRX"] = (t.ACTUAL_NBRX / t.HCPS) / (ty / n); t["GAIN_NBRX"] = t.ACTUAL_NBRX.cumsum() / ty
    t["LIFT_WRITERS"] = (t.HCPS_WITH_NBRX / t.HCPS) / (tw / n); t["GAIN_WRITERS"] = t.HCPS_WITH_NBRX.cumsum() / tw
    assert len(t) == n_bins and t.HCPS.sum() == n and abs(t.GAIN_NBRX.iloc[-1] - 1) < 1e-9 and abs(t.GAIN_WRITERS.iloc[-1] - 1) < 1e-9
    return t

# COMMAND ----------

tabs = []
for m in (27, 28):
    for tag, pop, flag in POPS:
        g0 = ov[ov.COHORT_N == m] if flag is None else ov[(ov.COHORT_N == m) & (ov.IS_EXISTING_WRITER == flag)]
        for model, col in MODELS.items():
            t = lift_gain(g0, col)
            t.insert(0, "GROUP", pop); t.insert(0, "MODEL", model); t.insert(0, "COHORT", f"c{m}")
            tabs.append(t)
LG = pd.concat(tabs, ignore_index=True)[["COHORT", "MODEL", "GROUP", "GROUP_N", "HCPS", "CUM_HCP_SHARE", "FORECAST_NBRX", "ACTUAL_NBRX",
                                         "HCPS_WITH_NBRX", "LIFT_NBRX", "GAIN_NBRX", "LIFT_WRITERS", "GAIN_WRITERS"]]
assert len(LG) == 480
LG.to_csv(f"{OUTDIR}/lift_gain_40_nba31_vs_nba30_c27_c28.csv", index=False)
print(LG.shape)

# COMMAND ----------

COLORS = {"NBA 3.1": "tab:blue", "NBA 3.0": "tab:orange"}
for m in (27, 28):
    for tag, pop, flag in POPS:
        d = LG[(LG.COHORT == f"c{m}") & (LG.GROUP == pop)]
        a, b = d[d.MODEL == "NBA 3.1"], d[d.MODEL == "NBA 3.0"]
        fig, ax = plt.subplots(2, 2, figsize=(18, 11)); x = a.GROUP_N.to_numpy()
        for i, (lk, gk, lab) in enumerate([("LIFT_NBRX", "GAIN_NBRX", "NBRx"), ("LIFT_WRITERS", "GAIN_WRITERS", "writers")]):
            for j, (nm, t) in enumerate([("NBA 3.1", a), ("NBA 3.0", b)]):
                ax[i, 0].bar(x + (-0.2 if j == 0 else 0.2), t[lk], 0.4, color=COLORS[nm], label=nm)
                ax[i, 1].plot(np.r_[0, t.CUM_HCP_SHARE], np.r_[0, t[gk]], marker="o", ms=3, color=COLORS[nm], label=nm)
            ax[i, 0].axhline(1, color="k", ls="--", lw=1, label="Random (1.0)")
            ax[i, 0].set(title=f"Lift by group: {lab}", xlabel="Group (1 = highest prediction, 2.5% of HCPs each)", ylabel=f"{lk} (vs group average)")
            ax[i, 0].legend(); ax[i, 0].grid(axis="y", alpha=.3)
            ax[i, 1].plot([0, 1], [0, 1], "k--", lw=1, label="Random")
            ax[i, 1].set(title=f"Cumulative gain: {lab}", xlabel="Cumulative share of HCPs", ylabel=gk, xlim=(0, 1), ylim=(0, 1.02))
            ax[i, 1].legend(loc="lower right"); ax[i, 1].grid(alpha=.3)
            ins = ax[i, 1].inset_axes([0.45, 0.12, 0.5, 0.45])
            for nm, t in [("NBA 3.1", a), ("NBA 3.0", b)]:
                ins.plot(np.r_[0, t.CUM_HCP_SHARE[:8]], np.r_[0, t[gk][:8]], marker="o", ms=3, color=COLORS[nm])
            ins.set_title("top 20% of HCPs", fontsize=9); ins.grid(alpha=.3); ins.tick_params(labelsize=8)
        fig.suptitle(f"NBA 3.1 lgb_tweedie vs NBA 3.0 — c{m}, {pop} | {int(a.HCPS.sum()):,} HCPs | {a.ACTUAL_NBRX.sum():,.0f} NBRx | "
                     f"{int(a.HCPS_WITH_NBRX.sum()):,} writers (universe overlap)", fontsize=14)
        fig.tight_layout(); fig.savefig(f"{OUTDIR}/lift_gain_40_c{m}_{tag}.png", dpi=120)
        plt.show(); plt.close(fig)

# COMMAND ----------

readme = '''# NBA 3.1 (lgb_tweedie, round B) vs NBA 3.0 on the HCP universe overlap - C27 and C28

* NBA 3.1: MLflow run 3f2934e4eefc4170b4844db39e97d010 (experiment 2732438901047875), predictions/predictions_c25_c28.parquet: PRED_NBRX, TARGET_NBRX (actual NBRx, used for both models), IS_EXISTING_WRITER (used for both models).
* NBA 3.0: model runs:/f583bcbc9d56477fae983d44c16f8c70/model (LightGBM Tweedie, 752 features) scored on ops_pipeline_snapshots/selected_features_data 2026_08_27 (C27) and 2026_09_25 (C28); exact duplicate rows dropped; data prep as in the NBA 3.0 training notebook (only DIGITAL_BANNER_EXPOSURE_IN_LAST_1_MONTH filled with 0).
* Overlap with ph-com-ai-us-prod-catalog-2553213839599380.kerendia_nba_3_1.input_hcp_universe (placeholder PROVIDER_ID 0 excluded): C27 217,618 HCPs, C28 218,498 HCPs.
* NBA 3.0 forecast totals are well below actual NBRx (see overlap_summary.csv); compare the two models on ranking (top-K, lift, gain), not on forecast totals.
* Files: 01_overlap_and_nba30_predictions -> overlap_predictions_c27_c28.csv, overlap_summary.csv; 02_topk_backtest_nba31_vs_nba30 -> backtest_topk_long_c27_c28.csv, backtest_topk_nba31_vs_nba30_c27_c28.csv; 03_lift_gain_40_nba31_vs_nba30 -> lift_gain_40_nba31_vs_nba30_c27_c28.csv, lift_gain_40_c{27,28}_{existing_writers,non_writers,all_hcps}.png.
'''
open(f"{OUTDIR}/README.md", "w").write(readme)
print(sorted(f for f in os.listdir(OUTDIR)))
