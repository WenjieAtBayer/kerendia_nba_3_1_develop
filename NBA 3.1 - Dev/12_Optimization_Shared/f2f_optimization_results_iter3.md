# F2F call plan backtest, iteration 3: High / Medium / Low existing writers, NBA 3.1 (C27 and C28), 21 Dec 2026

*Written:* 21 Dec 2026. Iteration 3 splits the existing writers into three groups: **High** = top 5,000 rows by predicted NBRx with 1 call, fixed at 1 call (as before); **Low** = from the remaining rows, the bottom 5,000 rows by predicted NBRx with 0 calls (scenario 1), fixed at 0 calls (new); **Medium** = all others, sent to the optimizer (0 / 1 / 2 calls, same settings as run 1065961688305288). Everything else is the same as the 18 Dec 2026 target-variable run in `f2f_optimization_results.md`. New writers were not rerun.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 102718580447870 (21 Dec 2026, SUCCESS). Partial run: only the 6 new tasks `c27/c28_03_01_iter3`, `_03_02_iter3`, `_03_03_iter3`; the 20 original tasks were not selected and are unchanged. A first attempt (run 590277838498569) failed in 03_01_iter3 on a check (`min` overwritten by the PySpark `min` from `%run`); fixed with `builtins.min`, no logic change |
| Task runs | `c27_03_01_iter3` 969978907359, `c27_03_02_iter3` 669633517241388, `c27_03_03_iter3` 990564929606868, `c28_03_01_iter3` 387534848243754, `c28_03_02_iter3` 428802421531287, `c28_03_03_iter3` 619975835058471 |
| Notebooks | `12_Optimization_Shared/03_01_optimization_input_creation_existing_writers_iter3`, `03_02_optimization_w_pred_value_existing_writer_iter3`, `03_03_capped_existing_writer_alerts_iter3` |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1_iter3, `TOP_FIXED_EXISTING_WRITERS` 5000, `BOTTOM_FIXED_EXISTING_WRITERS` 5000 (notebook default, new widget in 03_01_iter3), `EW_SELECTION` optimizer, `EW_TERR_CALL_LIMIT` 40, existing-writer budget 15,000 (`CHANNEL_RULES`, applied inside each territory bucket), `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000, `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`, `LRX_TABLE` V7 (passed but not used for NBRx) |
| Input of 03_01 | `counterfactuals_w_hcp_value` (02 output of run 1065961688305288) copied from `lgb_tweedie_round_B_best_v1/<cohort>/` into the new folder before the run: 884,178 rows per cohort, same `PRED_VALUE` sum (30,121.3 C27, 31,717.2 C28) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.1 target variable (`kerendia_nba_3_1_volume/notebook_output/target_variable/target_variable`), filtered on the cohort, `PROVIDER_ID` '0' removed |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable; 26,953 (C27) / 27,695 (C28) doctors are matched to a territory and enter the plan |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`), `CALL_FLAG` = Called / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter3/<c27/c28>/` ("OUT"): `top_5k_hcp_df_only_existing_writers`, **`bottom_5k_hcp_df_only_existing_writers`** (new), `other_counterfactual_hcp_df_only_existing_writers`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `call_metric_backtest_existing_writers`, capped list and summary. New-writer outputs stay in `lgb_tweedie_round_B_best_v1/` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation; its category is High if any territory is High, else Medium if any is Medium, else Low). As for the fixed top, all rows of a Low `PROVIDER_ID` leave the optimizer input.

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| High: fixed top existing writers (1 call each) | 5,000 rows (4,774 BH_IDs) | 5,000 rows (4,769 BH_IDs) |
| Low: fixed bottom existing writers (0 calls each) | 5,000 rows (4,934 BH_IDs); max predicted NBRx 0.027 | 5,000 rows (4,941 BH_IDs); max predicted NBRx 0.026 |
| Medium: optimizer rows with 0 / 1 / 2 calls | 7,983 / 4,275 / 5,486 | 8,506 / 4,447 / 5,544 |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Recommended calls, existing writers | 20,247 (5,000 fixed + 15,247 optimizer) | 20,535 (5,000 fixed + 15,535 optimizer) |
| Max optimizer calls per territory (Medium) | 40 (185 of 467 territories at 40) | 40 (205 of 467 territories at 40) |
| Rows per HCP x territory | 1 (no duplicates) | 1 (no duplicates) |
| Recommended calls, new writers (not rerun) | 5,137 (5,065 BH_IDs) | 5,137 (5,065 BH_IDs) |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,571 = 7,571 | 8,420 = 8,420 |

The plan has the same doctors as run 1065961688305288 (same grid totals: 26,953 / 27,695 HCPs, 4,650 / 5,060 who wrote, 7,571 / 8,420 NBRx). The optimizer uses 15,247 / 15,535 calls vs 16,932 / 17,046 before: the Low doctors no longer take territory capacity, and the 40-per-territory limit still binds in 185 / 205 territories.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls (Low + Medium with 0 calls); Group 2 = 1 or more (High + Medium with 1 or 2 calls).

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,588 | 438 | 577 | 0.223 | 16.92% |
| NOT CALLED | 9,978 | 683 | 798 | 0.080 | 6.85% |
| **Total** | **12,566** | **1,121** | **1,375** | **0.109** | **8.92%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,822 | 2,006 | 3,851 | 0.661 | 34.46% |
| NOT CALLED | 8,565 | 1,523 | 2,345 | 0.274 | 17.78% |
| **Total** | **14,387** | **3,529** | **6,196** | **0.431** | **24.53%** |

Split by prescriber category and recommended calls

| Segment | Calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | CALLED | 2,742 | 1,540 | 3,235 | 1.180 | 56.16% |
| High (fixed top) | 1 | NOT CALLED | 2,032 | 910 | 1,609 | 0.792 | 44.78% |
| **High (fixed top)** | all | **Total** | **4,774** | **2,450** | **4,844** | **1.015** | **51.32%** |
| Medium (optimizer) | 0 | CALLED | 2,281 | 424 | 563 | 0.247 | 18.59% |
| Medium (optimizer) | 0 | NOT CALLED | 5,351 | 631 | 746 | 0.139 | 11.79% |
| Medium (optimizer) | 1 | CALLED | 1,388 | 250 | 342 | 0.246 | 18.01% |
| Medium (optimizer) | 1 | NOT CALLED | 2,793 | 306 | 369 | 0.132 | 10.96% |
| Medium (optimizer) | 2 | CALLED | 1,692 | 216 | 274 | 0.162 | 12.77% |
| Medium (optimizer) | 2 | NOT CALLED | 3,740 | 307 | 367 | 0.098 | 8.21% |
| **Medium (optimizer)** | all | **Total** | **17,245** | **2,134** | **2,661** | **0.154** | **12.37%** |
| Low (fixed bottom) | 0 | CALLED | 307 | 14 | 14 | 0.046 | 4.56% |
| Low (fixed bottom) | 0 | NOT CALLED | 4,627 | 52 | 52 | 0.011 | 1.12% |
| **Low (fixed bottom)** | all | **Total** | **4,934** | **66** | **66** | **0.013** | **1.34%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,953 | 523 | 670 | 0.227 | 17.71% |
| NOT CALLED | 10,130 | 788 | 950 | 0.094 | 7.78% |
| **Total** | **13,083** | **1,311** | **1,620** | **0.124** | **10.02%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,162 | 2,167 | 4,298 | 0.698 | 35.17% |
| NOT CALLED | 8,450 | 1,582 | 2,502 | 0.296 | 18.72% |
| **Total** | **14,612** | **3,749** | **6,800** | **0.465** | **25.66%** |

Split by prescriber category and recommended calls

| Segment | Calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | CALLED | 2,866 | 1,661 | 3,671 | 1.281 | 57.96% |
| High (fixed top) | 1 | NOT CALLED | 1,903 | 932 | 1,729 | 0.909 | 48.98% |
| **High (fixed top)** | all | **Total** | **4,769** | **2,593** | **5,400** | **1.132** | **54.37%** |
| Medium (optimizer) | 0 | CALLED | 2,647 | 515 | 659 | 0.249 | 19.46% |
| Medium (optimizer) | 0 | NOT CALLED | 5,495 | 739 | 900 | 0.164 | 13.45% |
| Medium (optimizer) | 1 | CALLED | 1,495 | 259 | 326 | 0.218 | 17.32% |
| Medium (optimizer) | 1 | NOT CALLED | 2,880 | 312 | 382 | 0.133 | 10.83% |
| Medium (optimizer) | 2 | CALLED | 1,801 | 247 | 301 | 0.167 | 13.71% |
| Medium (optimizer) | 2 | NOT CALLED | 3,667 | 338 | 391 | 0.107 | 9.22% |
| **Medium (optimizer)** | all | **Total** | **17,985** | **2,410** | **2,959** | **0.165** | **13.40%** |
| Low (fixed bottom) | 0 | CALLED | 306 | 8 | 11 | 0.036 | 2.61% |
| Low (fixed bottom) | 0 | NOT CALLED | 4,635 | 49 | 50 | 0.011 | 1.06% |
| **Low (fixed bottom)** | all | **Total** | **4,941** | **57** | **61** | **0.012** | **1.15%** |

## 2. New writers (0 and 1+ recommended calls, by writer type)

Not rerun: the new-writer rule did not change. Numbers are those of run 1065961688305288 (`lgb_tweedie_round_B_best_v1/<cohort>/call_metric_backtest_new_writers_by_calls`), the same as in `f2f_optimization_results.md` and `f2f_optimization_results_ew_top_pred.md`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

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

## 3. Change vs the 3.1 optimizer plan, the 3.1 top-pred plan and NBA 3.0

3.1 optimizer = run 1065961688305288 (`f2f_optimization_results.md`, `OPT_SUFFIX` best_v1). 3.1 top-pred = run 463266646740026 (`f2f_optimization_results_ew_top_pred.md`, best_v1_ewtop). NBA 3.0 = run 584604444776833 (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md`, outputs `nba_3_0/lgb_tweedie_f583_best_v1_tv/`). Change = iteration 3 - comparison.

