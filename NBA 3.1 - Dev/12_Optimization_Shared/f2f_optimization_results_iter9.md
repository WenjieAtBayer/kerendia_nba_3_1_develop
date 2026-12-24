# F2F call plan backtest, iteration 9: one global plan of 20,000 calls with an 18,000-doctor cap, uplift (9a) vs captured-NBRx (9b) objective, full-universe backtest, NBA 3.1 (C27 and C28), 21 Dec 2026

*Written:* 21 Dec 2026. Iteration 9 changes the existing-writer plan in four ways compared with iterations 3 to 8:

* **One global optimization per cohort** instead of one problem per territory bucket. **20,000 calls in total**: the top 5,000 rows (High) are fixed at 1 call, and the optimizer places **exactly 15,000** Medium calls. There is **no Low group** and **no 2-call cap**.
* **Doctor cap:** at most **18,000 doctors (BH_ID) with a call**, High included, so Medium may reach 18,000 − 4,786 = 13,214 new doctors. A doctor counts once.
* **Territory limit:** at most **45 Medium calls per roster territory**. The pseudo-territory `NOT_IN_ROSTER` has no limit.
* **Missing doctors join the plan:** existing writers of the universe (`counterfactuals_w_hcp_value`) who are not on the roster get the territory `NOT_IN_ROSTER`. They can enter the top 5,000 and the optimizer, and share the 15,000 calls and the 18,000 doctors. In the backtest they are **always NOT CALLED**, because no rep owns them.

Two objectives were run:

* **9a uplift:** maximize Σ `PRED_VALUE` over all HCPs.
* **9b captured:** maximize `PRED_VALUE` counted only for HCPs with calls > 0.

The backtest tables now cover the **whole universe** (294,726 PROVIDER_IDs = 294,698 doctors), not only the roster. Comparisons: `f2f_optimization_results_iter8.md`, `_iter7.md`, `_iter6.md`.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / runs | Job 76904572586914, now 74 tasks (12 iteration 9 tasks added; other tasks unchanged). **9a: run 276323129640132** (SUCCESS after one repair, see below), only `c27/c28_03_01_iter9a` -> `_03_02_iter9a` -> `_03_03_iter9a`. **9b: run 677402186642889** (SUCCESS), only the `..._iter9b` tasks. Two runs are needed because `OPT_SUFFIX` and `EW_TERR_CALL_LIMIT` are job-level parameters and the job allows 1 concurrent run |
| Task runs | 9a: `c27_03_01` 297595262063193, `c27_03_02` 1089498207493447, `c27_03_03` 178535207868958, `c28_03_01` 949915535430885, `c28_03_02` 196383341328606, `c28_03_03` 988394235964338. 9b: `c27_03_01` 731145399547684, `c27_03_02` 876009766452284, `c27_03_03` 679611075364682, `c28_03_01` 356717053399520, `c28_03_02` 177034675584179, `c28_03_03` 481595032406028 |
| Repair | The first 9a `03_02` attempt failed on the final objective check: `abs` was the Spark function because `00_settings` imports `pyspark.sql.functions *`. Changed to `builtins.abs` (one line) and repaired the run (repair 745276461603695). The solve itself had finished |
| Notebooks | `12_Optimization_Shared/03_01_optimization_input_creation_existing_writers_iter9`, `03_02_optimization_w_pred_value_existing_writer_iter9`, `03_03_capped_existing_writer_alerts_iter9` (new) |
| Job parameters | Same as iteration 8b except `OPT_SUFFIX` **best_v1_iter9a / best_v1_iter9b** and `EW_TERR_CALL_LIMIT` **45**: `RUN_NAME` combined_2026_12_11_new38_prod, `TOP_FIXED_EXISTING_WRITERS` 5000, `EW_SELECTION` optimizer, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000, `SMOKE_HCPS` 0, model `iteration_5_2238/lgb_tweedie/round_B/model_files/`. Task parameters on 03_02: `OBJECTIVE` uplift / captured, `OPT_CALLS` 15000, `HCP_CAP` 18000 |
| Solver | HiGHS via scipy. The LP relaxation is solved first. Then an exact MIP is solved over every territory and doctor that had a fractional LP value, with all other variables fixed to their (integral) LP values. The gap to the LP bound is an upper bound on the distance to the true optimum. A full cvxpy / GLPK MIP over the cohort did not finish in 10-15 minutes in tests |
| Input of 03_01 | `counterfactuals_w_hcp_value`, copied from `lgb_tweedie_round_B_best_v1_iter8/<cohort>/` to the 9a and 9b folders: 884,178 rows per cohort, identical (exceptAll 0 both ways) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx, called | As in iteration 6: `KERENDIA_NBRX` of the NBA 3.1 target variable; called = submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`) |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter9a/<c27/c28>/` and `..._iter9b/`: `existing_writers_missing_from_roster`, `top_5k_...`, `other_counterfactual_...`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `solve_summary`, `call_metric_backtest_existing_writers` (+ `_per_hcp`), `call_metric_backtest_new_writers_full_universe` (+ `_per_hcp`), capped alert list and summary |

