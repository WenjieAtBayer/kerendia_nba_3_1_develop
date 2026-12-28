# C27 existing writers: NBA 3.0 vs NBA 3.1 reconciliation

Why the C27 F2F optimization gives 29,667 existing writers in NBA 3.0 against 29,471 in NBA 3.1 (a gap of 196). Nothing was rerun or changed; all counts come from the saved pipeline outputs (scenario 1 = one row per HCP).

## Summary

* Every NBA 3.1 existing writer is also an NBA 3.0 existing writer (29,471 in both, 0 only in 3.1).
* The 196 extra 3.0 writers split into two causes:
  * **176 – window edge (flag source).** These HCPs are in both universes, but only 3.0 flags them. Their last paid Kerendia NBRx before the lookback fell on 26–31 Jul 2025. 3.0 counts V7 *weeks* whose `WEEK_ENDING_DATE` falls in 2025-08-01..2026-07-31, so the first week of the window, which ends on 2025-08-01 (a Friday) and covers late-July service dates if V7 weeks end on Fridays, is counted. 3.1 counts claims whose *service date* falls in 2025-08-01..2026-07-31, so those late-July NBRx are left out.
  * **20 – universe.** These HCPs are missing from the 3.1 universe. 19 are not in `HCP_Universe_without_call_hcps`. 1 is the placeholder `PROVIDER_ID = '0'`, which is in the universe and the target table but not in the 3.1 model data.
* 29,471 + 176 + 20 = 29,667.

## Where the flag comes from

| | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| HCP universe (C27) | 3.0 selected-features snapshot `..._2026_08_27.parquet`, exact duplicates removed: 230,127 HCPs | model data rows with `COHORT_ID = c27`: 294,726 HCPs |
| Flag set in | 02_fit_scenarios_nba_3_0: Kerendia NBRx > 0 summed over `PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` weeks with `WEEK_ENDING_DATE` between 2025-08-01 and 2026-07-31 | 02_fit_scenarios: `IS_EXISTING_WRITER` from the target table (`VOL31/notebook_output/target_variable/target_variable`) |
| Flag definition | weekly V7 NBRx, dated by week end | `HCP_Target_Variable`: paid `STG_CAR_IQV_LAAD_FCT_RX` claims, NBRx = first claim of a patient or a gap of more than 365 days, `SVC_DT` between `LOOKBACK_START_M` (2025-08-01) and the last day of `LOOKBACK_END_M` (2026-07-31) |
| Existing writers | 29,667 | 29,471 |

Cohort c27: lookback 2025-08-01..2026-07-01 (month starts), prediction month 2026-09.

## Universes and counts

| Check | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| 01 output, scenario 1 rows (= distinct HCP_COHORT_ID) | 230,127 | 294,726 |
| counterfactuals_w_hcp_value, scenario 1 rows / distinct PROVIDER_ID | 230,127 / 230,127 | 294,726 / 294,726 |
| Existing writers | 29,667 | 29,471 |
| After 03_01 territory alignment: PROVIDER_ID / BH_ID / BH_ID x TERR_ID | 27,124 / 27,123 / 27,916 | 26,954 / 26,953 / 27,744 |

The 3.0 `lgb_tweedie_f583_round_B` and `lgb_tweedie_f583_best_v1` folders give the same figures.

Universe overlap on PROVIDER_ID: 217,618 HCPs in both, 12,509 only in 3.0, 77,108 only in 3.1.

## Overlap buckets (existing writers)

| Bucket | HCPs |
| --- | --- |
| Existing writer in both | 29,471 |
| 3.0 writer, in 3.1 universe but not flagged | 176 |
| 3.0 writer, not in 3.1 universe | 20 |
| 3.1 writer, in 3.0 universe but not flagged | 0 |
| 3.1 writer, not in 3.0 universe | 0 |
| **3.0 total** (29,471 + 176 + 20) | **29,667** |
| **3.1 total** (29,471 + 0 + 0) | **29,471** |

## Cause 1: 176 flag disagreements (lookback window edge)

The paid Kerendia claims were recomputed at claim level for these 176 HCPs from `query_output/rx_input_claims_total_events_and_first_occ_features_input`, using the target notebook's NBRx rule.

* All 176 have a paid NBRx between 19 and 31 Jul 2025.
* Their last paid NBRx before 2025-08-01 is on: 26 Jul (12), 27 Jul (3), 28 Jul (38), 29 Jul (32), 30 Jul (46), 31 Jul (45), which adds up to 176. All of these dates fall in the 7 days up to Fri 2025-08-01, i.e. the V7 week ending 2025-08-01 that 3.0 counts (assuming Friday week ends, which was not checked in V7 directly).
* 175 have no paid NBRx with a service date inside 2025-08-01..2026-07-31, so the 3.1 flag is correctly False under its definition.
* 1 HCP (`28003387`) has one paid NBRx in the window by this recompute but is False in the target table. This is not explained; it may come from a difference between the Snowflake pull and the volume claims extract.

Example HCPs (last pre-window NBRx 2025-07-26): 11957893, 8003199, 8103101, 10087501, 15161527.

No ID-format or claim-type cause was found: the claims extract holds only paid (`PD`) claims, and trimmed PROVIDER_IDs match directly.

## Cause 2: 20 writers missing from the 3.1 universe

| Sub-cause | HCPs |
| --- | --- |
| Not in `VOL31/HCP_Universe_without_call_hcps`, so not in the target table or the model data | 19 |
| `PROVIDER_ID = '0'` (placeholder): in the universe and the target table (flag True), but not in the model data (target 294,727 rows vs model 294,726) | 1 |

The 20 IDs have 8 digits (13), 7 digits (6) or 1 digit (1, the '0'). Their September 2026 actual NBRx averages 0.2 (max 4).

The universe file name suggests the 19 were left out as call HCPs, but this was not checked against the universe build notebook.

## Verification

* The bucket split (pandas full outer join) was rebuilt with a separate Spark SQL query (anti and semi joins). It gave the same numbers: 29,667 / 29,471 / 29,471 both / 20 not in the 3.1 universe (19 not in the universe file) / 176 not flagged / 0 only in 3.1.
* Not checked directly: the V7 weekly table was not queried (it is in Snowflake), so neither its week-end weekday nor the exact 3.0 flag threshold (the 02 cell was read only in part; assumed NBRx lookback > 0) was confirmed. The window-edge cause is inferred from claim service dates and the 3.0 week-ending filter.

## Implications

* The gap is small (0.7% of 3.0 writers) and comes almost entirely from how the window edge is defined, not from different writer behavior.
* To align 3.0 with 3.1, filter V7 on week *start* ≥ lookback start (or use the target table). To align 3.1 with 3.0, include the week ending on the first days of the lookback month.
* The placeholder PROVIDER_ID '0' should be removed from the 3.0 snapshot and the 3.1 target/universe.