| Metric | Cohort | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | **Iteration 3** | Change vs 3.1 optimizer | Change vs 3.1 top-pred | Change vs NBA 3.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 26,953 | 26,953 | 26,953 | 26,953 | +0 | +0 | +0 |
| Recommended calls, existing writers | C27 | 21,932 | 20,000 | 23,502 | 20,247 | -1,685 (-7.7%) | +247 (+1.2%) | -3,255 (-13.8%) |
| Group 2 existing writers (HCPs) | C27 | 15,779 | 19,496 | 16,838 | 14,387 | -1,392 (-8.8%) | -5,109 (-26.2%) | -2,451 (-14.6%) |
| Group 2 HCPs who wrote | C27 | 3,411 | 4,439 | 4,034 | 3,529 | +118 (+3.5%) | -910 (-20.5%) | -505 (-12.5%) |
| **Group 2 actual NBRx** | C27 | 6,042 | 7,336 | 6,862 | **6,196** | **+154 (+2.5%)** | **-1,140 (-15.5%)** | **-666 (-9.7%)** |
| NBRx of the picks outside the fixed top | C27 | 1,198 | 2,492 | 2,198 | 1,352 | +154 (+12.9%) | -1,140 (-45.7%) | -846 (-38.5%) |
| Group 2 conversion rate | C27 | 21.62% | 22.77% | 23.96% | 24.53% | +2.91 pts | +1.76 pts | +0.57 pts |
| Group 1 actual NBRx (left out of the plan) | C27 | 1,529 | 235 | 714 | 1,375 | -154 | +1,140 | +661 |
| Existing writers in the plan | C28 | 27,695 | 27,695 | 27,676 | 27,695 | +0 | +0 | +19 |
| Recommended calls, existing writers | C28 | 22,046 | 20,000 | 23,520 | 20,535 | -1,511 (-6.9%) | +535 (+2.7%) | -2,985 (-12.7%) |
| Group 2 existing writers (HCPs) | C28 | 15,866 | 19,490 | 16,833 | 14,612 | -1,254 (-7.9%) | -4,878 (-25.0%) | -2,221 (-13.2%) |
| Group 2 HCPs who wrote | C28 | 3,587 | 4,791 | 4,363 | 3,749 | +162 (+4.5%) | -1,042 (-21.7%) | -614 (-14.1%) |
| **Group 2 actual NBRx** | C28 | 6,609 | 8,113 | 7,655 | **6,800** | **+191 (+2.9%)** | **-1,313 (-16.2%)** | **-855 (-11.2%)** |
| NBRx of the picks outside the fixed top | C28 | 1,209 | 2,713 | 2,357 | 1,400 | +191 (+15.8%) | -1,313 (-48.4%) | -957 (-40.6%) |
| Group 2 conversion rate | C28 | 22.61% | 24.58% | 25.92% | 25.66% | +3.05 pts | +1.08 pts | -0.26 pts |
| Group 1 actual NBRx (left out of the plan) | C28 | 1,811 | 307 | 867 | 1,620 | -191 | +1,313 | +753 |

