# F2F call plan backtest with actual NBRx, existing writers uncapped (C27 and C28)

*Written:* 16 Dec 2026. This document extends `F2F_results_lgb_tweedie_round_B_c27_c28.md` (same run, same model). It adds:

* an **existing-writer grid with actual NBRx and no 35-per-territory cap**, covering all existing writers from the optimizer: the fixed top 5K plus the optimizer HCPs, with 0, 1 or 2 recommended calls;
* new-writer results for 0 and 1+ recommended calls, split into reactivated and brand-new writers, with the same metrics (04_04 rerun on 16 Dec 2026);
* a step-by-step HCP funnel.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 888022452853836 (original run, 15 Dec 2026, all 20 tasks SUCCESS) |
| Rerun | Repair 975818317417606 (16 Dec 2026): only `c27_03_03` (task run 870192474413970) and `c28_03_03` (task run 1018578135320734), both SUCCESS, with the original job parameters. An earlier repair (787727051417446) used the job's default `RUN_NAME`, failed on a missing input path and wrote nothing. Repair 33508846954485 (16 Dec 2026): only `c27_04_04` (task run 870430365356219) and `c28_04_04` (task run 337506608719545), both SUCCESS, with the original job parameters. |
| Notebook change | `03_03_capped_existing_writer_alerts`, new cell 4. The capped list and `existing_writer_alerts_summary` are unchanged; this was checked by row counts and NBRx totals before and after. `04_04_call_metric_backtesting_new_writer`, new cell 3 (`call_metric_backtest_new_writers_by_calls`). The earlier `call_metric_backtest_new_writers` grid is unchanged. |
| Model | LightGBM Tweedie, Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`). Shown as `CALL_FLAG` = Called / Not Called and `Called` = 1 / 0 |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B/<c27/c28>/` ("OUT"). New table: `OUT/<cohort>/call_metric_backtest_existing_writers` |

**Grid columns.** The new table has every column of the new-writer grid (`CALL_FLAG`, `PREDICTED_NEW_WRITER`, `ACTUAL_NEW_WRITER`, `PREDICTED_REACTIVATED_WRITER`, `ACTUAL_REACTIVATED_WRITER`, `PREDICTED_BRAND_NEW_WRITER`, `ACTUAL_BRAND_NEW_WRITER`, `ACTUAL_NBRX`, `NEW_WRITER_CONVERSION_RATE`, `REACTIVATED_CONVERSION_RATE`, `BRAND_NEW_CONVERSION_RATE`, `COHORT_ID`) plus `Called`. It also has:

* `HCPS`;
* `HCPS_WITH_NBRX`;
* `ACTUAL_NBRX_LOOKBACK`;
* **`AVG_NBRX`** = ACTUAL_NBRX / HCPS;
* **`CONVERSION_RATE`** = HCPS_WITH_NBRX / HCPS;
* `PREDICTED_EXISTING_WRITER`, `ACTUAL_EXISTING_WRITER`, `EXISTING_WRITER_CONVERSION_RATE`.

One row per `PRESCRIBER_CATEGORY` (High = fixed top 5K, Medium = optimizer) x `TOTAL_F2F` (0 / 1 / 2 recommended calls) x `CALL_FLAG`. HCP level = BH_ID. An HCP in several territories takes its highest recommendation. **ACTUAL_NBRX, AVG_NBRX and CONVERSION_RATE are confirmed present in both cohorts.**

"Wrote" below = Kerendia NBRx > 0 in the prediction month.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls; Group 2 = 1 or more recommended calls, which includes the fixed top 5K (1 call each). "HCPs who Wrote Kerendia" = Kerendia NBRx > 0 in the prediction month; NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,800 | 455 | 595 | 0.213 | 16.25% |
| NOT CALLED | 8,374 | 668 | 775 | 0.093 | 7.98% |
| **Total** | **11,174** | **1,123** | **1,370** | **0.123** | **10.05%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,610 | 1,846 | 3,437 | 0.613 | 32.91% |
| NOT CALLED | 10,169 | 1,374 | 2,064 | 0.203 | 13.51% |
| **Total** | **15,779** | **3,220** | **5,501** | **0.349** | **20.41%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 3,208 | 655 | 869 | 0.271 | 20.42% |
| NOT CALLED | 8,621 | 983 | 1,216 | 0.141 | 11.40% |
| **Total** | **11,829** | **1,638** | **2,085** | **0.176** | **13.85%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,907 | 2,237 | 4,781 | 0.809 | 37.87% |
| NOT CALLED | 9,959 | 1,634 | 2,739 | 0.275 | 16.41% |
| **Total** | **15,866** | **3,871** | **7,520** | **0.474** | **24.40%** |

