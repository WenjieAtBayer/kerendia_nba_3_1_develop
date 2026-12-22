# Speaker programs integration output on NBA 3.1

## The story

The optimizer picks which doctors to invite to a speaker program (national level). The integration turns that into speaker alerts.

1. **Settings.** Each notebook loads `../00_integration_settings`. Existing and new writers both come from `lgb_tweedie_round_B_best_v1` (there is no iter6 run for speaker). All writes go to `<RUN_NAME>/integration_output/speaker_programs_integration/...` in the 3.1 volume. A guard stops any write outside that folder.
2. **01 Optimized doctors.** Reads the optimized existing and new writers. Adds territory, roster and doctor details. Writes the national-level result.
3. **02 Non-optimized doctors.** Reads the counterfactuals. Adds the doctors the optimizer did not pick. Combines them with step 01.
4. **03 Overlay territories.** Adds the CR4 and CR5 overlay territories.
5. **04 Unassigned territory.** Adds doctors with no territory.
6. **05 Combined.** Joins all parts into one file. Writes the 3.1 dev table `KERENDIA_NBA_3_1_DEV_SP_ALERTS_<COHORT>`.
7. **06 QC.** Checks counts, duplicates and territory alignment.

The job runs this as the speaker branch of [Kerendia NBA 3.1 - Integration output](#job-661351070256502): `sp_01` → `sp_02` → `sp_03` → `sp_04` → `sp_05` → `sp_06_qc`.

## What changed per file

| File | Change |
| --- | --- |
| `00_Get_new_writers_recent_months` | **Settings** now from `../00_integration_settings`. |
| `01_Optimization_HCPs_Integration_Output` | **Reads** 3.1 EW and NW files (best_v1) with the 3.1 names. **Writes** to the 3.1 folder. Cohort dates come from settings, not the 3.0 anchor csv. **Territory:** the 3.1 speaker optimizer already gives each doctor a territory (`TERR_ID`, `ZIP_CODE`, `SOURCE`). 3.0 was national with no territory and joined one from Snowflake `CP_KER_HCP` and the ZIP map. That join is now commented out (it made a second `TERR_ID`); the optimizer territory is used, same as HQ email. |
| `02_Non_Optimization_HCPs_Integration_Output` | **Reads** 3.1 counterfactuals. **Non-target lists:** the 3.0 files `speaker_programs_existing_writer_non_target` and `..._new_writer_non_target` do not exist in 3.1; the notebook now uses an empty list when they are missing. **Writes** to the 3.1 folder and 3.1 snapshots. |
| `03_Overlay_Territory_Integration_Output` | **Reads/writes** 3.1 folder. |
| `04_Unassigned_Territory_HCP` | **Reads/writes** 3.1 folder. Uses the local `00_Get_new_writers_recent_months`. |
| `05_Combined_Integration_Output` | **Empty unassigned file:** if step 04 has no rows, the data month of the main file is used (3.0 crashed). **Reads/writes** 3.1 folder. **UC table** is now `KERENDIA_NBA_3_1_DEV_SP_ALERTS_<COHORT>`, never `KERENDIA_NBA_3_SP_ALERTS_DASHBOARD`. |
| `06_Integration_Output_QC` | **Reads** the 3.1 combined file. **Fix:** 3.0 read the F2F existing-writer file here; now it reads the speaker file. **Bug fixes:** undefined name `core_not_overlay_hcps_in_non_target` replaced; no crash when there are no duplicate pairs to remove; target doctors get `CR_ZIP_TERR` from their territory (...A = CR4, ...B = CR5, else OTHER), same rule as non-target doctors. QC only, the alert file is not changed. |

## Open points

1. **Territory now from the optimizer.** Territory counts and alerts per territory can differ from 3.0, which re-aligned territories from Snowflake in step 01.
2. **Alerts more than double 3.0.** c27: 22,478 alerts on 93,193 doctors; 3.0: 10,541 alerts on 50,880 doctors. Review before go-live.
3. **No unassigned doctors.** Step 04 output is empty in 3.1 because every doctor has a territory.
4. **No non-target lists in 3.1.** The 3.1 speaker optimizer does not write the non-target doctor lists. So the extra non-target alerts in step 02 are empty. Decide if 3.1 needs them.
5. **Fixed 3.0 rules kept as is:** universe snapshot 2026_08_25; new writers get PRESCRIBER_CATEGORY "Medium Prescriber"; call plan and roster use today's data, not the cohort month; 12 hard-coded (PROVIDER_ID, BH_ID) pairs removed in 02.
6. **Possible 3.0 bug in 01:** `TOTAL_F2F` is renamed to `TOTAL_SP` and then a filter still uses `TOTAL_F2F`. Kept as is.
7. **3.0 cosmetic bug in 05:** the overlay count cell for CR4/CR5 uses the CR1/CR2 filter. Kept as is.
8. **3.0 reference data still read (read only):** lab and diagnosis query output in the 3.0 volume, LRX V6 table (3.1 optimizer uses V7), Snowflake CP_KER_HCP and MDM tables, mapping files, `SOURCE_PROVIDER_BHID_NPI_MAPPING`.

## Details for the team

* Inputs: `<RUN_NAME>/speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<COHORT>/`.
* Outputs: `<RUN_NAME>/integration_output/speaker_programs_integration/iteration_5_2238/lgb_tweedie_round_B_best_v1/<COHORT>/`.
* To run c28: set job parameter `COHORT` to `c28`.

## Test run results (c27, 2026-12-21)

All 6 speaker tasks succeeded (job run 588234009085829, after one repair of `sp_05` and `sp_06_qc`).

| Output | Rows | Doctors (BH_ID) | Territories | Alerts |
| --- | --- | --- | --- | --- |
| National level (01) | 93,629 | 93,193 | 467 | – |
| Overlay territories (03) | 71,767 | 71,754 | 438 | – |
| Unassigned territory (04) | 0 | 0 | 0 | – |
| Combined all doctors (05) = UC `KERENDIA_NBA_3_1_DEV_SP_ALERTS_C27` | 165,367 | 93,193 | 679 | 22,478 |

3.0 for comparison (06 QC all doctors): 76,210 rows, 50,880 doctors, 712 territories, 10,541 alerts.

### How the runs went

* **Main run 147459180532045.** `sp_01` failed and steps 02–06 were skipped. No speaker output comes from this run.
* **Speaker run 588234009085829.** The whole speaker branch ran here. Steps 01–04 passed (about 59 min). `sp_05` failed because the unassigned file was empty, then passed in a repair after the fix (see the 05 row above). `sp_06_qc` then passed. All speaker outputs come from this run.
* **Run time.** About 75 min for the branch. Steps 01 (about 22 min) and 02 (about 27 min) take most of the time; the rest under 8 min each.
* **Not re-run after the F2F QC change.** No speaker code changed since this run.