* **Low split works as intended.** The 4,934 / 4,941 Low doctors wrote only 66 / 61 NBRx (0.9% / 0.7% of the existing-writer NBRx; 1.3% / 1.2% wrote at all (66 of 4,934; 57 of 4,941)). Taking them out of the optimizer removed calls that were wasted on them and moved 154 / 191 NBRx into Group 2 with 1,685 / 1,511 fewer calls.
* **Group 2 is better than the 3.1 optimizer, but still well below top-pred and NBA 3.0.** Iteration 3 gains +2.5% / +2.9% Group 2 NBRx over the 3.1 optimizer, and has the highest Group 2 conversion rate in C27 (24.53%), because the plan is smaller (14.4K / 14.6K HCPs). But top-pred finds 1,140 / 1,313 more NBRx with fewer calls.
* **The Medium optimizer still picks poorly.** Inside Medium, doctors with 0 recommended calls write more than those with 2 calls (not called: 0.139 vs 0.098 NBRx per HCP in C27, 0.164 vs 0.107 in C28). The optimizer gives calls to 9,613 / 9,843 of the 17,245 / 17,985 Medium doctors (56% / 55%), and they wrote 1,352 / 1,400 of the 2,661 / 2,959 Medium NBRx (51% / 47%), i.e. no better than a random choice. The reason is the same as in `f2f_optimization_results_ew_top_pred.md`: the 3.1 predicted call effect is about zero and noisy.
* Our test (recommended but not called vs called without a recommendation): 17.78% vs 16.92% (C27) and 18.72% vs 17.71% (C28) wrote Kerendia, a much smaller gap than with top-pred (17.30% vs 6.46%; 19.07% vs 6.69%): the 3.1 optimizer leaves many writers among the Medium 0-call doctors.