"Wrote" = actual NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs. Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (PROVIDER_ID if unmapped). A doctor in several territories takes its highest recommendation, and is High if any of its rows is High. "Roster" = the doctor has at least one row on a roster territory; "missing" = only `NOT_IN_ROSTER`.

### Missing-HCP rules

| Item | Rule | C27 | C28 |
| --- | --- | --- | --- |
| Existing writers missing from the roster | Universe existing writers with no roster row. Reasons: `NO_TERRITORY` (ZIP not aligned) or `NOT_IN_ROSTER` (aligned but absent from the roster). BH_ID from `SOURCE_PROVIDER_BHID_NPI_MAPPING`, else PROVIDER_ID; skipped if the BH_ID is already in the plan (0 cases) | 2,517 doctors (2,208 NOT_IN_ROSTER + 309 NO_TERRITORY), 590 actual NBRx | 2,658 (2,279 + 379), 645 NBRx |
| In the top 5,000 (High) | Ranked together with roster rows by scenario-2 `PRED_VALUE` | 356 rows | 352 rows |
| In the optimizer (Medium) | Same scenarios and doctor cap as roster HCPs; no territory limit | 9a 1,379 calls, 9b 1,214 | 9a 1,372, 9b 1,196 |
| Backtest status | Always NOT CALLED (Group 2 if 1-2 calls recommended, else Group 1). The FACT_CALL status is kept in `ACTUALLY_CALLED_HCPS` and reported under each table | | |
| Non-writers on the roster | Plan of run 1065961688305288 (`lgb_tweedie_round_B_best_v1`, top 11 per territory, 5,137 calls), not rerun | 37,122 doctors | 37,987 |
| Non-writers missing from the roster | 1 call if scenario-2 `PRED_VALUE` >= the median over territories of the lowest pick score (the 11th pick), while total non-writer calls stay within 15,000 (highest kept). Always NOT CALLED | cut-off 0.0569; 577 recommended | cut-off 0.0583; 547 recommended |

## 0. Plan size and rule checks

All values were read back from the saved Delta outputs.

| Check | C27 9a | C27 9b | C28 9a | C28 9b |
| --- | --- | --- | --- | --- |
| Total recommended calls, existing writers | 20,000 | 20,000 | 20,000 | 20,000 |
| High: top 5,000 rows at 1 call (NOT_IN_ROSTER rows) | 5,000 (356), 4,786 doctors | same rows as 9a | 5,000 (352), 4,786 doctors | same rows as 9a |
| Medium calls | 15,000 (roster 13,621, NOT_IN_ROSTER 1,379) | 15,000 (13,786 / 1,214) | 15,000 (13,628 / 1,372) | 15,000 (13,804 / 1,196) |
| Calls to roster / missing doctors | 18,265 / 1,735 | 18,430 / 1,570 | 18,276 / 1,724 | 18,452 / 1,548 |
| Doctors with a call (cap 18,000) | 14,961 | **18,000** (cap binds) | 14,945 | **18,000** |
| Medium doctors with a call (cap 13,214) | 10,175 | 13,214 | 10,159 | 13,214 |
| Medium rows with 0 / 1 / 2 calls | 14,944 / 5,634 / 4,683 | 11,737 / 12,048 / 1,476 | 15,846 / 5,618 / 4,691 | 12,627 / 12,056 / 1,472 |
| Max Medium calls per roster territory (limit 45) | 45 | 45 | 45 | 45 |
| Rows per HCP x territory | 1 (no duplicates) | 1 | 1 | 1 |
| Solver status | Optimal | Optimal | Optimal | Optimal |
| Objective / LP bound | 3,152.21 / 3,152.21 | 2,742.24 / 2,742.64 | 3,399.84 / 3,399.84 | 2,928.46 / 2,928.51 |
| Gap to the LP bound | 0.00003% | 0.015% | 0.00002% | 0.002% |
| Solve time | 13.2 s | 4.5 s | 9.4 s | 4.5 s |
| Objective recomputed from the saved plan | matches | matches | matches | matches |

* **High:** 9a and 9b have the same High doctors (the top 5,000 does not depend on the objective). 4,430 (C27) / 4,434 (C28) of them were also High in iteration 7. The rest are mostly missing writers who now compete for the top 5,000.
* **9a vs 9b picks:** 8,588 (C27) / 8,354 (C28) doctors are called in both plans.
* **How the objectives differ:**
  * 9a (uplift) puts many second calls on fewer doctors (4,683 two-call rows) and leaves the doctor cap unused.
  * 9b (captured) spreads calls over the full 18,000 doctors (1,476 two-call rows).

## 1. Existing writers, whole universe (uncapped)

Source: `<run>/<cohort>/call_metric_backtest_existing_writers_per_hcp`. Group 1 = 0 recommended calls; Group 2 = 1 or 2 calls (High + Medium with calls). Missing doctors are always in the NOT CALLED rows. All existing writers of the universe are included: 29,470 doctors (C27) / 30,353 (C28), with 8,161 / 9,065 actual NBRx. Iterations 3-8 covered only roster doctors (26,953 / 27,695; 7,571 / 8,420 NBRx).

