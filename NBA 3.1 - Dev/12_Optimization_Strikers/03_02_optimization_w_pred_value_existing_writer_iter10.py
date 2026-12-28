# Databricks notebook source
# MAGIC %md
# MAGIC # NBA 3.1 - F2F optimization, step 03_02 (iteration 10, STRIKERS CR4/CR5)
# MAGIC
# MAGIC **Strikers changes (22 Dec 2026)** to the iteration 10 notebook of `12_Optimization_Shared` (scaled by 179/467 overlay vs core territories):
# MAGIC * no fixed High group (`TOP_FIXED_EXISTING_WRITERS=0`); `OPT_CALLS` (5,750) is a **maximum**, not an exact total;
# MAGIC * `EW_TERR_CALL_LIMIT` 11 per overlay roster territory; `NOT_IN_ROSTER` calls capped at `NIR_CALL_CAP` (465);
# MAGIC * doctor range `HCP_MIN` 0 to `HCP_CAP` 6,705; sensitivity at 1,000 / 1,500 / 2,000 doctors (infeasible counts are recorded, not fatal).
# MAGIC
# MAGIC Original description (iteration 10, core):
# MAGIC
# MAGIC Iteration 10 (21 Dec 2026), a copy of `03_02_..._iter9` with a doctor range instead of a doctor cap. Input from `03_01_optimization_input_creation_existing_writers_iter9`.
# MAGIC * **High Prescriber** (top 5,000 rows, roster and NOT_IN_ROSTER writers): fixed at 1 call. No Low group.
# MAGIC * **Medium Prescriber**: one mixed-integer problem for the whole cohort:
# MAGIC   * one scenario (0, 1 or 2 calls) per HCP x territory; Medium calls = `OPT_CALLS` (15,000), so the plan has exactly 20,000 calls;
# MAGIC   * at most `EW_TERR_CALL_LIMIT` (45) Medium calls per roster territory; `NOT_IN_ROSTER` has no territory limit;
# MAGIC   * doctors (BH_ID) with a call, High included, between `HCP_MIN` (16,500) and `HCP_CAP` (17,500); a doctor counts once;
# MAGIC   * objective `OBJECTIVE` (captured): `PRED_VALUE` only for scenarios with calls > 0.
# MAGIC * **Solver:** HiGHS (scipy), LP relaxation then exact MIP over the fractional territories / doctors; gap to the LP bound in `solve_summary`.
# MAGIC * **Sensitivity (information only):** the same problem with the doctor count fixed at 16,500, 17,000 and 17,500 (`doctor_range_sensitivity`, predicted values only). The saved plan is the optimum within the range.
# MAGIC * Outputs: `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `solve_summary`, `doctor_range_sensitivity`.

# COMMAND ----------

# DBTITLE 1,Settings
# MAGIC %run "./00_settings"

# COMMAND ----------

# DBTITLE 1,1. Parameters and inputs from 03_01_iter9
import builtins, json, time
import numpy as np, pandas as pd
from scipy import sparse
from scipy.optimize import linprog, milp, LinearConstraint, Bounds

dbutils.widgets.text("OBJECTIVE", "captured")        # uplift | captured
dbutils.widgets.text("OPT_CALLS", "5750")            # Strikers: MAX Medium calls (plan total <= High + this)
dbutils.widgets.text("HCP_MIN", "0")                 # min doctors with a call, High included
dbutils.widgets.text("HCP_CAP", "6705")              # max doctors with a call, High included
dbutils.widgets.text("EW_TERR_CALL_LIMIT", "11")     # max Medium calls per roster territory
dbutils.widgets.text("NIR_CALL_CAP", "465")          # Strikers: max Medium calls to NOT_IN_ROSTER writers
dbutils.widgets.text("SENSITIVITY_DOCTORS", "1000,1500,2000")  # fixed doctor counts, information only
OBJECTIVE = dbutils.widgets.get("OBJECTIVE").strip()
OPT_CALLS = int(dbutils.widgets.get("OPT_CALLS").strip())
HCP_MIN = int(dbutils.widgets.get("HCP_MIN").strip())
HCP_CAP = int(dbutils.widgets.get("HCP_CAP").strip())
TERR_CALL_LIMIT = int(dbutils.widgets.get("EW_TERR_CALL_LIMIT").strip())
NIR_CALL_CAP = int(dbutils.widgets.get("NIR_CALL_CAP").strip())
SENS = [int(v) for v in dbutils.widgets.get("SENSITIVITY_DOCTORS").split(",") if v.strip()]
assert OBJECTIVE in ("uplift", "captured"), OBJECTIVE
assert HCP_MIN <= HCP_CAP, (HCP_MIN, HCP_CAP)
NO_TERR = "NOT_IN_ROSTER"

