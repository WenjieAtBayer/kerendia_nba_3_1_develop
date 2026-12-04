# V2 claim type: plan and progress (for end review)

Copy of the confirmed plan (source: `/Users/saurabh.modi.ext@bayer.com/.assistant/plans-v2/plan-qc-of-nb01-hcp-monthly-rx-claim-features-01-claim--1795768909516.md`) with the execution to-do status as of 2026-12-04.

**Overall state:** code edits done in PJ03, NB01, NB05, NB06 (all patches applied once, edited cells parse as valid Python). **Nothing has been run.** The current `full_2026_11_16` Rx pulls have no `HAS_PD` / `HAS_RV` / `HAS_RJ`, so NB01 / NB05 stop with an assert, and NB06 too unless its input is `Rx_01_new`, until PJ03 is re-run.

---

## Part A: Execution to-dos and status

| # | Task | Status | Notes / evidence |
| --- | --- | --- | --- |
| 1 | Confirm the PJ03 fact table has CLAIM_TYPE and profile it | Done | Fact table `PHCDW.PHCDW_STG_CAR.STG_CAR_IQV_LAAD_FCT_RX` (RX_CONFIG, PJ03 cell 35). Aug 2026, 95,119,224 rows: PD 77.89%, RV 11.32%, RJ 10.79%; no other values, no nulls. RJ = `REJECT_CODE IS NOT NULL` exactly (0 mismatches). |
| 2 | Add HAS_PD / HAS_RV / HAS_RJ flags to the PJ03 Step 4d / 4e query | Done (not run) | Cells 45-47: 15-column key unchanged; X CTE adds `TRIM(UPPER(CLAIM_TYPE))`; final SELECT adds `MAX(IFF(...))` HAS_PD / HAS_RV / HAS_RJ / HAS_OTHER_CLAIM_TYPE; flags added to `rx_hcp_pull` and `rx_nps_pull`; `check_claim_type_flags()` asserts OTHER = 0 and HAS_RJ = REJECTION_FLAG after each write; markdown row H6. |
| 3 | Run PJ03 in validation mode and check totals are unchanged | Done (substitute check) | PJ03 not run (it rewrites the shared run folder). Substitute: flags recomputed in Snowflake for 40 Kerendia NPIs (2023-01-01 to 2026-09-30) and joined to their 628,285 rows in `full_2026_11_16_pull_rx_hcp`: row count unchanged, 3 rows unmatched, PD 80.0% / RV 10.6% / RJ 9.5%, PD and RV on the same row 0, HAS_RJ different from REJECTION_FLAG 0. **A real PJ03 validation run is still needed.** |
| 4 | Add the flags to NB01 inputs and build the claim-type feature groups | Done (not run) | Cell 10 loads the flags (asserts when `HCP_RX_SOURCE = '3.1'`). Cell 11 adds PIVOT_VALUES rv_ / app_ / paid_ by category and brand. Cell 27 (fast engine, production path): `TOTAL_REVERSED_` / `TOTAL_APPROVED_` / `TOTAL_PAID_RX_CLAIMS_<class/brand>` for every window + `RUNNING_` (+ `PCT_` automatically), all-product totals for each type, `REJECTION_RATE_RX_CLAIMS_*` (rejected / all) and `REVERSAL_RATE_RX_CLAIMS_*` (reversed / approved), empty when the denominator is 0. The slower step-by-step build (cells 14 / 18, not used in production) was not changed. |
| 5 | Avoid overlap with 10_kerendia_prior_writing | Done, decision open | No name clash. On the 40-NPI sample the Kerendia pull rows equal the raw fact rows per type (PD 1,150, RJ 352, RV 364), so NB01's Kerendia reversed / approved counts mean nearly the same as `KERENDIA_TRX_REVERSED` / `_APPROVED`; they differ only by HCP key (NPI vs PROVIDER_ID) and windows (1/3/6/12 + running vs 3/6/12). Nothing dropped. **Decision for the team: keep both or drop one.** |
| 6 | Add approved-only variants in NB05 | Done (not run) | Cell 19: `TOTAL_PATIENTS_START_<class/brand>_APPROVED` and `TOTAL_NEW_PATIENT_START_APPROVED` (with windows, `RUNNING_`, `PCT_`). Start date unchanged (first claim of any type); counted as approved when that provider's start-day rows include HAS_PD = 1 or HAS_RV = 1. Cell 30 trace extended. |
| 7 | Add approved-only variants in NB06 | Done (not run) | Cell 7 loads the flags; cell 21 adds `<feature>_APPROVED` (total + stage columns) from approved Rx rows only; their `PCT_` divides by the all-claims `TOTAL_ELIGIBLE_PATIENTS`. Existing, dialysis and DM/HF columns unchanged. Cell 34 trace extended. |
| 8 | Update NB01 validation cells and run NB01 / NB05 / NB06 on the validation sample | In progress | Done: NB01 cell 29 `classify_col` groups the new columns; cell 35 trace recomputes reversed / approved / paid counts and both rates (names checked against cell 27). **Left: run the three notebooks after PJ03 is re-run.** |
| 9 | Locate and check the combine notebook | Not started | Notebook that writes `full_*_hcp_final_claims_monthly_cohort` not located yet. |
| 10 | Verify the claim-type features end to end | Not started | Needs the runs from task 8. |
| 11 | Update the QC docs and report in chat | Not started | V2 in the Section 6 QC file, Q4 / F7 in the NB01 QC file. |

