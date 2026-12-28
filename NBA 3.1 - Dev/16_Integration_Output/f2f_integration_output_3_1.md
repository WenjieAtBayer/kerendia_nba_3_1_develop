# F2F integration output on NBA 3.1

## The story

The optimizer picks how many F2F calls each doctor should get. The integration turns that into Veeva alerts.

1. **Settings.** Each notebook loads `../00_integration_settings`. It points to the 3.1 run, the cohort (c27 or c28) and the optimizer folders. Existing writers come from `lgb_tweedie_round_B_best_v1_iter6`. New writers come from `lgb_tweedie_round_B_best_v1`. All writes go to `<RUN_NAME>/integration_output/f2f_integration/...` in the 3.1 volume. A guard stops any write outside that folder.
2. **01 Optimized doctors.** Reads the optimized existing and new writers. Adds territory, roster and doctor details. Keeps only existing writers with Kerendia NBRx in the lookback. Moves doctors shared by two territories to one territory. Caps existing-writer alerts at 35 per territory (highest predicted NBRx first). New writers are not capped. Writes the optimized list.
3. **02 Non-optimized doctors.** Reads the counterfactuals. Adds the doctors the optimizer did not pick. Combines them with step 01.
4. **03 Overlay territories.** Adds the CR4 and CR5 overlay territories.
5. **04 Unassigned territory.** Adds doctors with no territory.
6. **05 Combined.** Joins 02, 03 and 04 into one file. Keeps alerts only for target, non-MyPlan doctors who are not recent new writers. Writes the 3.1 dev table `KERENDIA_NBA_3_1_DEV_F2F_ALERTS_<COHORT>`.
7. **06 QC.** Checks counts, duplicates and territory alignment.
8. **17/02 SHAP.** Loads the 3.1 LightGBM Tweedie Round B model. Puts the optimized calls into the F2F features. Computes SHAP values for each alerted doctor.
9. **17/03 Reasons.** Picks the top positive SHAP feature that has an approved reason. Writes the reason text per doctor.