### 1a. Iteration 9b (captured objective)

#### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,316 | 72 | 80 | 0.061 | 5.47% |
| NOT CALLED | 10,154 | 270 | 291 | 0.029 | 2.66% |
| **Total** | **11,470** | **342** | **371** | **0.032** | **2.98%** |

Of which missing from the roster (always NOT CALLED): 1,084 doctors, 21 wrote, 22 NBRx. 71 of them were actually called in the prediction month.

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 7,094 | 2,372 | 4,348 | 0.613 | 33.44% |
| NOT CALLED | 10,906 | 2,316 | 3,442 | 0.316 | 21.24% |
| **Total** | **18,000** | **4,688** | **7,790** | **0.433** | **26.04%** |

Of which missing from the roster (always NOT CALLED): 1,433 doctors, 359 wrote, 568 NBRx. 532 of them were actually called in the prediction month. Roster only: 16,567 doctors, 4,329 wrote, 7,222 NBRx (26.13%).

Split by prescriber category, recommended calls and roster status

| Segment | Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | roster | CALLED | 2,577 | 1,477 | 3,152 | 1.223 | 57.31% |
| High (fixed top) | 1 | roster | NOT CALLED | 1,853 | 865 | 1,546 | 0.834 | 46.68% |
| High (fixed top) | 1 | missing | NOT CALLED | 356 | 188 | 362 | 1.017 | 52.81% |
| **High (fixed top)** | **all** | **all** | **Total** | **4,786** | **2,530** | **5,060** | **1.057** | **52.86%** |
| Medium (optimizer) | 0 | roster | CALLED | 1,316 | 72 | 80 | 0.061 | 5.47% |
| Medium (optimizer) | 0 | roster | NOT CALLED | 9,070 | 249 | 269 | 0.030 | 2.75% |
| Medium (optimizer) | 0 | missing | NOT CALLED | 1,084 | 21 | 22 | 0.020 | 1.94% |
| Medium (optimizer) | 1 | roster | CALLED | 4,093 | 841 | 1,128 | 0.276 | 20.55% |
| Medium (optimizer) | 1 | roster | NOT CALLED | 6,707 | 1,001 | 1,220 | 0.182 | 14.92% |
| Medium (optimizer) | 1 | missing | NOT CALLED | 940 | 156 | 188 | 0.200 | 16.60% |
| Medium (optimizer) | 2 | roster | CALLED | 424 | 54 | 68 | 0.160 | 12.74% |
| Medium (optimizer) | 2 | roster | NOT CALLED | 913 | 91 | 108 | 0.118 | 9.97% |
| Medium (optimizer) | 2 | missing | NOT CALLED | 137 | 15 | 18 | 0.131 | 10.95% |
| **Medium (optimizer)** | **all** | **all** | **Total** | **24,684** | **2,500** | **3,101** | **0.126** | **10.13%** |

#### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,617 | 109 | 132 | 0.082 | 6.74% |
| NOT CALLED | 10,736 | 348 | 387 | 0.036 | 3.24% |
| **Total** | **12,353** | **457** | **519** | **0.042** | **3.70%** |

Of which missing from the roster (always NOT CALLED): 1,237 doctors, 39 wrote, 47 NBRx. 44 of them were actually called in the prediction month.

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 7,498 | 2,581 | 4,836 | 0.645 | 34.42% |
| NOT CALLED | 10,502 | 2,424 | 3,710 | 0.353 | 23.08% |
| **Total** | **18,000** | **5,005** | **8,546** | **0.475** | **27.81%** |

Of which missing from the roster (always NOT CALLED): 1,421 doctors, 363 wrote, 598 NBRx. 266 of them were actually called in the prediction month. Roster only: 16,579 doctors, 4,642 wrote, 7,948 NBRx (28.00%).

Split by prescriber category, recommended calls and roster status

| Segment | Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | roster | CALLED | 2,683 | 1,598 | 3,583 | 1.335 | 59.56% |
| High (fixed top) | 1 | roster | NOT CALLED | 1,751 | 882 | 1,660 | 0.948 | 50.37% |
| High (fixed top) | 1 | missing | NOT CALLED | 352 | 188 | 381 | 1.082 | 53.41% |
| **High (fixed top)** | **all** | **all** | **Total** | **4,786** | **2,668** | **5,624** | **1.175** | **55.75%** |
| Medium (optimizer) | 0 | roster | CALLED | 1,617 | 109 | 132 | 0.082 | 6.74% |
| Medium (optimizer) | 0 | roster | NOT CALLED | 9,499 | 309 | 340 | 0.036 | 3.25% |
| Medium (optimizer) | 0 | missing | NOT CALLED | 1,237 | 39 | 47 | 0.038 | 3.15% |
| Medium (optimizer) | 1 | roster | CALLED | 4,360 | 912 | 1,162 | 0.267 | 20.92% |
| Medium (optimizer) | 1 | roster | NOT CALLED | 6,440 | 1,073 | 1,323 | 0.205 | 16.66% |
| Medium (optimizer) | 1 | missing | NOT CALLED | 942 | 163 | 204 | 0.217 | 17.30% |
| Medium (optimizer) | 2 | roster | CALLED | 455 | 71 | 91 | 0.200 | 15.60% |
| Medium (optimizer) | 2 | roster | NOT CALLED | 890 | 106 | 129 | 0.145 | 11.91% |
| Medium (optimizer) | 2 | missing | NOT CALLED | 127 | 12 | 13 | 0.102 | 9.45% |
| **Medium (optimizer)** | **all** | **all** | **Total** | **25,567** | **2,794** | **3,441** | **0.135** | **10.93%** |