### Open items for the end review

* Re-run PJ03 (validation mode first), then NB01 / NB05 / NB06; traces must pass.
* Keep or drop the NB01 Kerendia claim-type columns that overlap with `10_kerendia_prior_writing` (task 5).
* Combine notebook not located (task 9).
* NB01 step-by-step build (cells 14 / 18) has no new groups (production uses the fast engine).
* NB06 approved `PCT_` uses the all-claims denominator; confirm this is wanted.

---

## Part B: Plan (copy)

### V2 claim type: add CLAIM\_TYPE flags to PJ03 Step 4d and downstream Rx feature notebooks

Add the LAAD claim type (PD paid, RJ rejected, RV reversed) to the PJ03 Rx pulls as per-claim flags, and build V2 claim-type features downstream. Today the pulls only carry `REJECTION_FLAG` (`IFF(REJECT_CODE IS NULL, 0, 1)` from the fact table), so the reversed and paid splits are blocked (Section 6 V2, finding S1).

#### What research found

* **Source has the column:** `10_kerendia_prior_writing` already reads `CLAIM_TYPE` (PD / RJ / RV) from `PHCDW.PHCDW_STG_CAR.STG_CAR_IQV_LAAD_FCT_RX` and defines approved = PD + RV (`APPROVED_CLAIM_TYPES` in `hcp_features_config.py`). PJ03 builds both pulls with `build_rx_hcp_query` on a LAAD fact table in the same schema; the exact fact table name is in `RX_CONFIG` and still needs confirming.
* **One query feeds two pulls:** PJ03 Step 4d writes `rx_hcp_pull` (NB01), and Step 4e writes `rx_nps_pull` (NB05) with the same query, so one change reaches both.
* **Step 4d claim key (checked 2026-12-02, PJ03 cell 46):** `SELECT {keys}, MAX(DAYS_SUPPLY) ... GROUP BY {keys}` with 15 key columns: `NPI_NUMBER, PROVIDER_ID, PRIMARY_SPECIALTY_CODE, PATIENT_ID, SVC_DT, PRODUCT_NAME, PRODUCT_STRENGTH, TREATMENT_CATEGORY, CATEGORY, REJECTION_FLAG, METHOD_OF_PAYMENT, PATIENT_BIRTH_YEAR, PATIENT_GENDER, REFILL_FLAG, RX_SOURCE`. **`REJECTION_FLAG` is part of the key**, so rejected claims (`REJECT_CODE` not null) are already separate rows from non-rejected claims on the same HCP, patient, day and product.
* **Readers of the pulls:** NB01 lists the pull columns explicitly (cell 10) and filters `REJECTION_FLAG = 1` in cells 11, 14, 18, 27 and 35. NB05 and NB06 never filter on rejection. `00_cohort_config` cell 10 only holds the pull paths.
* **Already built:** `10_kerendia_prior_writing` has Kerendia NBRx / TRx split by rejected / reversed / approved (3 / 6 / 12 months). NB01's new Kerendia claim-type columns must not duplicate those names or meanings.