### A note on Group 2

Group 2 includes the **fixed top 5K** HCPs, because they all have 1 recommended call. They convert at 42-61%, far above the optimizer HCPs, so they push Group 2's numbers up a lot. Group 2 for **optimizer HCPs only** (fixed top 5K removed):

**How the HCP counts below are worked out.** We take the Group 2 HCPs (1 or more recommended calls) and take away the fixed top 5K HCPs, separately for called and not called. What is left are the HCPs that the optimizer itself chose to give 1 or 2 calls. For example, in C27 there are 5,610 called HCPs in Group 2; 2,742 of them are fixed top 5K, which leaves 2,868 optimizer HCPs. Likewise 10,169 - 2,032 = 8,137 not called. In C28: 5,907 - 2,866 = 3,041 called and 9,959 - 1,903 = 8,056 not called. The same numbers come out by adding the optimizer's 1-call and 2-call HCPs (C27 called: 1,339 + 1,529 = 2,868). Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | CALLED | 2,868 | 380 | 492 | 0.172 | 13.25% |
| C27 | NOT CALLED | 8,137 | 510 | 605 | 0.074 | 6.27% |
| C28 | CALLED | 3,041 | 480 | 613 | 0.202 | 15.78% |
| C28 | NOT CALLED | 8,056 | 624 | 748 | 0.093 | 7.75% |

**Writer-type columns for existing writers.** In C27 every existing writer also has Rx-table NBRx in the lookback, so `PREDICTED_NEW_WRITER` = 0 and the new / reactivated / brand-new rates are empty (null). In C28, 100 HCPs flagged as existing writers by the model's target table have no Rx-table NBRx in the lookback. They count as predicted (reactivated) new writers, and 9 of them wrote. This is the known Rx-table vs target-table difference, not a pipeline error.

### A note on call fill (why the optimizer does not use all 40 calls per territory)

