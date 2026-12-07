# NBA 3.1: new Kerendia eligibility rule (V6 / V8): client summary

**Date:** 2026-12-07 | **Run:** test run `validation_2026_12_04` (9 test doctors), job 1010893614518587, run 468071557095994 | **Compared with:** `validation_2026_11_16_uc` (same 9 doctors, old rule)

## Summary

We changed how a patient is marked "Kerendia-eligible" in a month so that it follows the Kerendia label and a current CKD stage. On the 9 test doctors, the eligible patients went from **4,135 to 1,636** (94% to 37% of patients), and eligible patient-months went from **90% to 34%**. This is the combined effect of the eligibility decisions C1, C3, C9 and C10 of the patient-journey AI Readiness Plan, plus the new CKD stage rule (C11), and it is in line with the expected drop. The CKD Stage Readiness Plan expects the new stage rule alone (C11) to cut eligible patient-months by about 16% and eligible patients by about 18%; that part has not been measured separately yet (see "Link to the CKD Stage Readiness Plan" below). NB06 and NB02 compute correctly from the new rule: every NB06 number was recounted independently with 0 differences.

The full-run tables (`full_2026_11_16_*`) still use the old rule. Their 164 eligibility columns (NB02 + NB06) should not be used in feature selection until the full run is repeated with the new code.

## What changed in the rule, by AI Readiness requirement

Requirement source: the patient-journey AI Readiness Plan, `Patient_Journey_Validation/Alignment_Markdowns/Strategy and Execution/AI_Readiness_Plan.md`, section 10.1 (cross-notebook decisions that affect the combine) and gate G2 (section 13). "Before" is the rule and the full-run evidence (run of 2026-11-02) recorded in that plan; "After" is the PJ06 code used in this test run.

| AI Readiness requirement (section 10.1) | Before (as recorded in the plan) | After (new rule) | Status vs the requirement |
| --- | --- | --- | --- |
| **C1** SGLT2 rule for unknown stage ("open, most important") | Copied from 3.0 as is, so it never applies: every patient with unknown stage is eligible. Fixing it makes 1,745.6M of 3,113.0M eligible months (56%) not eligible | Unknown stage counts only when the patient was ever on an SGLT2 | Decided 2026-11-23 and built |
| **C9** Should eligibility require diabetes? | No: 1,795.9M eligible months (58%), 76.5M patients have no T1D / T2D diagnosis | Yes for the CKD arm: CKD + T2D or CKD + T1D. The HF arm needs no diabetes | Decided 2026-11-23 and built |
| **C10** Meaning of `DM_TYPE = OTHER` (342,541 patients) | Not defined; to confirm before using `DM_TYPE` in eligibility | OTHER = only E08 / E09 / E13 codes (secondary, drug-induced, other specified diabetes), not on the Kerendia label: not eligible through the CKD arm | Decided 2026-11-23 and built |
| **C3** Eligibility per indication (T2D + CKD, T1D + CKD, HF; T1D needs Medical) | One flag. 32.3M eligible months with `DM_TYPE = T1D`; 339.1M of 394.0M HF months eligible only through the CKD rule | Three flags, `ELIGIBLE_CKD_T2D`, `ELIGIBLE_CKD_T1D`, `ELIGIBLE_HF`. HF arm = HFpEF proxy only, no dialysis, stage not 5. `ELIGIBLE_PATIENT_FLAG` = any of the three | Decided 2026-11-23 and built. The plan asks for Medical confirmation of T1D; the code cites the T1D label approval (2026-09-17), but a Medical sign-off is not recorded |
| **C4** Monthly HF flag: from the first HF code on, never ends | Output only, not used in eligibility | Same rule (HF from the month of the first HF code), now used by the HF arm | Unchanged rule, now in use |
| **C5** Dialysis: first date carried into the combine; 2017 rule kept | Dialysis excludes | Same: dialysis excludes in every arm | Unchanged |
| **C6** Output table shape: `HF_FLAG` and `DM_TYPE` added, all 3.0 columns unchanged | 3.0 columns + `HF_FLAG`, `DM_TYPE` | Same, plus the three per-indication flags and `CKD_STAGE_31` / `CKD_STAGE_31_SRC`; `ELIGIBLE_PATIENT_FLAG` keeps its name | Met (columns added only) |
| **G1** Go-live together: 3.1 Rx, Px, flags only with 3.1 Dx (stage 5) | Stage 5 and dialysis exclude | Same; stage 5 = 0 eligible patient-months in the test run | Met in the test run |
| Not an AI Readiness requirement: CKD stage (C11) | Stage = worst Dx stage ever, or the lab stage carried forward with no time limit | Stage from actual eGFR tests and coded Dx stages of the last 12 months (lab first; eGFR 60+ only with kidney-damage evidence) | Added later (2026-11-24); the requirement is in the CKD Stage Readiness Plan (section below). C11 is not in the AI Readiness Plan's decision list (section 10.1); the plan lists the 3a / 3b split as a later lab addition (Phase B) |