### 1b. Iteration 9a (uplift objective)

The High rows are the same as in 9b.

#### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,074 | 778 | 1,039 | 0.255 | 19.10% |
| NOT CALLED | 10,435 | 1,046 | 1,244 | 0.119 | 10.02% |
| **Total** | **14,509** | **1,824** | **2,283** | **0.157** | **12.57%** |

Of which missing from the roster (always NOT CALLED): 1,175 doctors, 143 wrote, 175 NBRx. 297 of them were actually called in the prediction month.

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,336 | 1,666 | 3,389 | 0.782 | 38.42% |
| NOT CALLED | 10,625 | 1,540 | 2,489 | 0.234 | 14.49% |
| **Total** | **14,961** | **3,206** | **5,878** | **0.393** | **21.43%** |

Of which missing from the roster (always NOT CALLED): 1,342 doctors, 237 wrote, 415 NBRx. 306 of them were actually called in the prediction month. Roster only: 13,619 doctors, 2,969 wrote, 5,463 NBRx (21.80%).

| Segment | Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|---|
| **High (fixed top)** | **all** | **all** | **Total** | **4,786** | **2,530** | **5,060** | **1.057** | **52.86%** |
| Medium (optimizer) | 0 | roster | CALLED | 4,074 | 778 | 1,039 | 0.255 | 19.10% |
| Medium (optimizer) | 0 | roster | NOT CALLED | 9,260 | 903 | 1,069 | 0.115 | 9.75% |
| Medium (optimizer) | 0 | missing | NOT CALLED | 1,175 | 143 | 175 | 0.149 | 12.17% |
| Medium (optimizer) | 1 | roster | CALLED | 850 | 104 | 126 | 0.148 | 12.24% |
| Medium (optimizer) | 1 | roster | NOT CALLED | 4,108 | 256 | 313 | 0.076 | 6.23% |
| Medium (optimizer) | 1 | missing | NOT CALLED | 593 | 26 | 26 | 0.044 | 4.38% |
| Medium (optimizer) | 2 | roster | CALLED | 909 | 85 | 111 | 0.122 | 9.35% |
| Medium (optimizer) | 2 | roster | NOT CALLED | 3,322 | 182 | 215 | 0.065 | 5.48% |
| Medium (optimizer) | 2 | missing | NOT CALLED | 393 | 23 | 27 | 0.069 | 5.85% |
| **Medium (optimizer)** | **all** | **all** | **Total** | **24,684** | **2,500** | **3,101** | **0.126** | **10.13%** |

#### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,496 | 877 | 1,121 | 0.249 | 19.51% |
| NOT CALLED | 10,912 | 1,200 | 1,470 | 0.135 | 11.00% |
| **Total** | **15,408** | **2,077** | **2,591** | **0.168** | **13.48%** |

Of which missing from the roster (always NOT CALLED): 1,315 doctors, 158 wrote, 203 NBRx. 150 of them were actually called in the prediction month.

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,619 | 1,813 | 3,847 | 0.833 | 39.25% |
| NOT CALLED | 10,326 | 1,572 | 2,627 | 0.254 | 15.22% |
| **Total** | **14,945** | **3,385** | **6,474** | **0.433** | **22.65%** |

Of which missing from the roster (always NOT CALLED): 1,343 doctors, 244 wrote, 442 NBRx. 160 of them were actually called in the prediction month. Roster only: 13,602 doctors, 3,141 wrote, 6,032 NBRx (23.09%).