*Added 17 Dec 2026, after the NBA 3.0 rerun with the same settings (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md`, moved there and renamed on 17 Dec 2026).*

`EW_TERR_CALL_LIMIT` = 40 is an **upper limit, not a target**. The optimizer (`00_optimizer_library`, `run_f2f_optimization`) picks one scenario (0, 1 or 2 calls) per HCP to **maximise total predicted NBRx** (`PRED_VALUE`). So an HCP only gets a call when the model predicts that call adds NBRx. The 15,000 budget is applied per territory bucket (one or two territories each), so it never limits anything. The only limits that matter are 40 calls per territory and 2 calls per HCP.

With the Round B model, most HCPs show no predicted gain from a call, so many territories stay below 40. Source: `OUT/<cohort>/other_counterfactual_hcp_df_only_existing_writers` (the optimizer input, one row per HCP x territory x scenario) and `nbrx_results_after_optimization_w_pred_value_only_existing_writers`.

| Optimizer HCPs (HCP x territory) | C27 | C28 |
| --- | --- | --- |
| HCP x territory rows | 22,744 | 23,497 |
| 1st call raises predicted NBRx | 8,240 (36%) | 8,492 (36%) |
| 1st call changes nothing (prediction identical) | 9,287 (41%) | 9,738 (41%) |
| 1st call lowers predicted NBRx | 5,217 (23%) | 5,267 (22%) |
| 2nd call raises predicted NBRx | 5,096 (22%) | 5,218 (22%) |
| Average gain of a 1st call, where positive | 0.0014 NBRx | 0.0014 NBRx |
| Optimizer calls given (maximum 467 x 40 = 18,680) | 16,932 | 17,046 |
| Territories at the limit of 40 / below it | 301 / 166 | 310 / 157 |
| Calls short of the limit | 1,748 | 1,634 |
| Calls given to HCPs whose 1st call has zero gain | 6,212 | 6,110 |

* **The model is often insensitive to calls.** For about 41% of optimizer HCPs, Round B predicts the same NBRx for 0 and 1 call. For about 75% (17,094 / 17,760 rows) it predicts the same NBRx for 1 and 2 calls. A tree model gives the same value whenever the call feature does not move the HCP across a split. The positive gains are also small (0.0014 NBRx on average).
* **Ties are filled arbitrarily.** A call with zero gain neither helps nor hurts the objective, so GLPK is free to include or leave out those HCPs. About 6,100-6,200 of the 3.1 optimizer calls (36-37%) go to such HCPs. Part of the 3.1 call count, and of the Group 1 / Group 2 split, is therefore not driven by the model.
* **Comparison with NBA 3.0, same settings.** For the 3.0 model, a 1st call raises predicted NBRx for 98% of optimizer HCPs (a 2nd call for 97%), with no ties and an average gain of 0.020. The optimizer fills 448 / 449 of the 467 territories to 40. The remaining 18-19 territories are small. In C27, 18 of the 19 have fewer than 20 optimizer HCPs, so at 2 calls each they cannot reach 40. This is why 3.0 gives 18,503 / 18,516 optimizer calls against 16,932 / 17,046 here: about 1,500 more with the same parameters. Compare the two models on NBRx per call, not on total calls.

## 2. New writers (0 and 1+ recommended calls, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls` (04_04 cell 3, added 16 Dec 2026). Population: new-writer candidates after the optimizer with no Kerendia NBRx in the lookback in the V7 Rx table (36,994 HCPs in C27, 37,979 in C28). One row per BH_ID; an HCP in several territories is counted once. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never. Reactivated + brand new = All in every row. "HCPs who Wrote Kerendia" = started writing (NBRx > 0 in the prediction month).

### C27

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 7,406 | 333 | 409 | 0.055 | 4.50% |
| All new writers | NOT CALLED | 27,293 | 663 | 753 | 0.028 | 2.43% |
| **All new writers** | **Total** | **34,699** | **996** | **1,162** | **0.033** | **2.87%** |
| Reactivated | CALLED | 2,879 | 166 | 200 | 0.069 | 5.77% |
| Reactivated | NOT CALLED | 14,069 | 359 | 398 | 0.028 | 2.55% |
| **Reactivated** | **Total** | **16,948** | **525** | **598** | **0.035** | **3.10%** |
| Brand new | CALLED | 4,527 | 167 | 209 | 0.046 | 3.69% |
| Brand new | NOT CALLED | 13,224 | 304 | 355 | 0.027 | 2.30% |
| **Brand new** | **Total** | **17,751** | **471** | **564** | **0.032** | **2.65%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 753 | 49 | 54 | 0.072 | 6.51% |
| All new writers | NOT CALLED | 1,542 | 77 | 83 | 0.054 | 4.99% |
| **All new writers** | **Total** | **2,295** | **126** | **137** | **0.060** | **5.49%** |
| Reactivated | CALLED | 342 | 23 | 24 | 0.070 | 6.73% |
| Reactivated | NOT CALLED | 951 | 45 | 49 | 0.052 | 4.73% |
| **Reactivated** | **Total** | **1,293** | **68** | **73** | **0.056** | **5.26%** |
| Brand new | CALLED | 411 | 26 | 30 | 0.073 | 6.33% |
| Brand new | NOT CALLED | 591 | 32 | 34 | 0.058 | 5.41% |
| **Brand new** | **Total** | **1,002** | **58** | **64** | **0.064** | **5.79%** |

### C28

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 7,769 | 405 | 526 | 0.068 | 5.21% |
| All new writers | NOT CALLED | 27,911 | 800 | 913 | 0.033 | 2.87% |
| **All new writers** | **Total** | **35,680** | **1,205** | **1,439** | **0.040** | **3.38%** |
| Reactivated | CALLED | 3,012 | 209 | 247 | 0.082 | 6.94% |
| Reactivated | NOT CALLED | 14,568 | 475 | 542 | 0.037 | 3.26% |
| **Reactivated** | **Total** | **17,580** | **684** | **789** | **0.045** | **3.89%** |
| Brand new | CALLED | 4,757 | 196 | 279 | 0.059 | 4.12% |
| Brand new | NOT CALLED | 13,343 | 325 | 371 | 0.028 | 2.44% |
| **Brand new** | **Total** | **18,100** | **521** | **650** | **0.036** | **2.88%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 763 | 71 | 94 | 0.123 | 9.31% |
| All new writers | NOT CALLED | 1,536 | 100 | 118 | 0.077 | 6.51% |
| **All new writers** | **Total** | **2,299** | **171** | **212** | **0.092** | **7.44%** |
| Reactivated | CALLED | 373 | 33 | 41 | 0.110 | 8.85% |
| Reactivated | NOT CALLED | 924 | 66 | 75 | 0.081 | 7.14% |
| **Reactivated** | **Total** | **1,297** | **99** | **116** | **0.089** | **7.63%** |
| Brand new | CALLED | 390 | 38 | 53 | 0.136 | 9.74% |
| Brand new | NOT CALLED | 612 | 34 | 43 | 0.070 | 5.56% |
| **Brand new** | **Total** | **1,002** | **72** | **96** | **0.096** | **7.19%** |

**Notes on the new-writer tables**

* Called vs not called: in Group 2, called HCPs convert about 1.3x better in C27 (6.51% vs 4.99%) and 1.4x in C28 (9.31% vs 6.51%). In Group 1 the gap is larger, about 1.8x (4.50% vs 2.43%; 5.21% vs 2.87%). Among existing writers it is roughly 2x.
* Group 2 HCP counts, writers and reactivated / brand-new splits match the earlier `call_metric_backtest_new_writers` exactly. Group 2 NBRx is slightly lower (C27 137 vs 141, C28 212 vs 214) because the earlier grid counted twice the 25 / 28 HCPs that sit in two territories, and in C27 it also included the 10 HCPs left out for lookback NBRx.
* Population: 37,122 (C27) / 37,987 (C28) candidates after the optimizer, minus 128 / 8 with Rx-table NBRx in the lookback (118 / 8 in Group 1, 10 / 0 in Group 2).

The base rate among all non-writers is 0.87% in both months (target table; see the earlier results file).

## 3. HCP funnel, start to end

Counts are distinct HCPs (PROVIDER_ID) unless marked BH_ID. Every step reconciles exactly with the one before it.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.1 universe, model data (`FEATURE_DATA`) | 294,726 | 294,726 | |
| 2 | Call scenarios, 3 per HCP (01) | 294,726 (884,178 rows) | 294,726 (884,178 rows) | 0 |
| 3 | Predicted NBRx + HCP value (02) | 294,726 | 294,726 | 0. No feature value is missing; 02 stops on any NaN. **Missing data, kept:** no lab/Dx patient in the last 6 months, so `LAST_6_MONTHS_PATIENT_COUNT` is filled with 0 and `HCP_VALUE` = 0. That is 1,710 existing + 34,023 new in C27, and 1,729 + 33,796 in C28. Calls are allocated on `PRED_VALUE`, so these HCPs stay in the plan. |
| 4 | Split by `IS_EXISTING_WRITER` (target-table Kerendia NBRx in the 12 lookback months) | Existing 29,471 / New 265,255 | Existing 30,354 / New 264,372 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01, `00_territory_alignment`) | 29,162 with a territory | 29,975 | **309 (C27) / 379 (C28) dropped: no territory.** The PROVIDER_ID is not on the Kerendia CR1/CR2 target list (`CP_KER_HCP`: `BAYER_ID`, `TERR_NUM`), and none of the following produced a territory: an MDM best-affiliation ZIP (`HCP_ZIP`) that maps through the ZIP-territory file (`ZIP` -> `GEO_NUM`) and passes the specialty rule, plus a BH_ID -> PROVIDER_ID mapping. Saved as `existing_writers_terr_alignment_not_found`. |
| E2 | Core pharma roster (03_01) | 26,954 (26,953 BH_ID), 467 territories | 27,696 (27,695 BH_ID), 467 territories | **2,208 (C27) / 2,279 (C28) dropped: every one of their territories (`TERR_ID`) is missing from the roster (`GEO CODE`).** Another 109 / 109 HCPs lose only an off-roster territory and stay. Saved as `existing_writers_not_found_in_roster` (2,318 / 2,390 HCP x territory pairs). |
| E3 | Fixed top 5K at 1 call (top 5,000 rows by predicted NBRx) | 4,774 BH_ID (5,000 rows) | 4,769 BH_ID (5,000 rows) | Split. Rows > HCPs because some HCPs have several territories. |
| E4 | Optimizer input (rest) | 22,179 | 22,926 | Split, 4,774 + 22,179 = 26,953 |
| E5 | After the optimizer (03_02), 40 calls per territory | 26,953 BH_ID: 0 calls 11,174, 1 call 10,072 (4,774 fixed + 5,298), 2 calls 5,707; 21,932 calls | 27,695: 0 calls 11,829, 1 call 10,147 (4,769 + 5,378), 2 calls 5,719; 22,046 calls | 0 |
| E6 | **New uncapped grid** (`call_metric_backtest_existing_writers`) | **26,953** | **27,695** | **0.** Every HCP gets an actual NBRx value; no Rx-table match means 0 NBRx, so nobody is dropped. |
| E6' | For reference: earlier capped list (1+ calls, NBRx in lookback, top 35 per territory) | 13,985 | 14,016 | 1,794 / 1,850 HCPs with 1+ calls removed by the cap (not used here) |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 41,509 | 42,411 | 223,746 / 221,961 below the threshold (business rule) |
| N2 | Territory alignment (04_01) | 40,980 | 41,881 | **529 / 530 dropped: no territory** (same columns as E1). Saved as `new_writers_terr_alignment_not_found`. |
| N3 | Core pharma roster (04_01) | 37,127 (37,122 BH_ID), 467 territories | 37,992 (37,987 BH_ID), 467 territories | **3,853 / 3,889 dropped: all territories off roster** (`TERR_ID` not in `GEO CODE`). Saved as `new_writers_not_found_in_roster` (4,027 / 4,063 pairs). |
| N4 | After the optimizer (04_02), 6 calls per territory | 37,122 BH_ID: 0 calls 34,822, 1 call 1,845, 2 calls 460 (2,802 calls) | 37,987: 0 calls 35,690, 1 call 1,835, 2 calls 464 (2,802 calls) | 0 |
| N5 | New-writer alerts (1+ calls) | 2,305 | 2,299 | 34,817 / 35,688 with 0 calls (not alerts) |
| N6 | **New-writer backtest grid, 1+ calls** (`call_metric_backtest_new_writers` and Group 2 of `call_metric_backtest_new_writers_by_calls`) | **2,295** | **2,299** | **10 (C27) / 0 (C28) dropped: they have Kerendia NBRx in the lookback in the V7 Rx table (`ACTUAL_NBRX_LOOKBACK` > 0), even though the target table calls them non-writers.** They do not count as predicted new writers. |
| N6' | **New-writer backtest grid, 0 calls** (Group 1 of `call_metric_backtest_new_writers_by_calls`) | **34,699** | **35,680** | **118 (C27) / 8 (C28) dropped** for the same reason (Rx-table NBRx in the lookback). |