**Gate G2** of the AI Readiness Plan ("C1, C9, C3 decided, T1D confirmed by Medical; C10 confirmed"): the four decisions are taken and built (PJ06 cell 4 note, 2026-11-23). The T1D Medical confirmation is the one part not documented. Phase 2 item "Combine: eligibility per indication (C3)" is built and tested on the 9 test doctors only; Phase 3 (go-live) is still to do: the full run with the new code has not been done.

## Before vs after: eligible patients (9 test doctors)

Patient journey table `pj_pat_sglt2_filter_m` (one row per patient per month):

| Measure | Before | After | Change |
| --- | --- | --- | --- |
| Patients in the journey | 4,391 | 4,434 | +43 |
| **Eligible patients (any month)** | **4,135 (94.2%)** | **1,636 (36.9%)** | -2,499 (-60%) |
| Patient-months | 143,838 | 148,262 | +4,424 |
| **Eligible patient-months** | **129,055 (89.7%)** | **50,639 (34.2%)** | -78,416 (-61%) |
| Months covered | 2023-01 to 2026-09 | 2023-01 to 2026-10 | +1 month |

The new run has one more month. On the same months only (to 2026-09), the counts go from 4,135 to 1,635 patients and from 129,055 to 49,529 patient-months, so the extra month does not change the picture.

New per-indication flags (requirement C3; after only; a patient can be in more than one):

| Flag | Eligible patients | Eligible patient-months |
| --- | --- | --- |
| CKD + T2D | 1,489 | 45,887 |
| CKD + T1D | 28 | 670 |
| HF (HFpEF proxy) | 349 | 9,513 |
| HF only (not CKD + T2D / T1D) | 189 | 4,082 |

Doctor-level features (12-month window columns, totals for the 9 test doctors as reported in the NB06 QC, section 12, and the contender QC, V6):

| Notebook | Measure | Before | After |
| --- | --- | --- | --- |
| NB06 | Eligible / all Rx patient-months | 216,705 / 226,737 = 95.6% | 72,687 / 226,722 = 32.1% |
| NB06 | Eligible HF patient-months | 32,944 | 23,384 |
| NB06 | of which HFpEF proxy | 9,920 | 9,787 |
| NB06 | of which HFrEF proxy | 3,738 | 1,039 |
| NB02 | Eligible patients tested for potassium | 536 | 360 |
| NB02 | Eligible patients tested for HbA1c | 147 | 85 |

## Link to the CKD Stage Readiness Plan

The CKD stage part of the change (C11) puts into code the rule decided on 2026-11-24 in the CKD Stage Readiness Plan (`Feature_Evaluation/06_CKD_Stage/NBA_3_1_CKD_Stage_Readiness_Plan.md`). In plan terms, this test run is a first part of task K1 (validation run).

Decisions in the plan vs what the code does (PJ06, cell 2b):

| Plan decision | In the code | Status |
| --- | --- | --- |
| D1: lab first, latest eGFR test of the last 12 months | Latest eGFR test month, 12-month lookback (setting, default 12) | Done |
| D1: eGFR 60+ is CKD only with damage evidence | Stage 1-2 from lab only with UACR >= 30 or an N18 code in the window | Done |
| D1: coded Dx stage of the last 12 months as fallback, not the worst ever | Latest coded Dx stage 1-5 in the window | Done |
| D2: variant B (eGFR 60+ without damage = unknown, SGLT2 rule can admit) | Unknown stage + ever on SGLT2 = eligible | Done |
| Switch back to the old stage for comparison | `CKD_STAGE_RULE = "3.0"` | Done, not yet used in a run |
| Stage 3 split into 3a / 3b; "no CKD evidence" kept apart from "unknown" | Not built: stage is still 1-5, with one "unknown" | Planned (Phase 1, P1 / P2) |

Problems of the old stage listed in the plan (section 3), and where they stand:

| Old problem | Status |
| --- | --- |
| Dx stage won even when a newer lab result disagreed | Fixed (lab first) |
| Worst Dx stage ever was carried forward, never went down | Fixed (12-month window) |
| Lab stage was carried forward with no time limit | Fixed (stage uses actual test months) |
| eGFR 60+ alone counted as CKD stage 1-2 | Fixed (damage evidence required) |
| SGLT2 rule for unknown stage never applied | Fixed separately as C1 (2026-11-23) |
| Stored eligibility table marks 77% of patient-months eligible | Replaced in the test run only; full run (K2) pending |

Plan success criteria on this test run:

| Criterion | Result |
| --- | --- |
| S1: new stage alone gives about -16% eligible patient-months and -18% eligible patients | Not measured yet. This run was compared with the 2026-11-16 run, which has neither C1 nor C11, so the -61% above mixes all four changes. Measuring C11 alone needs the same run repeated with the old stage switched on (K1) |
| S2: no stage older than 12 months | Holds by how the rule is built; no separate check run |
| S3: every patient-month has a stage source (lab / Dx / none) | Met: all 148,262 patient-months have a source |
| S4-S6: 3a / 3b split, fixed feature list, model value | Not started (Phases 1-2) |

