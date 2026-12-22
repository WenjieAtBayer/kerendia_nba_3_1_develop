# HQ email integration output on NBA 3.1

## The story

The optimizer picks which doctors get an HQ email. The integration turns that into HQ email alerts.

1. **Settings.** Each notebook loads `../00_integration_settings`. Existing and new writers both come from `lgb_tweedie_round_B_best_v1` (there is no iter6 run for HQ email). All writes go to `<RUN_NAME>/integration_output/hq_email_integration/...` in the 3.1 volume. A guard stops any write outside that folder.
2. **01 Optimized doctors.** Reads the optimized existing and new writers. Adds territory, roster and doctor details.
3. **02 Non-optimized doctors.** Reads the counterfactuals. Adds the doctors the optimizer did not pick. Combines them with step 01.
4. **03 Overlay territories.** Adds the CR4 and CR5 overlay territories.
5. **04 Unassigned territory.** Adds doctors with no territory.
6. **05 Combined.** Joins all parts into one file. Writes the 3.1 dev table `KERENDIA_NBA_3_1_DEV_HQ_EMAIL_ALERTS_<COHORT>`.
7. **06 QC.** Checks counts, duplicates and territory alignment.

The job runs this as the HQ email branch of [Kerendia NBA 3.1 - Integration output](#job-661351070256502): `hq_01` → `hq_02` → `hq_03` → `hq_04` → `hq_05` → `hq_06_qc`.

## What changed per file

| File | Change |
| --- | --- |
| `00_Get_new_writers_recent_months` | **Settings** now from `../00_integration_settings`. |
| `01_Optimization_HCPs_Integration_Output` | **Reads** 3.1 EW and NW files (best_v1) with the 3.1 names. **Writes** `HQ_Email_*` files to the 3.1 folder. Cohort dates come from settings. |
| `02_Non_Optimization_HCPs_Integration_Output` | **Reads** 3.1 counterfactuals. **Writes** to the 3.1 folder and 3.1 snapshots. |
| `03_Overlay_Territory_Integration_Output` | **Reads/writes** 3.1 folder. The overlay snapshot now goes to the HQ email snapshot folder (3.0 wrote it to the speaker snapshot folder). |
| `04_Unassigned_Territory_HCP` | **Reads** the HQ email files (3.0 read the speaker files here). Uses the local `00_Get_new_writers_recent_months` (3.0 used the speaker folder's copy). **Writes** to the 3.1 folder. |
| `05_Combined_Integration_Output` | **Reads/writes** 3.1 folder. **UC table** is now `KERENDIA_NBA_3_1_DEV_HQ_EMAIL_ALERTS_<COHORT>`, never `KERENDIA_NBA_3_HQ_EMAIL_ALERTS_DASHBOARD`. |
| `06_Integration_Output_QC` | **Reads** the 3.1 combined file. **Bug fixes:** undefined name `core_not_overlay_hcps_in_non_target` replaced; no crash when there are no duplicate pairs to remove; target doctors get `CR_ZIP_TERR` from their territory (...A = CR4, ...B = CR5, else OTHER), same rule as non-target doctors. QC only, the alert file is not changed. |

## Open points

1. **3.0 quirks fixed, so numbers can differ from 3.0:** 04 read speaker files and used the speaker new-writer notebook; 03 wrote its snapshot to the speaker folder.
2. **Fixed 3.0 rules kept as is:** universe snapshot 2026_08_25; call plan and roster use today's data, not the cohort month; hard-coded (PROVIDER_ID, BH_ID) pair removals.
3. **Alert count to review.** c27 has 37,873 HQ email alerts on 105,107 doctors. The optimizer flagged 19,550 existing writers and 5,137 new writers (24,687). Check how overlay rows add alerts before go-live.
4. **3.0 reference data still read (read only):** lab and diagnosis query output in the 3.0 volume, LRX V6 table (3.1 optimizer uses V7), Snowflake CP_KER_HCP and MDM tables, mapping files.

## Details for the team

* Inputs: `<RUN_NAME>/hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<COHORT>/`.
* Optimizer settings used (best_v1): EW_TERR_CALL_LIMIT 28, NW top_pred 11, TOP_FIXED 10000.
* Outputs: `<RUN_NAME>/integration_output/hq_email_integration/iteration_5_2238/lgb_tweedie_round_B_best_v1/<COHORT>/`.
* To run c28: set job parameter `COHORT` to `c28`.

## Test run results (c27, 2026-12-21)

All 6 HQ email tasks succeeded (job run 147459180532045; `hq_06_qc` passed in a separate re-run after the QC fixes).

| Output | Rows | Doctors (BH_ID) | Territories | Alerts |
| --- | --- | --- | --- | --- |
| Optimized + non-optimized (02) | 256,302 | 253,849 | 467 | – |
| Overlay territories (03) | 49,259 | 49,250 | 433 | – |
| Unassigned territory (04) | 41,950 | 41,793 | 1 | – |
| Combined all doctors (05) = UC `KERENDIA_NBA_3_1_DEV_HQ_EMAIL_ALERTS_C27` | 156,285 | 105,107 | 679 | 37,873 |

3.0 for comparison: optimized + non-optimized 37,615 rows with 6,451 alerts; overlay 28,928 rows with 4,897 alerts; unassigned 2,140 rows.

### How the runs went

* **Main run 147459180532045.** Steps 01–05 passed. All HQ email outputs come from this run. `hq_06_qc` failed on bugs in the QC notebook.
* **QC-only runs.** Only `hq_06_qc` ran; the other 19 tasks were switched off ("Disabled"), so they did not run or write anything. 308765693647926 failed; 839941550882397 passed after the QC fixes (about 9 min); 778886473718322 passed after one more small QC fix (about 6.5 min).
* **Why the main run shows "Failed".** The first speaker attempt in the same run failed. It does not affect the HQ email outputs.
* **Not re-run after the F2F QC change.** No HQ email code changed since these runs.