def _load(name):
    return (spark.read.format("delta").load(opt_path(name))
            .withColumnRenamed("TOTAL_F2F_IN_LAST_1_MONTH", "TOTAL_F2F").withColumnRenamed("SVC_DT_M", "DATA_MONTH").toPandas())
top_5k_hcp_df_pd = _load("top_5k_hcp_df_only_existing_writers")
df_scenarios_pd = _load("other_counterfactual_hcp_df_only_existing_writers")
assert (top_5k_hcp_df_pd.TOTAL_F2F == 1).all(), "High Prescribers must have 1 call"
assert set(df_scenarios_pd.TOTAL_F2F.unique()) == {0, 1, 2}, "optimizer input must have 0, 1 and 2 calls"
HIGH_BH = frozenset(top_5k_hcp_df_pd.BH_ID)
MEDIUM_DOC_MIN = HCP_MIN - len(HIGH_BH)
MEDIUM_DOC_CAP = HCP_CAP - len(HIGH_BH)
assert 0 <= MEDIUM_DOC_MIN <= MEDIUM_DOC_CAP
print(f"{OPT_SUFFIX} {COHORT}: objective {OBJECTIVE} | Medium calls {OPT_CALLS:,} | doctors {HCP_MIN:,}-{HCP_CAP:,} "
      f"(High doctors {len(HIGH_BH):,}, Medium {MEDIUM_DOC_MIN:,}-{MEDIUM_DOC_CAP:,}) | {TERR_CALL_LIMIT} calls per roster territory | NOT_IN_ROSTER cap {NIR_CALL_CAP:,}")
print(f"High: {len(top_5k_hcp_df_pd):,} rows ({(top_5k_hcp_df_pd.TERR_ID == NO_TERR).sum():,} {NO_TERR}) | Medium: "
      f"{df_scenarios_pd.PROVIDER_ID.nunique():,} HCPs, {len(df_scenarios_pd):,} rows, {df_scenarios_pd.TERR_ID.nunique():,} territories incl. {NO_TERR}")

# COMMAND ----------

