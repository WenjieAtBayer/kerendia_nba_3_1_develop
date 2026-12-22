# Databricks notebook source
# DBTITLE 1,Title
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization, step 04_02: call allocation for new writers (predicted)
# MAGIC
# MAGIC 3.1 version of 3.0 `04_02_optimization_w_pred_value_new_writer_without_top5k`. Same optimizer (`00_optimizer_library`) and same limits as 3.0 for new writers:
# MAGIC * objective: maximise total predicted NBRx (`PRED_VALUE`), one scenario (0, 1 or 2 calls) per HCP; no fixed top group;
# MAGIC * at most `NW_TERR_CALL_LIMIT` calls per territory (job setting, default 6 as in 3.0) and `NW_CALL_BUDGET` calls in total (job setting, default 3,000 as in 3.0, applied inside each territory bucket as in 3.0).
# MAGIC * Option `NW_SELECTION` = `top_pred` (job setting; default `optimizer` = 3.0): instead of the optimizer, the top `NW_TERR_CALL_LIMIT` HCPs per territory by predicted NBRx with 1 call get 1 call each (step 4b, 16 Dec 2026).
# MAGIC * `NBA_HCP_FLAG` = 1 when the HCP gets at least 1 call.
# MAGIC * Output: `nbrx_results_after_optimization_w_pred_value_only_new_writers`.

# COMMAND ----------

# DBTITLE 1,Libraries (cvxpy + GLPK via cvxopt, as in 3.0)
# MAGIC %pip install --upgrade "cvxpy>=1.4.0" cvxopt -q
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Settings
# MAGIC %run "./00_settings"

# COMMAND ----------

# DBTITLE 1,Optimizer
# MAGIC %run "./00_optimizer_library"

# COMMAND ----------

# DBTITLE 1,1. Input from 04_01
# New-writer limits (3.0: 3,000 calls, 6 per territory). Own names so they can be job settings without changing 03_02.
# Empty = 3.0 value of the channel (f2f 3,000 / 6; HQ email 5,000 / 9; speaker programs: national, see below).
dbutils.widgets.text("NW_CALL_BUDGET", "")
dbutils.widgets.text("NW_TERR_CALL_LIMIT", "")
if CHANNEL_RULES["NATIONAL"]:
    CALL_BUDGET = TERR_CALL_LIMIT = None
    # Strikers (22 Dec 2026): a non-empty NW_CALL_BUDGET caps the national plan (share = budget / new-writer HCPs)
    NATIONAL_BUDGET = int(dbutils.widgets.get("NW_CALL_BUDGET").strip() or 0)
    print(f"{CHANNEL}: national optimization, budget {CHANNEL_RULES['NATIONAL_SHARE']:.0%} of the new-writer HCPs, no territory limit (3.0)")
else:
    CALL_BUDGET = int(dbutils.widgets.get("NW_CALL_BUDGET").strip() or CHANNEL_RULES["NW_BUDGET"])
    TERR_CALL_LIMIT = int(dbutils.widgets.get("NW_TERR_CALL_LIMIT").strip() or CHANNEL_RULES["NW_TERR_LIMIT"])
# How HCPs are chosen: "optimizer" (3.0: maximise predicted NBRx, 0 / 1 / 2 calls) or "top_pred" (1 call for the top
# NW_TERR_CALL_LIMIT HCPs per territory by predicted NBRx with 1 call; added 16 Dec 2026, step 4b of F2F_improvement_plan_and_log.md)
dbutils.widgets.text("NW_SELECTION", "optimizer")
NW_SELECTION = dbutils.widgets.get("NW_SELECTION").strip()
assert NW_SELECTION in ("optimizer", "top_pred"), "NW_SELECTION must be optimizer or top_pred"
assert not (CHANNEL_RULES["NATIONAL"] and NW_SELECTION == "top_pred"), "top_pred needs a per-territory limit (not for national channels)"
print(f"{CHANNEL}: budget {CALL_BUDGET} | actions per territory {TERR_CALL_LIMIT} | selection {NW_SELECTION}")
assert "GLPK_MI" in cp.installed_solvers(), cp.installed_solvers()
df_scenarios_pd = (spark.read.format("delta").load(opt_path("counterfactuals_w_hcp_value_w_geo_only_new_writers"))
                   .withColumnRenamed("TOTAL_F2F_IN_LAST_1_MONTH", "TOTAL_F2F").withColumnRenamed("SVC_DT_M", "DATA_MONTH").toPandas())
