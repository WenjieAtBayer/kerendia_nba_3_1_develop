# F2F call plan backtest with the existing-writer top-pred rule, NBA 3.1 (C27 and C28), 18 Dec 2026

*Written:* 18 Dec 2026. Results of the NBA 3.1 F2F plan where the **existing-writer optimizer is replaced by a top-pred rule** (`EW_SELECTION` = top_pred): outside the fixed top 5,000, the 40 existing writers per territory with the highest predicted NBRx (with 1 call) get 1 call each, at most 15,000 calls in total. Everything else is the same as the 18 Dec 2026 target-variable run in `f2f_optimization_results.md` (run 1065961688305288). Section 4 lists what changed from the original methodology.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 463266646740026 (18 Dec 2026, 13:00-13:04 UTC, SUCCESS). Partial run: only tasks 03_01, 03_02, 03_03 for both cohorts (6 tasks, all SUCCESS); 01, 02, 04_xx and 05 were not selected |
| Task runs | `c27_03_01` 78531028671563, `c27_03_02` 112341054741356, `c27_03_03` 458294639324373, `c28_03_01` 741883570358196, `c28_03_02` 117848868312484, `c28_03_03` 348048833574821 |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1_ewtop, `TOP_FIXED_EXISTING_WRITERS` 5000, **`EW_SELECTION` top_pred**, `EW_TERR_CALL_LIMIT` 40, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000 (existing-writer budget 15,000 from `CHANNEL_RULES`), `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`, `LRX_TABLE` V7 (passed but not used for NBRx) |
| Input of 03_01 | `counterfactuals_w_hcp_value` (02 output) copied from `lgb_tweedie_round_B/<cohort>/` into the new folder before the run; it is identical to the copy used by run 1065961688305288 (884,178 rows per cohort, same `PRED_VALUE` sum and writer count) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.1 target variable `kerendia_nba_3_1_volume/notebook_output/target_variable/target_variable` (Delta), filtered on `HCP_COHORT_ID` ending in the cohort, `PROVIDER_ID` '0' removed |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable; 26,953 (C27) / 27,695 (C28) doctors are matched to a territory and enter the plan |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`), `CALL_FLAG` = Called / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_ewtop/<c27/c28>/` ("OUT"): `call_metric_backtest_existing_writers`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `top_5k_hcp_df_only_existing_writers`. New-writer outputs were not rerun: they stay in `lgb_tweedie_round_B_best_v1/` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Fixed top = `PRESCRIBER_CATEGORY` High; top-pred picks = Medium (the label is kept from the optimizer).

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed top existing writers (1 call each) | 5,000 rows (4,774 BH_IDs) | 5,000 rows (4,769 BH_IDs) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Recommended calls, existing writers | 20,000 (5,000 fixed + 15,000 top-pred) | 20,000 (5,000 fixed + 15,000 top-pred) |
| Calls per HCP outside the fixed top | 0 or 1 (no 2-call HCPs) | 0 or 1 (no 2-call HCPs) |
| Max top-pred calls per territory (excl. fixed top) | 40 (178 of 467 territories at 40) | 40 (185 of 467 territories at 40) |
| Recommended calls, new writers (not rerun) | 5,137 (5,065 BH_IDs) | 5,137 (5,065 BH_IDs) |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,571 = 7,571 | 8,420 = 8,420 |

The 15,000-call budget binds: without it, 40 per territory would give about 16,500 calls; the HCPs with the lowest predicted NBRx are dropped. Every HCP in the plan has `IS_EXISTING_WRITER` = true.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls; Group 2 = 1 recommended call, including the fixed top.

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 712 | 46 | 50 | 0.070 | 6.46% |
| NOT CALLED | 6,745 | 165 | 185 | 0.027 | 2.45% |
| **Total** | **7,457** | **211** | **235** | **0.032** | **2.83%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 7,698 | 2,398 | 4,378 | 0.569 | 31.15% |
| NOT CALLED | 11,798 | 2,041 | 2,958 | 0.251 | 17.30% |
| **Total** | **19,496** | **4,439** | **7,336** | **0.376** | **22.77%** |