#### Claim-key decision (2026-12-02)

Step 4d keeps its current 15-column key. `CLAIM_TYPE` is **not** added to the key. Each row gets three flags instead: `HAS_PD`, `HAS_RV`, `HAS_RJ` = `MAX(IFF(CLAIM_TYPE = '<type>', 1, 0))` over the claims that collapse into that key. A paid claim and its reversal that share every other key column stay **one row**, with `HAS_PD = 1` and `HAS_RV = 1`.

* **Totals unchanged:** row counts of `rx_hcp_pull` / `rx_nps_pull`, and therefore every existing NB01 / NB05 / NB06 column, should be identical to the current logic. The plan checks this as a regression test.
* **Rejected columns cannot move:** because `REJECTION_FLAG` is in the key, the existing rejected features keep their rows exactly. Expected flag pattern: `REJECTION_FLAG = 1` rows carry `HAS_RJ = 1`; `REJECTION_FLAG = 0` rows carry `HAS_PD` and / or `HAS_RV`. Any `HAS_RJ = 1` on a `REJECTION_FLAG = 0` row (or the reverse) means `REJECT_CODE` and `CLAIM_TYPE` disagree; step 3 counts these.
* **Flags overlap:** a row can be both paid and reversed, so paid + reversed + rejected does not add up to all claims. Each feature counts the rows where its flag is 1.

#### Feature definitions

* **NB01:** for every rejected group that exists today (by treatment category and by brand, 1 / 3 / 6 / 12 months and running), add matching counts of rows with **reversed** (`HAS_RV = 1`), **approved** (`HAS_PD = 1 OR HAS_RV = 1`) and **paid** (`HAS_PD = 1`). Also add two rates: rejection rate = rows with `REJECTION_FLAG = 1` / all rows, and reversal rate = rows with `HAS_RV = 1` / approved rows, both over the same window and group, empty when the denominator is 0 (readiness 5.3 rule; note that NB01 currently puts 0 in `PCT_` when the total is 0, F8).
* **NB05 / NB06:** keep the current columns and add **approved-only** variants next to them: patient starts where the start-day claim has `HAS_PD = 1 OR HAS_RV = 1` (NB05), and eligible-patient counts that use approved Rx rows only (NB06).

#### Assets