| Segment | Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|---|
| **High (fixed top)** | **all** | **all** | **Total** | **4,786** | **2,668** | **5,624** | **1.175** | **55.75%** |
| Medium (optimizer) | 0 | roster | CALLED | 4,496 | 877 | 1,121 | 0.249 | 19.51% |
| Medium (optimizer) | 0 | roster | NOT CALLED | 9,597 | 1,042 | 1,267 | 0.132 | 10.86% |
| Medium (optimizer) | 0 | missing | NOT CALLED | 1,315 | 158 | 203 | 0.154 | 12.02% |
| Medium (optimizer) | 1 | roster | CALLED | 917 | 114 | 137 | 0.149 | 12.43% |
| Medium (optimizer) | 1 | roster | NOT CALLED | 4,017 | 262 | 307 | 0.076 | 6.52% |
| Medium (optimizer) | 1 | missing | NOT CALLED | 610 | 33 | 37 | 0.061 | 5.41% |
| Medium (optimizer) | 2 | roster | CALLED | 1,019 | 101 | 127 | 0.125 | 9.91% |
| Medium (optimizer) | 2 | roster | NOT CALLED | 3,215 | 184 | 218 | 0.068 | 5.72% |
| Medium (optimizer) | 2 | missing | NOT CALLED | 381 | 23 | 24 | 0.063 | 6.04% |
| **Medium (optimizer)** | **all** | **all** | **Total** | **25,567** | **2,794** | **3,441** | **0.135** | **10.93%** |

The High split by roster status is the same as in 1a.

## 2. Distribution of 0 / 1 / 2 recommended calls (existing writers)

Rows = HCP x territory rows of the plan (High + Medium). Doctors = BH_ID with its highest recommendation, over the whole existing-writer universe.

| Run | Cohort | Unit | 0 calls | 1 call | 2 calls | Total | Recommended calls |
|---|---|---|---|---|---|---|---|
| 9a | C27 | Rows (plan) | 14,944 (49.4%) | 10,634 (35.1%) | 4,683 (15.5%) | 30,261 | 20,000 |
| 9a | C27 | Doctors (BH_ID) | 14,509 (49.2%) | 10,337 (35.1%) | 4,624 (15.7%) | 29,470 | |
| 9a | C28 | Rows (plan) | 15,846 (50.9%) | 10,618 (34.1%) | 4,691 (15.1%) | 31,155 | 20,000 |
| 9a | C28 | Doctors (BH_ID) | 15,408 (50.8%) | 10,330 (34.0%) | 4,615 (15.2%) | 30,353 | |
| 9b | C27 | Rows (plan) | 11,737 (38.8%) | 17,048 (56.3%) | 1,476 (4.9%) | 30,261 | 20,000 |
| 9b | C27 | Doctors (BH_ID) | 11,470 (38.9%) | 16,526 (56.1%) | 1,474 (5.0%) | 29,470 | |
| 9b | C28 | Rows (plan) | 12,627 (40.5%) | 17,056 (54.7%) | 1,472 (4.7%) | 31,155 | 20,000 |
| 9b | C28 | Doctors (BH_ID) | 12,353 (40.7%) | 16,528 (54.5%) | 1,472 (4.8%) | 30,353 | |

For comparison, iteration 8b doctors 0 / 1 / 2 (roster only): 12,026 / 13,469 / 1,458 (C27) and 12,422 / 13,822 / 1,451 (C28).