# DBTITLE 1,2. Global optimization with a doctor range (LP relaxation, then exact MIP on the fractional part)
def solve_global(rp, objective, calls, doc_min, doc_cap, terr_limit, high_bh):
    t0 = time.time()
    r = rp.reset_index(drop=True); n = len(r)
    c = r.TOTAL_F2F.values.astype(float)
    val = r.PRED_VALUE.values.astype(float)
    if objective == "captured":
        val = np.where(c > 0, val, 0.0)
    g = r.groupby(["PROVIDER_ID", "TERR_ID"]).ngroup().values.astype(np.int64); G = int(g.max() + 1)
    pos = (c > 0) & ~r.BH_ID.isin(high_bh).values                      # a call to a new (non-High) doctor
    n_grp = r[["BH_ID", "PROVIDER_ID", "TERR_ID"]].drop_duplicates().BH_ID.value_counts()
    multi = r.BH_ID.isin(set(n_grp[n_grp > 1].index)).values            # doctor on more than one HCP x territory
    mb = pd.Series(r.BH_ID.where(multi & pos)).astype("category")
    b = mb.cat.codes.values.astype(np.int64); nb = len(mb.cat.categories)   # one doctor variable per multi-row doctor
    N = n + nb
    A_one = sparse.csr_matrix((np.ones(n), (g, np.arange(n))), shape=(G, N))               # one scenario per HCP x territory
    A_calls = sparse.csr_matrix(np.r_[c, np.zeros(nb)][None, :])                             # Strikers: Medium calls <= calls
    A_nir = sparse.csr_matrix(np.r_[np.where(r.TERR_ID.values == NO_TERR, c, 0.0), np.zeros(nb)][None, :])  # NOT_IN_ROSTER calls <= cap
    roster = (r.TERR_ID != NO_TERR).values
    tc = pd.Series(r.TERR_ID.where(roster)).astype("category").cat.codes.values.astype(np.int64)
    nt = int(tc.max() + 1); m = tc >= 0
    A_terr = sparse.csr_matrix((c[m], (tc[m], np.arange(n)[m])), shape=(nt, N))             # calls per roster territory
    li = np.where(b >= 0)[0]
    A_link = sparse.csr_matrix((np.r_[np.ones(len(li)), -np.ones(len(li))],
                                (np.r_[np.arange(len(li)), np.arange(len(li))], np.r_[li, n + b[li]])), shape=(len(li), N))  # x <= y
    A_ylink = sparse.csr_matrix((np.r_[np.ones(nb), -np.ones(len(li))],
                                 (np.r_[np.arange(nb), b[li]], np.r_[n + np.arange(nb), li])), shape=(nb, N))  # y <= sum of its x
    doc_row = np.r_[(pos & ~multi).astype(float), np.ones(nb)][None, :]
    A_doc = sparse.csr_matrix(doc_row)                                                       # doctors with a call <= cap
    A_docmin = sparse.csr_matrix(-doc_row)                                                   # doctors with a call >= min
    A_eq = A_one.tocsr(); b_eq = np.ones(G)
    A_ub = sparse.vstack([A_terr, A_link, A_ylink, A_doc, A_docmin, A_calls, A_nir]).tocsr()
    b_ub = np.r_[np.full(nt, terr_limit), np.zeros(len(li)), np.zeros(nb), doc_cap, -doc_min, calls, NIR_CALL_CAP]
    cost = -np.r_[val, np.zeros(nb)]
    lp = linprog(cost, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=(0, 1), method="highs")
    assert lp.status == 0, f"LP relaxation failed: {lp.message}"
    z = lp.x; frac = (z > 1e-6) & (z < 1 - 1e-6)
    free_terr = np.unique(r.TERR_ID.values[frac[:n]])
    free_bh = set(r.BH_ID.values[frac[:n]])
    free = np.zeros(N, bool); free[:n] = np.isin(r.TERR_ID.values, free_terr) | r.BH_ID.isin(free_bh).values; free[n:] = True
    lb = np.where(free, 0, np.round(z)); ub = np.where(free, 1, np.round(z))
    mip = milp(cost, constraints=[LinearConstraint(A_eq, b_eq, b_eq), LinearConstraint(A_ub, -np.inf, b_ub)],
               integrality=np.ones(N), bounds=Bounds(lb, ub), options={"time_limit": 1800, "mip_rel_gap": 1e-6})
    assert mip.x is not None, f"MIP failed: {mip.message}"
    x = np.round(mip.x[:n]).astype(int)
    obj, bound = float(-mip.fun), float(-lp.fun)
    summary = {"OPT_SUFFIX": OPT_SUFFIX, "COHORT": COHORT, "OBJECTIVE": objective, "SOLVER": "HiGHS (scipy) LP + MIP",
               "LP_STATUS": int(lp.status), "MIP_STATUS": int(mip.status), "MIP_MESSAGE": str(mip.message),
               "OBJECTIVE_VALUE": obj, "LP_BOUND": bound, "GAP_VS_LP_BOUND": float((bound - obj) / bound) if bound else 0.0,
               "FRACTIONAL_LP_VARS": int(frac.sum()), "MIP_FREE_TERRITORIES": int(len(free_terr)), "MIP_FREE_ROWS": int(free[:n].sum()),
               "ROWS": int(n), "HCP_TERRITORIES": int(G), "ROSTER_TERRITORIES": int(nt), "MULTI_ROW_DOCTORS": int(nb),
               "SECONDS": builtins.round(time.time() - t0, 1)}
    return r[x == 1].copy(), summary