The job runs this as the F2F branch of [Kerendia NBA 3.1 - Integration output](#job-661351070256502): `f2f_01` → `f2f_02` → `f2f_03` → `f2f_04` → `f2f_05` → `f2f_06_qc` → `f2f_17_02_shap` → `f2f_17_03_reasons`.

## What changed per file

| File | Change |
| --- | --- |
| `00_integration_settings` (new) | **New.** Shared settings for all channels: input folders, output folder, write guard, 3.1 UC table name, block on the 3.0 dashboard tables. |
| `00_Get_new_writers_recent_months` | **Settings** now from `00_integration_settings`. |
| `01_Optimization_HCPs_Integration_Output` | **Reads** 3.1 EW (iter6) and NW (best_v1) files with the 3.1 names. **Writes** to the 3.1 integration folder. Uses the local `00_Get_new_writers_recent_months`. Cohort dates come from settings, not the 3.0 anchor csv. **QC check 6:** new writers per territory now expected 10–11 (3.0: 3–6), prints PASS or CHECK, does not stop the job. |
| `02_Non_Optimization_HCPs_Integration_Output` | **Reads** 3.1 counterfactuals. **Writes** to the 3.1 folder and 3.1 snapshots. |
| `03_Overlay_Territory_Integration_Output` | **Reads/writes** 3.1 folder. |
| `04_Unassigned_Territory_HCP` | **Reads/writes** 3.1 folder. |
| `05_Combined_Integration_Output` | **Reads/writes** 3.1 folder. **UC table** is now `KERENDIA_NBA_3_1_DEV_F2F_ALERTS_<COHORT>`, never `KERENDIA_NBA_3_VEEVA_ALERTS_DASHBOARD`. |
| `06_Integration_Output_QC` | **Reads** the 3.1 combined file. **Bug fixes (3.0 code failed here too):** no crash when there are no duplicate pairs to remove; target doctors get `CR_ZIP_TERR` from their territory (...A = CR4, ...B = CR5, else OTHER), same rule as non-target doctors; uses `core_not_overlay_hcps_w_geo` instead of the undefined `core_not_overlay_hcps_in_non_target`. QC only, the alert file is not changed. |
| `17_Insight_Generation/02_SHAP_values` | **Model:** 3.1 LightGBM booster `model.txt` (3.0: MLflow run f583bcbc...). **Data:** 3.1 model data, run cohort only, alerted doctors only. **F2F features:** `FLD_INT_F2F_1M/3M/6M/12M` (3.0: `TOTAL_F2F_IN_LAST_1..6_MONTH`). **No pip installs** (18 LTS ML has lightgbm and shap). **Writes** to 3.1 folder. Fails the task if SHAP fails (3.0 only printed the error). |
| `17_Insight_Generation/03_recommendation_reasons_approved` | **Reads/writes** 3.1 folder. Prints how many reason features exist in the 3.1 model. Bug fix: the reason text is reset for each doctor. |
| `04_Unassigned_Territory_HCP_without_non_universe_hcps` | **Not changed, not in the job.** |

## Open points

1. **Reason mapping does not fit the 3.1 model.** Only 10 of the 58 mapped features in the 3.0 file `map_reasons_to_target_features.csv` are in the 3.1 model (2,262 features). Many doctors may get a reason from a low-ranked feature or no reason. A 3.1 reason mapping is needed.
2. **Fixed 3.0 rules kept as is:** universe snapshot 2026_08_25; reason mapping; call plan and roster use today's data, not the cohort month. Not yet compared with the 3.1 optimizer.
3. **Cap of 35 existing writers per territory (step 01): aligned, keep.** The 3.1 optimizer uses the same rule (`12_Optimization_Shared/03_03_capped_existing_writer_alerts_iter9`, file `..._capped_35_per_terr` in the iter6 folder). The integration reads the uncapped optimizer file and caps once, so there is no double cut. c27 check: 12,508 doctor-territory rows in both capped lists, 212 only in the optimizer list, 188 only in the integration list. Likely reasons: the integration first moves shared doctors to one territory, and it keeps exactly 35 on ties (the optimizer can keep more on ties).
4. **Cap vs optimizer limit: mild tension, not a contradiction.** The optimizer allows up to 40 calls per territory; the cap counts doctors, not calls. On c27, 151 of 467 territories have more than 35 doctors (max 77). The cap removes 1,537 rows (1,990 calls), of which 46 are High Prescribers that the optimizer fixed at 1 call. If 35 is the business limit, consider setting the optimizer limit to match.
5. **New-writer QC range updated to 10–11 (was 3–6).** The 3.1 new-writer optimizer picks 10–11 doctors per territory (median 11, all 467 territories). The QC cell in step 01 now expects 10–11 and prints PASS or CHECK. QC only, it does not stop the job and alerts are not changed. "No cap on new writers" still fits 3.1.
6. **Lookback NBRx filter: no conflict.** On c27 it removed 0 of 14,504 existing-writer rows. The integration reads LRX V6, the optimizer reads V7; this may explain part of the small cap difference.
7. **Hard-coded doctor pairs:** 12 (PROVIDER_ID, BH_ID) pairs are removed in 02. They were picked for the 3.0 data and may not fit 3.1. Step 05 finds its duplicate pairs from the data, so it fits 3.1.
8. **3.0 reference data still read (read only):** lab and diagnosis query output in the 3.0 volume, LRX V6 table (3.1 optimizer uses V7), Snowflake CP_KER_HCP and MDM tables, mapping files.
9. **Veeva alert step is not in this job.** The step that turns reasons into Veeva alerts is not known yet.

## Details for the team

* Inputs: `<RUN_NAME>/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter6/<COHORT>/` (EW, counterfactuals) and `.../lgb_tweedie_round_B_best_v1/<COHORT>/` (NW).
* Outputs: `<RUN_NAME>/integration_output/f2f_integration/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter6/<COHORT>/`.
* Model: `<RUN_NAME>/modelling/iteration_5_2238/lgb_tweedie/round_B/model_files/model.txt` with `feature_name_map.csv`.
* To run c28: set job parameter `COHORT` to `c28`.

## Test run results (c27, 2026-12-21)

All 8 F2F tasks succeeded. The current outputs come from the re-run (repair 1006937089408840 of job run 147459180532045). First run numbers are shown for comparison.

| Output | Rows | Doctors (BH_ID) | Territories | Alerts (re-run) | Alerts (first run) |
| --- | --- | --- | --- | --- | --- |
| Optimized + non-optimized (02) | 255,748 | 253,574 | 467 | 17,832 | 17,832 |
| Overlay territories (03) | 179,431 | 179,420 | 448 | 13,076 | 13,082 |
| Unassigned territory (04) | 43,951 | 43,757 | 1 | – | – |
| Combined all doctors (05) = UC `KERENDIA_NBA_3_1_DEV_F2F_ALERTS_C27` | 479,990 | 294,886 | 682 | 10,041 | 10,046 |
| SHAP values (17/02) | 10,041 | – | – | – | – |
| Reasons (17/03) | 10,041 | – | – | – | – |

SHAP and reasons cover exactly the alerted doctors (10,041). Doctor counts leave out blank BH_IDs; territory counts include the blank territory. Rows, doctors and territories are the same in both runs; only alerts differ. 3.0 for comparison: combined all doctors 374,771 rows, 231,397 doctors, 707 territories.

### How the runs went

* **Main run 147459180532045.** Steps 01–05 passed first time. `f2f_06_qc` failed twice on bugs in the QC notebook (see the 06 row above), then passed in a repair. SHAP and reasons then passed.
* **Re-run after the QC range change (repair 1006937089408840, 2026-12-21).** Re-runs all 8 F2F tasks. Step 01 passed and gave the same numbers as before: 14,233 existing writers before the cap, 12,696 kept, 1,537 cut; new writers 10–11 per territory in all 467 territories. Steps 02 to reasons also passed.
* **Small difference after step 01 (5 fewer alerts).** The UC table keeps both versions (version 0 at 18:05 UTC, version 1 at 20:26 UTC), so they were compared. 419 doctor-territory pairs are only in the first run and 419 only in the re-run (same total rows). Alerts: 8 only in the first run, 3 only in the re-run. 3 doctors kept their alert but moved territory (070B → 071B, 042B → 229B, 178B → 229B). 5 doctors lost their CR5 overlay alert (573B, 581B): in the re-run their original alert flag is 0 on the CR5 row. For 3 of them it is still 1 on one CR2 row, but that row has no alert because the doctor is on MyPlan there; for 2 of them (one moved 227B → 179B, one 071B → 070B) it is 0 on every row. Step 01 was identical, so the change comes from later steps. Likely cause: the territory alignment and roster are read live from Snowflake ("today's data", open point 2) and changed between the two runs. Not proven which table changed. This makes the run not fully repeatable; consider fixing the alignment snapshot date per cohort.
* **Run time (re-run).** About 82 min for the branch: 01 23 min, 02 25 min, 03 9 min, 04 5 min, 05 5 min, QC 3 min, SHAP 11 min, reasons 1 min.
* **Why the main run shows "Failed".** The first speaker attempt in the same run failed. It does not affect the F2F outputs.