**Predicted vs actual, Medium rows with calls** (`PRED_VALUE` of the chosen scenario vs the row's actual NBRx):

| Run | C27 rows | C27 predicted | C27 actual | C28 rows | C28 predicted | C28 actual |
| --- | --- | --- | --- | --- | --- | --- |
| 9a | 10,317 | 865 | 835 | 10,309 | 898 | 871 |
| 9b | 13,524 | 2,742 | 2,803 | 13,528 | 2,928 | 3,009 |

## 3. Non-writers, whole universe (0 and 1 recommended calls)

Source: `<run>/<cohort>/call_metric_backtest_new_writers_full_universe_per_hcp`; identical in 9a and 9b (checked). The roster plan is run 1065961688305288 (not rerun). Missing non-writers follow the rule in "Missing-HCP rules" and are always NOT CALLED. Recommended non-writer calls: 5,642 (C27) / 5,612 (C28) <= 15,000.

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,374 | 238 | 276 | 0.043 | 3.73% |
| NOT CALLED | 253,218 | 1,328 | 1,444 | 0.006 | 0.52% |
| **Total** | **259,592** | **1,566** | **1,720** | **0.007** | **0.60%** |

Of which missing from the roster: 227,535 doctors, 789 wrote, 836 NBRx. 5,714 of them were actually called.

**Group 2: Recommended Calls = 1**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,810 | 189 | 243 | 0.134 | 10.44% |
| NOT CALLED | 3,832 | 303 | 370 | 0.097 | 7.91% |
| **Total** | **5,642** | **492** | **613** | **0.109** | **8.72%** |

Of which missing from the roster: 577 doctors, 45 wrote, 58 NBRx. 198 of them were actually called.

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,725 | 241 | 308 | 0.046 | 3.58% |
| NOT CALLED | 252,014 | 1,182 | 1,300 | 0.005 | 0.47% |
| **Total** | **258,739** | **1,423** | **1,608** | **0.006** | **0.55%** |

Of which missing from the roster: 225,817 doctors, 655 wrote, 703 NBRx. 5,202 of them were actually called.

**Group 2: Recommended Calls = 1**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,808 | 183 | 248 | 0.137 | 10.12% |
| NOT CALLED | 3,804 | 286 | 333 | 0.088 | 7.52% |
| **Total** | **5,612** | **469** | **581** | **0.104** | **8.36%** |

Of which missing from the roster: 547 doctors, 45 wrote, 53 NBRx. 83 of them were actually called.

### Universe reconciliation

| Item | C27 | C28 |
| --- | --- | --- |
| Universe PROVIDER_IDs (`counterfactuals_w_hcp_value`) | 294,726 (29,471 existing + 265,255 non-writers) | 294,726 (30,354 + 264,372) |
| Universe doctors (BH_ID) | 294,698 (29,470 + 265,236, 8 doctors in both) | 294,698 (30,353 + 264,353, 8 in both) |
| Existing-writer grid + non-writer grid | 29,470 + 265,234 = 294,704 | 30,353 + 264,351 = 294,704 |
| Doctors in both grids | 6 (0 calls and 0 NBRx on the non-writer side) | 6 |
| Distinct doctors in the grids | **294,698** (= universe) | **294,698** |
| Missing HCPs in a CALLED row | 0 | 0 |

The reconciliation uses the 294,726 PROVIDER_IDs of `counterfactuals_w_hcp_value`. The universe parquet has 294,727 rows; the 1-row difference was not investigated in this iteration.

## 4. Change vs iterations 8b, 7 and 6, the 3.1 optimizer plan, the 3.1 top-pred plan and NBA 3.0

Baselines: 3.1 optimizer = run 1065961688305288, 3.1 top-pred = run 463266646740026, NBA 3.0 = run 584604444776833, iteration 6 = run 36433472141445, iteration 7 = run 135804296168086, iteration 8b = run 17858151969288. **The baselines cover roster doctors only**, so the fair comparison is the "roster only" row of iteration 9. Change = iteration 9b − comparison.

| Metric | Cohort | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | Iteration 6 | Iteration 7 | Iteration 8b | Iteration 9a (uplift) | **Iteration 9b (captured)** | 9b vs 9a | 9b vs 3.1 optimizer | 9b vs 3.1 top-pred | 9b vs NBA 3.0 | 9b vs iteration 6 | 9b vs iteration 7 | 9b vs iteration 8b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Recommended calls, existing writers | C27 | 21,932 | 20,000 | 23,502 | 16,993 | 19,887 | 16,829 | 20,000 | **20,000** | +0 | -1,932 (-8.8%) | +0 (+0.0%) | -3,502 (-14.9%) | +3,007 (+17.7%) | +113 (+0.6%) | +3,171 (+18.8%) |
| Group 2 existing writers (HCPs), all | C27 | 15,779 | 19,496 | 16,838 | 14,162 | 17,008 | 14,927 | 14,961 | **18,000** | +3,039 (+20.3%) | +2,221 (+14.1%) | -1,496 (-7.7%) | +1,162 (+6.9%) | +3,838 (+27.1%) | +992 (+5.8%) | +3,073 (+20.6%) |
| Group 2 existing writers (HCPs), roster only | C27 | 15,779 | 19,496 | 16,838 | 14,162 | 17,008 | 14,927 | 13,619 | **16,567** | +2,948 (+21.6%) | +788 (+5.0%) | -2,929 (-15.0%) | -271 (-1.6%) | +2,405 (+17.0%) | -441 (-2.6%) | +1,640 (+11.0%) |
| Group 2 HCPs who wrote, all | C27 | 3,411 | 4,439 | 4,034 | 3,516 | 3,519 | 3,637 | 3,206 | **4,688** | +1,482 (+46.2%) | +1,277 (+37.4%) | +249 (+5.6%) | +654 (+16.2%) | +1,172 (+33.3%) | +1,169 (+33.2%) | +1,051 (+28.9%) |
| Group 2 HCPs who wrote, roster only | C27 | 3,411 | 4,439 | 4,034 | 3,516 | 3,519 | 3,637 | 2,969 | **4,329** | +1,360 (+45.8%) | +918 (+26.9%) | -110 (-2.5%) | +295 (+7.3%) | +813 (+23.1%) | +810 (+23.0%) | +692 (+19.0%) |
| **Group 2 actual NBRx, all** | C27 | 6,042 | 7,336 | 6,862 | 6,186 | 6,177 | 6,338 | 5,878 | **7,790** | **+1,912 (+32.5%)** | **+1,748 (+28.9%)** | **+454 (+6.2%)** | **+928 (+13.5%)** | **+1,604 (+25.9%)** | **+1,613 (+26.1%)** | **+1,452 (+22.9%)** |
| **Group 2 actual NBRx, roster only** | C27 | 6,042 | 7,336 | 6,862 | 6,186 | 6,177 | 6,338 | 5,463 | **7,222** | **+1,759 (+32.2%)** | **+1,180 (+19.5%)** | **-114 (-1.6%)** | **+360 (+5.2%)** | **+1,036 (+16.7%)** | **+1,045 (+16.9%)** | **+884 (+13.9%)** |
| NBRx of the picks outside the fixed top, all | C27 | 1,198 | 2,492 | 2,198 | 1,342 | 1,333 | 1,494 | 818 | **2,730** | +1,912 | +1,532 | +238 | +532 | +1,388 | +1,397 | +1,236 |
| Group 2 conversion rate, all | C27 | 21.62% | 22.77% | 23.96% | 24.83% | 20.69% | 24.37% | 21.43% | **26.04%** | +4.62 pts | +4.42 pts | +3.27 pts | +2.08 pts | +1.21 pts | +5.35 pts | +1.67 pts |
| Group 2 conversion rate, roster only | C27 | 21.62% | 22.77% | 23.96% | 24.83% | 20.69% | 24.37% | 21.80% | **26.13%** | +4.33 pts | +4.51 pts | +3.36 pts | +2.17 pts | +1.30 pts | +5.44 pts | +1.76 pts |
| Group 1 actual NBRx (left out of the plan), all | C27 | 1,529 | 235 | 714 | 1,385 | 1,394 | 1,233 | 2,283 | **371** | -1,912 | -1,158 | +136 | -343 | -1,014 | -1,023 | -862 |
| Recommended calls, existing writers | C28 | 22,046 | 20,000 | 23,520 | 17,324 | 20,173 | 17,184 | 20,000 | **20,000** | +0 | -2,046 (-9.3%) | +0 (+0.0%) | -3,520 (-15.0%) | +2,676 (+15.4%) | -173 (-0.9%) | +2,816 (+16.4%) |
| Group 2 existing writers (HCPs), all | C28 | 15,866 | 19,490 | 16,833 | 14,472 | 17,280 | 15,273 | 14,945 | **18,000** | +3,055 (+20.4%) | +2,134 (+13.5%) | -1,490 (-7.6%) | +1,167 (+6.9%) | +3,528 (+24.4%) | +720 (+4.2%) | +2,727 (+17.9%) |
| Group 2 existing writers (HCPs), roster only | C28 | 15,866 | 19,490 | 16,833 | 14,472 | 17,280 | 15,273 | 13,602 | **16,579** | +2,977 (+21.9%) | +713 (+4.5%) | -2,911 (-14.9%) | -254 (-1.5%) | +2,107 (+14.6%) | -701 (-4.1%) | +1,306 (+8.6%) |
| Group 2 HCPs who wrote, all | C28 | 3,587 | 4,791 | 4,363 | 3,768 | 3,742 | 3,896 | 3,385 | **5,005** | +1,620 (+47.9%) | +1,418 (+39.5%) | +214 (+4.5%) | +642 (+14.7%) | +1,237 (+32.8%) | +1,263 (+33.8%) | +1,109 (+28.5%) |
| Group 2 HCPs who wrote, roster only | C28 | 3,587 | 4,791 | 4,363 | 3,768 | 3,742 | 3,896 | 3,141 | **4,642** | +1,501 (+47.8%) | +1,055 (+29.4%) | -149 (-3.1%) | +279 (+6.4%) | +874 (+23.2%) | +900 (+24.1%) | +746 (+19.1%) |
| **Group 2 actual NBRx, all** | C28 | 6,609 | 8,113 | 7,655 | 6,850 | 6,805 | 7,008 | 6,474 | **8,546** | **+2,072 (+32.0%)** | **+1,937 (+29.3%)** | **+433 (+5.3%)** | **+891 (+11.6%)** | **+1,696 (+24.8%)** | **+1,741 (+25.6%)** | **+1,538 (+21.9%)** |
| **Group 2 actual NBRx, roster only** | C28 | 6,609 | 8,113 | 7,655 | 6,850 | 6,805 | 7,008 | 6,032 | **7,948** | **+1,916 (+31.8%)** | **+1,339 (+20.3%)** | **-165 (-2.0%)** | **+293 (+3.8%)** | **+1,098 (+16.0%)** | **+1,143 (+16.8%)** | **+940 (+13.4%)** |
| NBRx of the picks outside the fixed top, all | C28 | 1,209 | 2,713 | 2,357 | 1,450 | 1,405 | 1,608 | 850 | **2,922** | +2,072 | +1,713 | +209 | +565 | +1,472 | +1,517 | +1,314 |
| Group 2 conversion rate, all | C28 | 22.61% | 24.58% | 25.92% | 26.04% | 21.66% | 25.51% | 22.65% | **27.81%** | +5.16 pts | +5.20 pts | +3.23 pts | +1.89 pts | +1.77 pts | +6.15 pts | +2.30 pts |
| Group 2 conversion rate, roster only | C28 | 22.61% | 24.58% | 25.92% | 26.04% | 21.66% | 25.51% | 23.09% | **28.00%** | +4.91 pts | +5.39 pts | +3.42 pts | +2.08 pts | +1.96 pts | +6.34 pts | +2.49 pts |
| Group 1 actual NBRx (left out of the plan), all | C28 | 1,811 | 307 | 867 | 1,570 | 1,615 | 1,412 | 2,591 | **519** | -2,072 | -1,292 | +212 | -348 | -1,051 | -1,096 | -893 |

The baselines' "all" and "roster only" values are the same number (roster only). Group 1 NBRx of iteration 9 also includes the missing doctors, so it is not directly comparable with the baselines.

* **9b (captured) is the better objective.** With the same 20,000 calls and the same High rows, 9b has **+1,912 / +2,072 Group 2 NBRx vs 9a** and +4.6 / +5.2 pts conversion. The reason is how 9a counts value:
  * 9a maximizes total predicted NBRx over all HCPs, including HCPs left at 0 calls. It therefore picks rows where a call adds the most *predicted increment*, often second calls on low-value doctors (4,683 two-call rows).
  * Many high-value doctors stay at 0 calls, so 9a's Group 1 holds 2,283 / 2,591 NBRx.
  * 9b counts only called HCPs. It fills the 18,000-doctor cap with the highest predicted writers.
* **Roster-only 9b vs the baselines:**
  * The **highest Group 2 NBRx of all optimizer iterations**: 7,222 / 7,948, i.e. +884 / +940 vs iteration 8b and +1,036 / +1,098 vs iteration 6, for 3,171 / 2,816 more calls than 8b.
  * Vs the 3.1 optimizer: +1,180 / +1,339 NBRx with about 2,000 fewer calls.
  * Vs NBA 3.0: +360 / +293 with about 3,500 fewer calls.
  * Vs 3.1 top-pred at the same 20,000 calls: still **-114 / -165 (about -2%)**. 9b gives 1,433 / 1,421 Group 2 places and about 1,570 calls to doctors missing from the roster; on the roster it reaches about 2,900 fewer doctors than top-pred.
* **Including missing doctors** (all), 9b has +454 / +433 Group 2 NBRx vs 3.1 top-pred. Missing doctors in Group 2 wrote 568 / 598 NBRx without a rep. This shows the model ranks them well, not that a call reaches them.
* **Predictions match actuals** for the Medium picks: 9b predicted 2,742 / 2,928 vs actual 2,803 / 3,009; 9a 865 / 898 vs 835 / 871.
* **Our test (roster only): recommended but not called vs called without a recommendation.**
  * 9b: 20.66% vs 5.47% (C27) and 22.70% vs 6.74% (C28) wrote.
  * 9a: 14.04% vs 19.10% and 14.78% vs 19.51%.
  * Iteration 8b: 17.77% vs 16.33% and 18.98% vs 17.60%.
  * In 9b, the doctors left out of the plan write rarely, even when a rep calls them.

## 5. What changed from iteration 8b

| Item | Iteration 8b | Iteration 9 |
| --- | --- | --- |
| Calls | 5,000 fixed + optimizer up to 43 per territory; 16,829 / 17,184 in total | **exactly 20,000** (5,000 fixed + 15,000 optimizer) |
| Groups | High + Medium + Low (bottom 5,000 fixed at 0) | **High + Medium; no Low group** |
| Optimization | one problem per territory bucket (466 buckets) | **one global problem per cohort** (HiGHS LP + exact MIP on the fractional part) |
| Doctor cap | none | **at most 18,000 doctors with a call** (High included) |
| Calls per territory | at most 43 | **at most 45** per roster territory; `NOT_IN_ROSTER` unlimited |
| 2-call limit | at most 1,500 rows, split by bucket | **none** |
| Objective | uplift (sum of `PRED_VALUE` over all rows) | **9a uplift, 9b captured** (`PRED_VALUE` of called HCPs only) |
| Missing existing writers | not in the plan or the backtest | **in the top 5,000 and the optimizer** as `NOT_IN_ROSTER`; always NOT CALLED in the backtest |
| Backtest scope | roster doctors only | **whole universe** (existing writers and non-writers), roster / missing split |
| Non-writers | roster plan of run 1065961688305288 | same roster plan, plus missing non-writers by the median cut-off rule (577 / 547 recommended) |
| Notebooks / job | iter8 / iter8b notebooks; 62 tasks | new `03_01_..._iter9`, `03_02_..._iter9`, `03_03_..._iter9`; 12 tasks added (74) |
| Unchanged | | model, scenarios, territory alignment, backtest definitions, new-writer roster plan |

**Limits**

* About 1,550-1,750 of the 20,000 calls (8-9%) go to doctors missing from the roster. No rep can make them unless these doctors are assigned to territories, so the roster-only plan uses about 18,300-18,450 calls.
* The MIP is exact only over the fractional part of the LP. The reported gap to the LP bound (at most 0.015%) bounds the loss vs the true optimum.
* The 9b result depends on the 18,000-doctor cap, which binds. Another cap would give another plan.
* The non-writer rule for missing doctors (median cut-off) is a simple assumption; non-writers were not re-optimized.
* One-month backtest per cohort (Sep / Oct 2026). Gains of a few percent (for example 9b vs top-pred) may be noise.
* The backtest shows which doctors the plan picks and how much they wrote; it does not show that the calls cause the extra NBRx.
* The comparison with NBA 3.0 uses each version's own target variable.