def describe(res, summary):
    rc = res.TOTAL_F2F
    med_docs = res.loc[rc > 0, "BH_ID"]
    med_new_docs = int(med_docs[~med_docs.isin(HIGH_BH)].nunique())
    by_terr = res[res.TERR_ID != NO_TERR].groupby("TERR_ID").TOTAL_F2F.sum()
    summary.update({"MEDIUM_CALLS": int(rc.sum()), "MEDIUM_DOCTORS_CALLED_NEW": med_new_docs,
                    "MEDIUM_DOC_MIN": int(MEDIUM_DOC_MIN), "MEDIUM_DOC_CAP": int(MEDIUM_DOC_CAP),
                    "HIGH_ROWS": int(len(top_5k_hcp_df_pd)), "HIGH_DOCTORS": int(len(HIGH_BH)),
                    "DOCTORS_CALLED_TOTAL": int(len(HIGH_BH | set(med_docs))), "HCP_MIN": int(HCP_MIN), "HCP_CAP": int(HCP_CAP),
                    "MEDIUM_ROWS_0": int((rc == 0).sum()), "MEDIUM_ROWS_1": int((rc == 1).sum()), "MEDIUM_ROWS_2": int((rc == 2).sum()),
                    "MAX_CALLS_PER_ROSTER_TERRITORY": int(by_terr.max()),
                    "NOT_IN_ROSTER_MEDIUM_CALLS": int(res.loc[res.TERR_ID == NO_TERR, "TOTAL_F2F"].sum()),
                    "NOT_IN_ROSTER_HIGH_ROWS": int((top_5k_hcp_df_pd.TERR_ID == NO_TERR).sum()),
                    "PRED_NBRX_ALL": float(res.PRED_VALUE.sum()),
                    "PRED_NBRX_CALLED": float(res.loc[rc > 0, "PRED_VALUE"].sum())})
    return summary

recommended_result, SUMMARY = solve_global(df_scenarios_pd, OBJECTIVE, OPT_CALLS, MEDIUM_DOC_MIN, MEDIUM_DOC_CAP, TERR_CALL_LIMIT, HIGH_BH)
SUMMARY = describe(recommended_result, SUMMARY)
rc = recommended_result.TOTAL_F2F
print(json.dumps(SUMMARY, indent=1))
assert SUMMARY["MEDIUM_CALLS"] <= OPT_CALLS, "Medium calls above OPT_CALLS"
assert SUMMARY["NOT_IN_ROSTER_MEDIUM_CALLS"] <= NIR_CALL_CAP, "NOT_IN_ROSTER calls above NIR_CALL_CAP"
assert HCP_MIN <= SUMMARY["DOCTORS_CALLED_TOTAL"] <= HCP_CAP, "doctors with a call outside the range"
assert MEDIUM_DOC_MIN <= SUMMARY["MEDIUM_DOCTORS_CALLED_NEW"] <= MEDIUM_DOC_CAP, "Medium doctors outside the range"
assert SUMMARY["MAX_CALLS_PER_ROSTER_TERRITORY"] <= TERR_CALL_LIMIT, "territory call limit exceeded"
assert not recommended_result.duplicated(["PROVIDER_ID", "TERR_ID"]).any(), "more than one scenario for an HCP in a territory"
assert len(recommended_result) == len(df_scenarios_pd[["PROVIDER_ID", "TERR_ID"]].drop_duplicates()), "an HCP x territory lost its scenario"
expect = recommended_result.PRED_VALUE.where((rc > 0) | (OBJECTIVE == "uplift"), 0.0).sum()
assert builtins.abs(expect - SUMMARY["OBJECTIVE_VALUE"]) < 1e-4 * builtins.max(1.0, expect), "objective does not match the plan"
assert SUMMARY["GAP_VS_LP_BOUND"] < 1e-3, "gap to the LP bound above 0.1%"

# COMMAND ----------

# DBTITLE 1,3. Sensitivity: doctor count fixed at 16,500 / 17,000 / 17,500 (information only)
SENS_KEYS = ["OBJECTIVE_VALUE", "LP_BOUND", "GAP_VS_LP_BOUND", "DOCTORS_CALLED_TOTAL", "MEDIUM_ROWS_0", "MEDIUM_ROWS_1",
             "MEDIUM_ROWS_2", "NOT_IN_ROSTER_MEDIUM_CALLS", "PRED_NBRX_ALL", "PRED_NBRX_CALLED", "SECONDS"]