**Missing-data drops in total.** Most of the loss is at territory alignment. In C27, 2,517 existing writers (8.5%) and 4,382 new-writer candidates (10.6% of those above the threshold) never reach the optimizer: 309 + 2,208 and 529 + 3,853. In C28 the figures are 2,658 (8.8%) and 4,419 (10.4%). The off-roster rule causes about 88% of these drops. No HCP is dropped for missing features or missing actual NBRx.

## 4. Insights

* **The fixed top 5K drive most of the result.** They are 18% of existing writers but write 64% of the existing-writer NBRx: 4,404 of 6,871 in C27, 6,159 of 9,605 in C28. Their conversion rate is 49-58%, against 7-14% for optimizer HCPs.
* **Called vs not called is the clearest split in every group.** All existing writers: 27.4% vs 11.0% (C27), 31.7% vs 14.1% (C28), and average NBRx is 3x higher when called. The gap holds within each recommended-calls group, so it is not just a mix effect. Reps choose whom to visit, though, so this does not show that the call caused the prescription.
* **Surprise: among optimizer HCPs, more recommended calls means a lower actual writing rate.** C27: 10.1% (0 calls), 8.9% (1), 7.3% (2). C28: 13.8%, 11.0%, 9.0%. The optimizer ranks HCPs by predicted **gain** from calls, not by how likely they are to write anyway, so the 2-call group is mostly lower-baseline HCPs. Without the cap, about 1,800 of these lower-baseline HCPs are added, which lowers the alert conversion from 22.1% to 20.4% in C27 (26.4% to 24.4% in C28). To judge the call effect itself, the predicted uplift should be compared within groups. Writing rates alone cannot show it.
* **0-call existing writers still write.** 1,123 (C27) and 1,638 (C28) HCPs the plan would not visit wrote Kerendia, about 20% of the existing-writer NBRx (1,370 / 2,085).
* **Existing vs new writers.** Existing writers convert at 16-20% overall, new-writer alerts at 5.5-7.4%, and the new-writer base rate is 0.87%. So the new-writer list gives the larger lift over its base: about 6-8.5x, against about 1.2x (C27: 20.4% vs 17.1%) and 1.4x (C28: 24.4% vs 18.0%) for existing-writer alerts over all existing writers. The base rates come from the target table, so treat these ratios as a rough guide. Calls help both: called new writers 6.5% / 9.3% vs not called 5.0% / 6.5%.
* **New writers with 0 recommended calls write most of the new-writer NBRx.** They convert at 2.87% (C27) and 3.38% (C28), half the rate of the alert list (5.49% / 7.44%). But there are 15x more of them, so they write 89% (1,162 of 1,299) and 87% (1,439 of 1,651) of all new-writer NBRx. 0-call HCPs that reps visited anyway convert at 4.50% / 5.21%.
* **Reactivated vs brand new.** Without a recommendation, reactivated HCPs convert better than brand-new ones (3.10% vs 2.65% in C27, 3.89% vs 2.88% in C28), and the difference is largest when called (5.77% vs 3.69%, 6.94% vs 4.12%). On the alert list (Group 2), brand-new HCPs beat reactivated ones in C27 (5.79% vs 5.26%) and nearly match them in C28 (7.19% vs 7.63%), and called brand-new HCPs in C28 have the highest new-writer rate (9.74%, 0.136 NBRx per HCP). So the model picks the brand-new HCPs well, while the reactivated HCPs it leaves out still return on their own. These Group 2 cells are small (390-612 HCPs, 26-38 writers), so read them with care.
* **C28 is higher than C27 in every cell** (conversion +0.1 to +11 points, existing-writer NBRx +40%). The Rx table gives more NBRx in October than September (+14% vs the target table in C28, -9% in C27; see the earlier results file). Part of the month-to-month change is in the data source, not the plan.

## 5. Checks run

* Sum of `HCPS` in the grid = distinct BH_IDs in the optimizer output (26,953 / 27,695).
* High Prescriber rows only have `TOTAL_F2F` = 1, and their HCPs = the fixed group (4,774 / 4,769).
* 1+ call HCPs and writers match the earlier pre-cap summary exactly: C27 5,610 / 10,169 HCPs, 1,846 / 1,374 writers; C28 5,907 / 9,959, 2,233 (+4 reactivated) / 1,634.
* The capped list is unchanged after the rerun (C27 14,204 rows / 13,985 HCPs / 5,576 NBRx; C28 14,237 / 14,016 / 7,602).
* Every funnel step reconciles with the step before it (section 3).
* New-writer grid: in every row reactivated + brand new = All; Group 1 + Group 2 = the 36,994 / 37,979 kept HCPs. Group 2 HCPs and writers match the earlier `call_metric_backtest_new_writers` exactly, and that table is unchanged after the rerun.