print(f"optimizer input: {df_scenarios_pd.PROVIDER_ID.nunique():,} HCPs, {len(df_scenarios_pd):,} rows, {df_scenarios_pd.TERR_ID.nunique():,} territories")

# COMMAND ----------

# DBTITLE 1,2. Optimize and save
def select_top_pred(df_scenarios_pd, call_budget, terr_call_limit):
    """1 call for the top `terr_call_limit` HCPs per territory by predicted NBRx with 1 call (ties: PROVIDER_ID),
    at most `call_budget` calls in total (highest predicted NBRx kept); all other HCP x territory rows get 0 calls.
    Same output layout as run_f2f_optimization: one scenario row per PROVIDER_ID x TERR_ID."""
    keys = ["PROVIDER_ID", "TERR_ID"]
    one = df_scenarios_pd[df_scenarios_pd.TOTAL_F2F == 1].sort_values(["TERR_ID", "PRED_VALUE", "PROVIDER_ID"], ascending=[True, False, True])
    one = one.assign(_RANK=one.groupby("TERR_ID").cumcount())
    picked = one[one._RANK < terr_call_limit].nlargest(call_budget, "PRED_VALUE")[keys]
    flag = df_scenarios_pd[keys].merge(picked.assign(_PICK=1), on=keys, how="left")._PICK.fillna(0).astype(int).values
    rec = df_scenarios_pd[((df_scenarios_pd.TOTAL_F2F == 1) & (flag == 1)) | ((df_scenarios_pd.TOTAL_F2F == 0) & (flag == 0))].copy()
    by_terr = rec.groupby("TERR_ID").TOTAL_F2F.sum()
    chk = {"hcps_in": int(df_scenarios_pd.PROVIDER_ID.nunique()), "rows_out": int(len(rec)), "calls_total": int(rec.TOTAL_F2F.sum()),
           "max_calls_per_territory": int(by_terr.max()), "hcps_by_calls": {int(k): int(v) for k, v in rec.TOTAL_F2F.value_counts().sort_index().items()},
           "pred_nbrx_total": float(rec.PRED_VALUE.sum())}
    print(json.dumps(chk, indent=1))
    assert not rec.duplicated(keys).any(), "more than one scenario for an HCP in a territory"
    assert len(rec) == len(df_scenarios_pd[keys].drop_duplicates()), "an HCP x territory lost its scenario"
    assert chk["max_calls_per_territory"] <= terr_call_limit and chk["calls_total"] <= call_budget
    return rec, chk

if CHANNEL_RULES["NATIONAL"]:
    import builtins
    _n_hcp = df_scenarios_pd.PROVIDER_ID.nunique()
    _share = CHANNEL_RULES["NATIONAL_SHARE"] if not NATIONAL_BUDGET else builtins.min(CHANNEL_RULES["NATIONAL_SHARE"], NATIONAL_BUDGET / builtins.max(_n_hcp, 1))
    print(f"national share used: {_share:.4%} of {_n_hcp:,} HCPs (Strikers budget {NATIONAL_BUDGET or 'none'})")
    recommended_result, CHECK = run_national_optimization(df_scenarios_pd, _share)
    if NATIONAL_BUDGET:
        assert int(recommended_result.TOTAL_F2F.sum()) <= NATIONAL_BUDGET + 1, "national plan above NW_CALL_BUDGET"
elif NW_SELECTION == "optimizer":
    recommended_result, CHECK = run_f2f_optimization(df_scenarios_pd, CALL_BUDGET, TERR_CALL_LIMIT)
else:
    recommended_result, CHECK = select_top_pred(df_scenarios_pd, CALL_BUDGET, TERR_CALL_LIMIT)
recommended_result["NBA_HCP_FLAG"] = np.where(recommended_result["TOTAL_F2F"] > 0, 1, 0)
recommended_result = recommended_result.drop(columns=["scenario_selected"], errors="ignore")
n = save_delta(spark.createDataFrame(recommended_result), "nbrx_results_after_optimization_w_pred_value_only_new_writers")
assert n == len(recommended_result)
display(recommended_result.groupby("TOTAL_F2F").agg(hcps=("PROVIDER_ID", "nunique"), pred_nbrx=("PRED_VALUE", "sum")).reset_index())