Group 2 split: fixed top (High) vs top-pred picks (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | CALLED | 2,742 | 1,540 | 3,235 | 1.180 | 56.16% |
| Fixed top | NOT CALLED | 2,032 | 910 | 1,609 | 0.792 | 44.78% |
| Top-pred | CALLED | 4,956 | 858 | 1,143 | 0.231 | 17.31% |
| Top-pred | NOT CALLED | 9,766 | 1,131 | 1,349 | 0.138 | 11.58% |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 987 | 66 | 81 | 0.082 | 6.69% |
| NOT CALLED | 7,218 | 203 | 226 | 0.031 | 2.81% |
| **Total** | **8,205** | **269** | **307** | **0.037** | **3.28%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 8,128 | 2,624 | 4,887 | 0.601 | 32.28% |
| NOT CALLED | 11,362 | 2,167 | 3,226 | 0.284 | 19.07% |
| **Total** | **19,490** | **4,791** | **8,113** | **0.416** | **24.58%** |

Group 2 split: fixed top (High) vs top-pred picks (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | CALLED | 2,866 | 1,661 | 3,671 | 1.281 | 57.96% |
| Fixed top | NOT CALLED | 1,903 | 932 | 1,729 | 0.909 | 48.98% |
| Top-pred | CALLED | 5,262 | 963 | 1,216 | 0.231 | 18.30% |
| Top-pred | NOT CALLED | 9,459 | 1,235 | 1,497 | 0.158 | 13.06% |

## 2. New writers (0 and 1+ recommended calls, by writer type)

Not rerun: the new-writer rule did not change. Numbers are those of run 1065961688305288 (`lgb_tweedie_round_B_best_v1/<cohort>/call_metric_backtest_new_writers_by_calls`), the same as in `f2f_optimization_results.md`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

### C27

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 6,374 | 237 | 275 | 0.043 | 3.72% |
| All new writers | NOT CALLED | 25,683 | 539 | 608 | 0.024 | 2.10% |
| **All new writers** | **Total** | **32,057** | **776** | **883** | **0.028** | **2.42%** |
| Reactivated | CALLED | 2,146 | 95 | 106 | 0.049 | 4.43% |
| Reactivated | NOT CALLED | 12,919 | 279 | 313 | 0.024 | 2.16% |
| **Reactivated** | **Total** | **15,065** | **374** | **419** | **0.028** | **2.48%** |
| Brand new | CALLED | 4,228 | 142 | 169 | 0.040 | 3.36% |
| Brand new | NOT CALLED | 12,764 | 260 | 295 | 0.023 | 2.04% |
| **Brand new** | **Total** | **16,992** | **402** | **464** | **0.027** | **2.37%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,810 | 189 | 243 | 0.134 | 10.44% |
| All new writers | NOT CALLED | 3,255 | 258 | 312 | 0.096 | 7.93% |
| **All new writers** | **Total** | **5,065** | **447** | **555** | **0.110** | **8.83%** |
| Reactivated | CALLED | 1,100 | 120 | 149 | 0.135 | 10.91% |
| Reactivated | NOT CALLED | 2,204 | 168 | 194 | 0.088 | 7.62% |
| **Reactivated** | **Total** | **3,304** | **288** | **343** | **0.104** | **8.72%** |
| Brand new | CALLED | 710 | 69 | 94 | 0.132 | 9.72% |
| Brand new | NOT CALLED | 1,051 | 90 | 118 | 0.112 | 8.56% |
| **Brand new** | **Total** | **1,761** | **159** | **212** | **0.120** | **9.03%** |

### C28

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 6,725 | 241 | 308 | 0.046 | 3.58% |
| All new writers | NOT CALLED | 26,197 | 527 | 597 | 0.023 | 2.01% |
| **All new writers** | **Total** | **32,922** | **768** | **905** | **0.027** | **2.33%** |
| Reactivated | CALLED | 2,269 | 97 | 117 | 0.052 | 4.28% |
| Reactivated | NOT CALLED | 13,242 | 288 | 322 | 0.024 | 2.17% |
| **Reactivated** | **Total** | **15,511** | **385** | **439** | **0.028** | **2.48%** |
| Brand new | CALLED | 4,456 | 144 | 191 | 0.043 | 3.23% |
| Brand new | NOT CALLED | 12,955 | 239 | 275 | 0.021 | 1.84% |
| **Brand new** | **Total** | **17,411** | **383** | **466** | **0.027** | **2.20%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,808 | 183 | 248 | 0.137 | 10.12% |
| All new writers | NOT CALLED | 3,257 | 241 | 280 | 0.086 | 7.40% |
| **All new writers** | **Total** | **5,065** | **424** | **528** | **0.104** | **8.37%** |
| Reactivated | CALLED | 1,117 | 114 | 135 | 0.121 | 10.21% |
| Reactivated | NOT CALLED | 2,257 | 172 | 200 | 0.089 | 7.62% |
| **Reactivated** | **Total** | **3,374** | **286** | **335** | **0.099** | **8.48%** |
| Brand new | CALLED | 691 | 69 | 113 | 0.164 | 9.99% |
| Brand new | NOT CALLED | 1,000 | 69 | 80 | 0.080 | 6.90% |
| **Brand new** | **Total** | **1,691** | **138** | **193** | **0.114** | **8.16%** |

## 3. Change vs the 3.1 optimizer plan and vs NBA 3.0

3.1 optimizer = run 1065961688305288 (`f2f_optimization_results.md`). NBA 3.0 = run 584604444776833 (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md`, outputs `nba_3_0/lgb_tweedie_f583_best_v1_tv/`): NBA 3.0 model with the same job parameters and its own target variable. Change = top-pred - comparison.

| Metric | Cohort | 3.1 optimizer | NBA 3.0 | **3.1 top-pred** | Change vs 3.1 optimizer | Change vs NBA 3.0 |
| --- | --- | --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 26,953 | 26,953 | 26,953 | +0 | +0 |
| Recommended calls, existing writers | C27 | 21,932 | 23,502 | 20,000 | -1,932 (-8.8%) | -3,502 (-14.9%) |
| Group 2 existing writers (HCPs) | C27 | 15,779 | 16,838 | 19,496 | +3,717 (+23.6%) | +2,658 (+15.8%) |
| Group 2 HCPs who wrote | C27 | 3,411 | 4,034 | 4,439 | +1,028 (+30.1%) | +405 (+10.0%) |
| **Group 2 actual NBRx** | C27 | 6,042 | 6,862 | **7,336** | **+1,294 (+21.4%)** | **+474 (+6.9%)** |
| NBRx of the picks outside the fixed top | C27 | 1,198 | 2,198 | 2,492 | +1,294 (+108%) | +294 (+13.4%) |
| Group 2 conversion rate | C27 | 21.62% | 23.96% | 22.77% | +1.15 pts | -1.19 pts |
| Group 1 actual NBRx (left out of the plan) | C27 | 1,529 | 714 | 235 | -1,294 | -479 |
| Existing writers in the plan | C28 | 27,695 | 27,676 | 27,695 | +0 | +19 |
| Recommended calls, existing writers | C28 | 22,046 | 23,520 | 20,000 | -2,046 (-9.3%) | -3,520 (-15.0%) |
| Group 2 existing writers (HCPs) | C28 | 15,866 | 16,833 | 19,490 | +3,624 (+22.8%) | +2,657 (+15.8%) |
| Group 2 HCPs who wrote | C28 | 3,587 | 4,363 | 4,791 | +1,204 (+33.6%) | +428 (+9.8%) |
| **Group 2 actual NBRx** | C28 | 6,609 | 7,655 | **8,113** | **+1,504 (+22.8%)** | **+458 (+6.0%)** |
| NBRx of the picks outside the fixed top | C28 | 1,209 | 2,357 | 2,713 | +1,504 (+124%) | +356 (+15.1%) |
| Group 2 conversion rate | C28 | 22.61% | 25.92% | 24.58% | +1.97 pts | -1.34 pts |
| Group 1 actual NBRx (left out of the plan) | C28 | 1,811 | 867 | 307 | -1,504 | -560 |

* With the same model, the same fixed top and fewer calls, the top-pred rule beats both the 3.1 optimizer and NBA 3.0 on Group 2 actual NBRx in both months. The fixed top is unchanged (4,844 / 5,400 NBRx); the whole gain is in the picks outside it.
* NBRx per HCP and the conversion rate in Group 2 are below NBA 3.0, because the plan reaches more doctors with 1 call each (19.5K vs 16.8K) instead of giving 2 calls to some. Only 3.1% (C27, 235 of 7,571) / 3.6% (C28, 307 of 8,420) of the existing-writer NBRx is left in Group 1 (3.1 optimizer: 20.2% / 21.5%).
* Our test (recommended but not called vs called without a recommendation): 17.30% vs 6.46% (C27) and 19.07% vs 6.69% (C28) wrote Kerendia. The plan clearly picks doctors who write more than the reps' own off-plan picks.

**Where the gain comes from** (simulation on the saved optimizer input of run 1065961688305288, same limits: 40 per territory and 15,000 calls nationally; NBRx of the picks outside the fixed top, C27 / C28):

| Step | HCPs | Actual NBRx |
| --- | --- | --- |
| 3.1 optimizer (0 / 1 / 2 calls, ranked by the predicted call effect) | 11,005 / 11,097 | 1,198 / 1,209 |
| 1 call per HCP, still ranked by the predicted call effect | 14,725 / 14,726 | 1,856 / 1,899 |
| 1 call per HCP, ranked by predicted NBRx (= this run) | 14,722 / 14,721 | 2,492 / 2,713 |

About half of the gain comes from giving 1 call per HCP (more doctors reached; the old plan gave 2 calls to 5,771 / 5,793 HCPs), the other half from ranking by predicted NBRx instead of the predicted call effect. The last simulation row matches this run's output exactly.

## 4. What changed from the original methodology

**Original methodology (3.0 rule, kept in the 3.1 optimizer).** For existing writers outside the fixed top, the optimizer (`run_f2f_optimization`, cvxpy + GLPK) chooses 0, 1 or 2 calls per HCP to maximise the total predicted NBRx (`PRED_VALUE` of scenarios 0 / 1 / 2 calls), with at most 40 calls per territory and a 15,000-call budget applied inside each territory bucket. Because every HCP has a 0-call scenario, this is the same as choosing the HCPs with the largest predicted gain from a call.

**Why it was changed.** In NBA 3.1 the predicted gain from a call is about zero and noisy: the scenario changes only `FLD_INT_F2F_1M/3M/6M/12M`, which carry 0.05% of the model's gain; the predicted gain is 0 or negative for 64% of the optimizer HCPs (mean +0.0003 NBRx) and is not related to actual NBRx (rank correlation -0.05). The optimizer's picks wrote less than a random choice (1,198 vs about 1,369 NBRx in C27). NBA 3.0's predicted gain is positive for 98% of HCPs and grows with the HCP's baseline, so its optimizer behaved like a ranking by predicted NBRx; this is why NBA 3.0 was ahead.

**What changed**

| Item | Original methodology | This run |
| --- | --- | --- |
| Selection outside the fixed top | Optimizer: maximise predicted NBRx over 0 / 1 / 2 calls (picks by predicted call effect) | **Top-pred:** top 40 HCPs per territory by predicted NBRx with 1 call (`PRED_VALUE` of scenario 2; ties by `PROVIDER_ID`) |
| Calls per HCP | 0, 1 or 2 | 0 or 1 (the 2-call scenario is computed but not used) |
| Meaning of `EW_TERR_CALL_LIMIT` (40) | At most 40 optimizer calls per territory | At most 40 HCPs with 1 call per territory |
| Existing-writer budget (15,000) | Applied inside each territory bucket, so it did not bind (16,932 / 17,046 calls) | Applied nationally: the 15,000 HCPs with the highest predicted NBRx are kept |
| New job setting | - | `EW_SELECTION` (optimizer / top_pred; default optimizer, so other runs are unchanged) |
| Code | 03_02 cell 2 calls `run_f2f_optimization` | 03_02 cells 1-2: `EW_SELECTION` widget and `select_top_pred` (same rule as the new-writer `select_top_pred` in 04_02) |
| Unchanged | Model, scenarios (01, 02), fixed top 5,000 (03_01), territory alignment, backtest (03_03), new-writer rule (top 11 per territory) | same |

**Limits**

* The backtest shows that the plan picks doctors who write; it does not show that the calls cause the extra NBRx. The goal of the optimization (calls where a call adds the most) still needs a reliable estimate of the call effect, for example a scenario that also moves `FLD_INT_TOTAL_*`, `FLD_INT_KER_PRIMARY_*` and `FLD_DAYS_SINCE_LAST_INT`, or a separate uplift model.
* The comparison with NBA 3.0 uses each version's own target variable (EW grid NBRx 7,571 vs 7,576 in C27, 8,420 vs 8,522 in C28). NBA 3.0 has not been run with the top-pred rule.
* The plan uses 20,000 calls for existing writers vs 21,932 / 22,046 (3.1 optimizer) and 23,502 / 23,520 (NBA 3.0); the territory capacity including the fixed top has not been checked.