Stage source in the test run (patient-months):

| Stage source | Patient-months | Eligible |
| --- | --- | --- |
| eGFR test in the last 12 months (incl. 5,273 eGFR 60+ without damage evidence, stage unknown) | 14,906 | 7,062 |
| No eGFR test, coded Dx stage in the last 12 months | 35,186 | 17,678 |
| Neither an eGFR test nor a coded Dx stage in 12 months (stage unknown) | 98,170 (66%) | 25,899 |
| Total | 148,262 | 50,639 |

Stage 5 (lab or Dx): 11,222 patient-months, 0 eligible, as the plan requires (K7). Two thirds of patient-months have neither an eGFR test nor a coded Dx stage in 12 months; these patients can only be eligible through the SGLT2 rule or heart failure. How much of this is "not tested" rather than "no CKD" is what plan tasks K3 (the lab data only holds tests ordered by doctors in the 3.1 HCP universe) and K5 (UACR testing rate) will show.

Still open in the plan: K1 (same run with the old stage, per indication), K2 (full run), K3-K8 (lab coverage, 6 / 12 / 24-month lookback, UACR testing rate, 3a / 3b split, stage 5 vs dialysis date, how PJ01 picks one eGFR per month), R2 (NB03 / NB04 still use the old stage), and open questions Q1-Q5 (including Q5: does the smaller eligible pool need brand / field sign-off before scoring).

## What was done, by notebook

Patient journey notebooks:

* **PJ01 labs, PJ02 Dx, PJ04 DM / HF flags, PJ05 Px:** no code change. They were re-run so that the test run has all of its own inputs.
* **PJ03 Rx:** adds the claim type of each claim (paid / reversed / rejected) for V2. A small fix was needed for it to run (commit 4714dba).
* **PJ06 combine:** holds the new rule. It adds the 12-month CKD stage, applies the SGLT2, diabetes and HF parts, and writes the three new flags. Commit 4714dba made two fixes needed for the test run: it reads the lab / Dx tables correctly from Unity Catalog, and it compares against the 2026-11-16 test run (the old 3.0 comparison table no longer exists).

Doctor (HCP) notebooks:

* **NB06 eligible patients:** no rule change in the notebook; it reads the new eligibility. Re-run and fully recounted: 289 columns, 71,094 values, 0 differences. It also now has "paid or reversed only" versions of the eligible counts (`_APPROVED`), which exclude patients seen only through rejected prescriptions.
* **NB02 lab tests:** no code change; re-run because 24 of its columns use eligibility. The 8 eligible-tested counts match the recount, and every column not about eligibility is unchanged.
* **NB01 Rx, NB03 Dx, NB04 monthly cohort, NB05 Rx NPS:** do not use eligibility, so they are not affected by this change.

## Open decisions before the full run

* **F2 rejected prescriptions:** should eligible-patient counts include patients seen only through rejected prescriptions (about 3.7% of the 12-month counts in the test run)? Both versions already exist in NB06, so this is a choice of column, not a code change.
* **V8:** is the HFpEF proxy good enough as the heart-failure definition?
* **CKD stage (plan K1):** repeat the test run with the old stage switched on, to measure the effect of the new stage alone (expected about -16% eligible patient-months).
* **V9:** add "T1D patients by kidney stage" to NB06? The test run has few cases: eligible T1D patient-months by stage are stage 3: 2, stage 4: 26, unknown: 32.

## Limits

* All numbers are from 9 test doctors. They show that the rule and the code work, not what the full population will look like. On a 5% patient sample of the full data, the new code gave 18.5% eligible patient-months, against 77% in the current full-run table, so a similarly large drop is expected in the full run.
* The full run with the new code has not been done yet.

## Where the detail is

* Commit `4714dba` on branch `patch/combine/hcp-features` (3 notebooks: PJ03, PJ06, `00_cohort_config`; 3 docs). The new CKD stage rule itself came in commit `5071439` (2026-11-24), and the claim-type flags in `74613f7`.
* `06 Eligible HCP Claims Files/06_eligible_hcp_claims_features_qc.md`, section 12
* `Feature_Evaluation/05_Feature_Views/NBA_3_1_Section6_Contender_View_Validation_QC.md` (V6, V8, V9)
* `Feature_Evaluation/05_Feature_Views/NBA_3_1_NB06_Eligible_HCP_Downstream_Watchouts.md` (W1, W2)
* `Feature_Evaluation/06_CKD_Stage/NBA_3_1_CKD_Stage_Readiness_Plan.md` (decisions D1 / D2, success criteria S1-S6, tasks K1-K8)
* `Feature_Evaluation/05_Feature_Views/NBA_3_1_LAAD_Feature_Views_Readiness_Plan.md` (sections 6.2-6.3: stage analysis and eligibility test; section 8, item 8: C11 decision)
* Where C1 and C10 were raised: `Patient_Journey_Validation/Alignment_Markdowns/Review_and_Findings/NBA_3_1_E2E_Full_Run_2026_11_02.md`; decided 2026-11-23 (PJ06 cell 4 note)