sens_rows = []
for T in SENS:
    k = T - len(HIGH_BH)
    try:   # Strikers: a fixed doctor count can be infeasible under the smaller budget; record it instead of failing
        res_t, s_t = solve_global(df_scenarios_pd, OBJECTIVE, OPT_CALLS, k, k, TERR_CALL_LIMIT, HIGH_BH)
    except AssertionError as e:
        print(f"sensitivity {T:,} doctors: infeasible ({e})")
        sens_rows.append({"COHORT": COHORT, "DOCTORS_FIXED": T, **{key: float("nan") for key in SENS_KEYS}})
        continue
    s_t = describe(res_t, s_t)
    assert s_t["DOCTORS_CALLED_TOTAL"] == T, (T, s_t["DOCTORS_CALLED_TOTAL"])
    sens_rows.append({"COHORT": COHORT, "DOCTORS_FIXED": T, **{key: s_t[key] for key in ["OBJECTIVE_VALUE", "LP_BOUND", "GAP_VS_LP_BOUND",
                      "DOCTORS_CALLED_TOTAL", "MEDIUM_ROWS_0", "MEDIUM_ROWS_1", "MEDIUM_ROWS_2", "NOT_IN_ROSTER_MEDIUM_CALLS",
                      "PRED_NBRX_ALL", "PRED_NBRX_CALLED", "SECONDS"]}})
sens_rows.append({"COHORT": COHORT, "DOCTORS_FIXED": -1, **{key: SUMMARY[key] for key in SENS_KEYS}})
SENS_DF = pd.DataFrame(sens_rows)   # DOCTORS_FIXED = -1 is the saved plan (optimum within the range)
SENS_DF[SENS_KEYS] = SENS_DF[SENS_KEYS].astype(float)
assert not (SENS_DF.loc[SENS_DF.DOCTORS_FIXED > 0, "OBJECTIVE_VALUE"].max() > SUMMARY["OBJECTIVE_VALUE"] * (1 + 1e-3)), "a fixed count beats the range optimum"
display(SENS_DF)

# COMMAND ----------

# DBTITLE 1,4. Save the plan, the solve summary and the sensitivity table
recommended_result["PRESCRIBER_CATEGORY"] = "Medium Prescriber"
top_5k_hcp_df_pd["PRESCRIBER_CATEGORY"] = "High Prescriber"
recommended_result_final = (pd.concat([top_5k_hcp_df_pd, recommended_result], ignore_index=True) if len(top_5k_hcp_df_pd)
                            else recommended_result.reset_index(drop=True).copy())   # Strikers: no High group
assert not recommended_result_final.duplicated(["PROVIDER_ID", "TERR_ID"]).any(), "more than one row per HCP x territory"
recommended_result_final["NBA_HCP_FLAG"] = np.where(recommended_result_final["TOTAL_F2F"] > 0, 1, 0)
recommended_result_final["IN_ROSTER"] = np.where(recommended_result_final["TERR_ID"] == NO_TERR, 0, 1)
total_calls = int(recommended_result_final.TOTAL_F2F.sum())
assert total_calls <= len(top_5k_hcp_df_pd) + OPT_CALLS, total_calls   # Strikers: OPT_CALLS is a maximum
docs = recommended_result_final.loc[recommended_result_final.TOTAL_F2F > 0, "BH_ID"].nunique()
assert HCP_MIN <= docs <= HCP_CAP, docs
print(f"plan calls: {total_calls:,} | doctors with a call: {docs:,}")
n = save_delta(spark.createDataFrame(recommended_result_final), "nbrx_results_after_optimization_w_pred_value_only_existing_writers")
assert n == len(recommended_result_final)
save_delta(spark.createDataFrame(pd.DataFrame([SUMMARY])), "solve_summary")
save_delta(spark.createDataFrame(SENS_DF), "doctor_range_sensitivity")
display(recommended_result_final.groupby(["PRESCRIBER_CATEGORY", "IN_ROSTER", "TOTAL_F2F"])
        .agg(rows=("PROVIDER_ID", "size"), doctors=("BH_ID", "nunique"), pred_nbrx=("PRED_VALUE", "sum")).reset_index())