* PJ03 [03_patient_journey_rx](#notebook-4221691879066402): Steps 4d / 4e (cells 45-47)
* NB01 [01_claim_rx_monthly_cohort](#notebook-4221691879066415)
* NB05 [05_claim_rx_nps_monthly_cohort](#notebook-4221691879066431)
* NB06 [06_claim_eligible_hcp](#notebook-4221691879066435)
* [00_cohort_config](#notebook-4221691879066344) (pull paths, unchanged unless the column list lives there)
* `03_HCP_Level_Features/10_kerendia_prior_writing` (reference for the CLAIM_TYPE logic; not changed)
* QC docs: [01_rx_claims_features_qc.md](#file-4221691879066883), [NBA_3_1_Section6_Contender_View_Validation_QC.md](#file-4221691879066958)
* Combine notebook that builds `full_2026_11_16_hcp_final_claims_monthly_cohort` (3,164 columns): not located yet

#### Open decisions

* **Validation scope before the full run**: run PJ03 and NB01 / NB05 / NB06 in validation mode (validation HCPs / `TEST_HCP_SAMPLE`) first, then do one full run. This avoids re-pulling the 3.3B-row Rx pull before the logic is checked.
* **Unknown CLAIM_TYPE values**: fail with an assert if the fact table has values other than PD / RJ / RV, as `10_kerendia_prior_writing` does.
* **Combine step**: if a combine notebook picks NB01 columns by name pattern, it may need the new `REVERSED` / `APPROVED` / `PAID` / rate patterns. Handle this when the notebook is found.

#### To-dos (as planned)

1. **Confirm the PJ03 fact table has CLAIM\_TYPE and profile it**: Read RX\_CONFIG in PJ03 for the fact table name (the 15-column H4 key with REJECTION\_FLAG is already confirmed); on a small Snowflake slice (one month, validation HCPs) count CLAIM\_TYPE values and cross-tab against REJECT\_CODE IS NULL. Done when values are only PD/RJ/RV and the RJ vs REJECTION\_FLAG agreement is recorded.
2. **Add HAS\_PD / HAS\_RV / HAS\_RJ flags to the PJ03 Step 4d / 4e query**: In build\_rx\_hcp\_query (cell 46) keep the 15 GROUP BY keys unchanged, add CLAIM\_TYPE (TRIM/UPPER) to the X CTE and MAX(IFF(CLAIM\_TYPE = 'PD'/'RV'/'RJ', 1, 0)) AS HAS\_PD / HAS\_RV / HAS\_RJ to the final SELECT; add the flags to the rx\_hcp\_pull / rx\_nps\_pull column lists; assert no unexpected CLAIM\_TYPE values; update the Step 4d markdown (H1, H4) to describe the flags.
3. **Run PJ03 in validation mode and check totals are unchanged**: Write the validation pulls; compare row counts per month with the same HCPs in full\_2026\_11\_16 (must match exactly); report the share of rows with HAS\_PD, HAS\_RV, HAS\_RJ, rows with both HAS\_PD and HAS\_RV, and mismatches between HAS\_RJ and REJECTION\_FLAG (expected 0).
4. **Add the flags to NB01 inputs and build the claim-type feature groups**: Add HAS\_PD / HAS\_RV / HAS\_RJ to the cell 10 column list; next to the rej\_category / rej\_brand groups (cells 14, 18) add reversed (HAS\_RV=1), approved (HAS\_PD=1 OR HAS\_RV=1) and paid (HAS\_PD=1) groups for the same dimensions and windows, plus rejection rate (REJECTION\_FLAG=1 / all rows) and reversal rate (HAS\_RV=1 / approved rows), empty when the denominator is 0. Keep the existing rejected columns.
5. **Avoid overlap with 10\_kerendia\_prior\_writing**: List the Kerendia claim-type columns NB01 will create and compare them with KERENDIA\_NBRX/TRX\_{REJECTED,REVERSED,APPROVED} in 10\_kerendia\_prior\_writing; rename or drop NB01 duplicates so each meaning has one column.
6. **Add approved-only variants in NB05**: Add approved-only versions of the patient-start columns (start-day claim with HAS\_PD=1 OR HAS\_RV=1) next to the current ones, e.g. TOTAL\_PATIENTS\_START\_\*\_APPROVED; keep the current all-claim columns unchanged.
7. **Add approved-only variants in NB06**: Add eligible-patient counts that use approved Rx rows only (HAS\_PD=1 OR HAS\_RV=1), next to the current columns; keep the existing 140 eligible columns unchanged.
8. **Update NB01 validation cells and run NB01 / NB05 / NB06 on the validation sample**: Extend the NB01 trace (cell 35) to the new groups; run the three notebooks on the validation HCPs. Done when the asserts pass and the new column counts are reported.
9. **Locate and check the combine notebook**: Find the notebook that writes full\_\*\_hcp\_final\_claims\_monthly\_cohort; confirm it picks up the new NB01 / NB05 / NB06 columns (by name pattern or list) and update it if needed.
10. **Verify the claim-type features end to end**: Independently recompute for 5 HCPs x 2 cohorts from the validation pull: existing columns identical to the current run (totals and rejected columns unchanged), paid <= all rows, reversed <= approved, approved = rows with HAS\_PD or HAS\_RV, rates in [0,1] and empty when the denominator is 0, approved-only NB05 starts <= all-claim starts.
11. **Update the QC docs and report in chat**: Update V2 in the Section 6 QC file and Q4/F7 in the NB01 QC file with the new flags, columns and check results; summarize in chat: notebooks changed, new column counts, the totals regression result, and anything still open (full run, combine step).