## 4. What changed from the original methodology

**Original methodology (3.0 rule, kept in the 3.1 optimizer run).** The top 5,000 existing-writer rows by predicted NBRx with 1 call are fixed at 1 call (High); all other existing writers go to the optimizer (0 / 1 / 2 calls, at most 40 calls per territory, 15,000 budget inside each territory bucket).

**What changed**

| Item | Original methodology | Iteration 3 |
| --- | --- | --- |
| Groups | High (fixed 1 call) + Medium (optimizer) | High (fixed 1 call) + Medium (optimizer) + **Low (fixed 0 calls)** |
| Low rule | - | From the rows left after the fixed top, the bottom `BOTTOM_FIXED_EXISTING_WRITERS` (5,000) rows by predicted NBRx with 0 calls (`PRED_VALUE` of scenario 1, ascending; ties by `PROVIDER_ID`). All rows of a Low `PROVIDER_ID` leave the optimizer input |
| 03_01 | Saves `top_5k_...` and `other_counterfactual_...` | Also saves `bottom_5k_hcp_df_only_existing_writers`; new widget `BOTTOM_FIXED_EXISTING_WRITERS` (default 5000); checks: no overlap between High, Low and the optimizer input, 5,000 Low rows, all at 0 calls |
| 03_02 | High + Medium | Low rows added with `PRESCRIBER_CATEGORY` "Low Prescriber", `TOTAL_F2F` 0, `NBA_HCP_FLAG` 0; check of 1 row per HCP x territory |
| 03_03 | BH_ID category = High if any territory is High, else Medium | High > Medium > Low. Cap (35 per territory) and summary unchanged: they use only HCPs with at least 1 call, so Low doctors are not in them |
| Job | 20 tasks | 6 tasks added (`c27/c28_03_01_iter3` -> `_03_02_iter3` -> `_03_03_iter3`, no dependency on 01 / 02); existing tasks and job defaults unchanged |
| Unchanged | Model, scenarios (01, 02 output reused), fixed top 5,000, optimizer and its limits (`EW_SELECTION` optimizer, 40 per territory, 15,000), territory alignment, backtest, new-writer rule | same |

**Limits**

* The backtest shows which doctors the plan picks and how much they wrote; it does not show that the calls cause the extra NBRx.
* The Low ranking uses the 0-call scenario (user's choice). With a near-zero call effect it gives almost the same order as the 1-call scenario; this was not checked.
* The comparison with NBA 3.0 uses each version's own target variable (EW grid NBRx 7,571 vs 7,576 in C27, 8,420 vs 8,522 in C28).
* Combining the Low split with the top-pred rule for Medium (instead of the optimizer) was not run.
