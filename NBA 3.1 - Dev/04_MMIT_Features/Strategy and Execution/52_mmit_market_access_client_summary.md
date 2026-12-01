# Market Access Features in NBA 3.1: What We Built (Client Summary)

**About:** a plain-language summary of how the AI Readiness Plan for market access was implemented in NBA 3.1: what was asked, what was built, what changed along the way and what is still open.  
**Builds on:** Data Assessment (`MMIT_Access_Features_Client_Walkthrough.md`), AI Readiness Plan (`50_mmit_market_access_nba_3_1_readiness_plan.md`), implementation notebook (`Implementation/51_mmit_market_access_features`)  
**Quality review:** `53_mmit_market_access_qc.md` (same folder)  
**Date:** November 30, 2026

---

## 1. In short

* **What we built:** one feature table that describes, for every doctor (HCP) and every training / scoring window (cohort), **how easy it is for that doctor's patients to get Kerendia, Jardiance and Farxiga through their insurance plan**.
* **Size:** 294,726 HCPs x 28 cohorts = **8,252,328 rows**, one row per HCP per cohort, **104 features**.
* **History:** DRG formulary data up to September 2025, MMIT from October 2025, joined into one continuous series from January 2023.
* **Key change from NBA 3.0:** features are now counted by **patient** ("what share of this doctor's patients are on a plan that covers Kerendia?") instead of by **plan** ("what share of this doctor's plans cover Kerendia?").
* **Headline result:** in a quick test model, patient-weighted features predict Kerendia new writers clearly better than the NBA 3.0 plan-count style (AUC 0.764 vs 0.692). The new MMIT-only features add a small extra gain (+0.011 AUC with all families together).
* **Quality:** 13 of 14 built-in checks pass. The one that fails is not a data error: the Bayer Payer Spine (the agreed payer mapping) has not been delivered, so an interim mapping is used.

**Terms used**

| Term | Meaning |
| --- | --- |
| DRG / MMIT | The two formulary data vendors: DRG for history (to Sep 2025), MMIT going forward |
| Formulary | The plan's "coverage book": whether a drug is covered and with what conditions |
| PA / ST / QL | Prior authorisation / step therapy (try another drug first) / quantity limit |
| Unrestricted | Covered with no PA and no ST |
| HPM | Bayer's own access classification, delivered by MMIT |
| Cohort | One training or scoring window (c1 oldest to c28 most recent) |
| AUC | How well a model ranks doctors who will write Kerendia above those who will not: 0.5 = random, 1.0 = perfect |

---

## 2. Data sources: plan vs what was used

Which data the Readiness Plan asked for, what the notebook actually uses, and how much data was found. *Match:* Yes = as planned; Differs / Partly = changed, with the reason documented; No = not available yet.

| Source | Readiness Plan says | Notebook uses | Rows / dates found | Match |
| --- | --- | --- | --- | --- |
| DRG history | `ANLT_DRG_FRMLRY_HIST`, file month - 1, latest file | Same | DRG Jan 2023 - Sep 2025, 33 months (Jun 2025 carried from May 2025) | Yes |
| MMIT statuses + restrictions | `bronze_statuses`, `bronze_restrictions`, CKD, latest feed | Same; restrictions from the same weekly snapshot as the status | Jun 2025 - Oct 2026 in source; used Oct 2025 - Oct 2026 | Yes |
| MMIT PA / ST detail | `bronze_pa_v2`, `bronze_st` | Same, plus `bronze_pa_udf` for PA lab rules | `bronze_pa_udf` Jun 2025 - Oct 2026 in source; lab features filled from c19 | Differs (documented) |
| Bayer HPM | `bronze_derived_fields`, fix mapping | Both old and new label sets mapped to 6 groups | Nov 2025 - Oct 2026 in source; features filled from c21 | Yes |
| Payer mapping | Bayer Payer Spine; MMIT bridge only as cross-check | MMIT bridge (`bronze_iqvia_bridge`) as primary | Bridge Oct 2025 - Oct 2026 | No (Spine not delivered, V13) |
| MASA mapping | Fallback for DRG history | Used for DRG months | 3,680 IQVIA plans -> 1,300 DRG plans | Yes |
| MMIT plan history (`silver_plan_dim`) | Formulary as of each month | Used for the geographic fallback | Not counted | Yes |
| MMIT geography | `bronze_states`, `bronze_cbsas`, `bronze_zip_code` | States and ZIP codes, no CBSA | Geo values for 97.9% (ZIP) / 99.9% (state) of rows from c18 | Partly |
| LAAD claims | All paid claims, no product filter | Patients per HCP x plan x month, Jun 2023 - Aug 2026 | 457,926,268 rows | Yes |
| HCP universe | v5 (221,723 HCPs) or v6, to confirm | Current NBA 3.1 universe | 294,726 HCPs | Differs (NBA 3.1 universe) |

All outputs are written to the NBA 3.1 volume; nothing is written to NBA 3.0 locations. *(Source: QC review `53_mmit_market_access_qc.md`, section 5.)*

---

## 3. How the plan was turned into features

The Readiness Plan set out six phases. The notebook follows them in order:

```
Phase 0  Agree the payer mapping and check DRG and MMIT tell the same story
   |
Phase 1  One table: plan x month x drug -> access status (DRG to 202509, MMIT from 202510)
   |
   +--> Phase 2   MMIT-only detail (step therapy, PA lab rules, Bayer HPM) and access momentum
   |    Phase 2b  Translate DRG months into MMIT terms (removes the jump at the switch)
   |
Phase 3  Roll up to each HCP using their patients -> HCP x cohort feature table
   |
Phase 4  Test the features in a quick model (does each family add value?)
   |
Phase 5  Notes for production refresh and data quality monitors
```

**Running example:** Dr. A has 10 patients with paid claims in a month. 6 are on Plan X (Kerendia covered, no restrictions), 3 on Plan Y (Kerendia needs prior authorisation), 1 on Plan Z (no access data).

---

### PHASE 0 — Payer mapping and alignment

**What the plan asked for:**
* Receive the Bayer Payer Spine and use it to link IQVIA claims plans to formularies
* Check again how well DRG and MMIT agree and how many claims we can match
* Fix the Bayer HPM mapping issue; get answers to the must-answer questions (A1-A3, D1)

**What we did:**

| Item | Status | Result |
| --- | --- | --- |
| Bayer Payer Spine | **Not done** | Not delivered. We used the interim links the plan lists as fallback: MMIT's IQVIA bridge for MMIT months, the MASA file (3,680 plans -> 1,300 DRG plans) for DRG months |
| DRG vs MMIT agreement | Done | 90.6% to 100% agreement in the two months where both exist (Oct-Nov 2025) |
| Claims reach | Done | MMIT reaches 87.3% of Kerendia paid-claim volume vs DRG 78.7% |
| HPM mapping issue | Done (different cause) | The cause was MMIT changing its HPM labels in July 2026. Old and new labels now map to 6 common groups |
| Must-answer questions | Partly | A1-A3 settled; D1 (patient definition) can only be answered by Market Access |

**Example — agreement DRG vs MMIT, Kerendia (patient-weighted):**

| Definition | Agreement |
| --- | --- |
| Covered | 96.5% |
| Unrestricted | 93.4% |
| Preferred | 93.7% |
| Quantity limit | 95.5% |
| Tier group | 92.1% |
| PA or step therapy | 90.6% |

> **Why it matters:** the two sources agree well enough to be stitched into one history. The missing Payer Spine is the main open item; the code is built so it can be swapped in later.

---

### PHASE 1 — One access table for every plan, month and drug

**What the plan asked for:** one table with the access status of every IQVIA plan, for every month and drug, using the same definitions for DRG and MMIT, and the plan's formulary as of that month.

**What we did:**
* DRG for months up to 202509, MMIT from 202510 (the agreed switch month)
* Same six yes/no flags for both sources: covered, unrestricted, PA or step therapy, quantity limit, preferred, tier group
* An **access score** that summarises them in one number: 0 = not covered, 1 = covered with restrictions, 2 = unrestricted, 3 = unrestricted and preferred
* Each plan's formulary is taken **as of that month** (678 plans changed formulary over time, so today's formulary would be wrong for older months)
* DRG has no June 2025 file, so May 2025 is carried forward (DRG changes less than 0.5% a month)

**Example — Kerendia, one month:**

| Plan | Covered | Unrestricted | PA or ST | Preferred | Access score |
| --- | --- | --- | --- | --- | --- |
| Plan X | 1 | 1 | 0 | 0 | 2 |
| Plan Y | 1 | 0 | 1 | 0 | 1 |
| Plan Z | no data | | | | (left out) |

**What if a plan has two statuses in the same month?**

Every plan x month x drug row ends up with **one** status. The score is never a weighted sum of several statuses:

| Source | How one status is chosen | In the data |
| --- | --- | --- |
| MMIT (from Oct 2025) | Only the latest weekly MMIT snapshot of the month is kept. If one IQVIA plan links to several MMIT plans, the MMIT plan with the **most insured lives wins** (ties: lowest plan ID); the others are dropped, not averaged | One status per row by design |
| DRG (to Sep 2025) | Only the latest DRG file of the month is kept. The code would take a simple (unweighted) average if a plan had several DRG rows | Never happens: each IQVIA plan maps to exactly one DRG plan (0 of 345,454 DRG rows have more than one source plan or a fractional flag) |

The access score follows fixed rules (not covered = 0; covered with PA or step therapy = 1; preferred and unrestricted = 3; otherwise 2). It equals covered x (1 + unrestricted x (1 + preferred)) on every row, and every score is a whole number.

**The one exception (Phase 2b):** when DRG months are translated into MMIT terms, about 21% of DRG rows (73,720 of 355,520) cannot simply copy their own plan's MMIT status, because the plan is not in the Oct-Nov 2025 overlap or its DRG status had changed since then. They get the **patient-weighted average** MMIT flags of all plans with the same drug and DRG score, so their flags and score can be fractions (for example 0.73). All other rows stay whole numbers.

> **Grain:** one row per plan x month x drug; 46 months (Jan 2023 to Oct 2026); 0 duplicate rows.  
> **Status:** Done.

---

### PHASE 2 — MMIT-only detail and access momentum

> **Note — one IQVIA plan, several MMIT plans (carried over from Phase 1):** one IQVIA payer plan often links to several MMIT plans in `bronze_iqvia_bridge` (Oct 2026: 76% of the 8,050 payer plans seen in LAAD have more than one; median 3). The notebook handles this with rule DEC-M01: for each payer plan, month and drug, the MMIT plan with the **most insured lives wins**, ties go to the lowest `OrgId`, and the others are dropped rather than averaged. So each payer plan still ends up with one status per month, and all Phase 2 features use that winning plan. For about a third of payer plans (32% in Oct 2026), the candidate MMIT plans disagree on Kerendia's status, so the result depends on which candidate wins. The Bayer Payer Spine (D2) would replace this with an agreed one-to-one mapping.

**What the plan asked for:** features only MMIT can give (step therapy product, PA lab requirements, Bayer HPM), and "momentum" features showing whether access got better or worse.

**What we did:**

| Asked for | Status | What was built | Exact features (output columns) | MMIT source | First cohort with data |
| --- | --- | --- | --- | --- | --- |
| Step therapy requires an SGLT-2 first | Done | Plus "requires ACE inhibitor / ARB first" and MMIT PA / ST flags | `PCT_PAT_KERENDIA_STEP_REQUIRES_SGLT2`, `PCT_PAT_KERENDIA_STEP_REQUIRES_ACEI_ARB`, `PCT_PAT_KERENDIA_MMIT_HAS_ST`, `PCT_PAT_KERENDIA_MMIT_HAS_PA` (4) | `bronze_st` (step products), `bronze_restrictions` (PA / ST codes) | c18 (Oct 2025) |
| PA requires eGFR / UACR | Done (other source) | Lab rules are not in the PA notes; taken from MMIT's PA criteria table, which starts Nov 2025. Potassium added | `PCT_PAT_KERENDIA_PA_EGFR_REQ`, `PCT_PAT_KERENDIA_PA_UACR_REQ`, `PCT_PAT_KERENDIA_PA_K_REQ` (3) | `bronze_pa_udf` | c19 (Nov 2025) |
| Average PA restrictiveness score | Done (changed) | MMIT gives a category (Restrictive / Appropriate), not a number, so we built "share of patients on plans rated restrictive" | `PCT_PAT_KERENDIA_PA_ARS_RESTRICTIVE` (1) | `bronze_pa_v2` | c18 (Oct 2025) |
| Bayer HPM groups | Done | 6 groups from Jan 2026; "HPM preferred" only from Jul 2026 | `PCT_PAT_KERENDIA_HPM_UNRESTRICTED`, `PCT_PAT_KERENDIA_HPM_PA_TO_LABEL`, `PCT_PAT_KERENDIA_HPM_RESTRICTED`, `PCT_PAT_KERENDIA_HPM_APR`, `PCT_PAT_KERENDIA_HPM_NOT_COVERED`, `PCT_PAT_KERENDIA_HPM_UNKNOWN`, `PCT_PAT_KERENDIA_HPM_PREFERRED` (7) | `bronze_derived_fields` | c21 (Jan 2026); `HPM_PREFERRED` c27 (Jul 2026) |
| Momentum (improved / worsened over 3 and 6 months) | Done | Compared only within the same source, so the DRG-to-MMIT switch does not look like a real change | For each of KERENDIA, JARDIANCE, FARXIGA: `{DRUG}_ACCESS_IMPROVED_L3M`, `{DRUG}_ACCESS_WORSENED_L3M`, `{DRUG}_NET_CHANGE_L3M`, `{DRUG}_ACCESS_IMPROVED_L6M`, `{DRUG}_ACCESS_WORSENED_L6M`, `{DRUG}_NET_CHANGE_L6M` (18) | Own plan-month access table (DRG and MMIT) | c1; null where the window crosses the Oct 2025 switch (L3M c18-c20, L6M c18-c23) |

Family 2 (first four rows) = 15 Kerendia-only features; family 3 (momentum) = 18 features. All family 2 features are shares of the HCP's patients (0 to 1) and are empty before their first cohort.

**What each family 2 feature means (share of the HCP's patients whose plan...):**

| Feature | ...for Kerendia |
| --- | --- |
| `STEP_REQUIRES_SGLT2` | requires an SGLT-2 (Farxiga, Jardiance, Invokana or generics) first |
| `STEP_REQUIRES_ACEI_ARB` | requires an ACE inhibitor or ARB first |
| `MMIT_HAS_ST` / `MMIT_HAS_PA` | has a step therapy / prior authorisation record |
| `PA_EGFR_REQ` / `PA_UACR_REQ` / `PA_K_REQ` | requires an eGFR / UACR / serum potassium result in the PA |
| `PA_ARS_RESTRICTIVE` | has a PA that MMIT rates as restrictive ("R") |
| `HPM_UNRESTRICTED` / `_PA_TO_LABEL` / `_RESTRICTED` / `_APR` / `_NOT_COVERED` / `_UNKNOWN` | falls in that Bayer HPM group |
| `HPM_PREFERRED` | has an HPM label starting with "Preferred" (new labels only) |

Momentum: `IMPROVED` / `WORSENED` = share of patients on plans whose access score rose / fell by more than 0.5 vs 3 or 6 months earlier; `NET_CHANGE` = improved minus worsened (-1 to 1).

**Example — Kerendia access score for Plan Y:**

| Month | Score | Change vs 3 months earlier | Improved? | Worsened? |
| --- | --- | --- | --- | --- |
| 202601 | 1 | | | |
| 202604 | 2 | +1 | yes | no |

A change counts only if the score moves by more than 0.5, so small tier noise is ignored.

> **Status:** Done, with the source changes above. MMIT-only features are empty before Oct 2025 by design (no history).

---

### PHASE 2b — Translate DRG months into MMIT terms (not in the plan, added)

**Why:** when switching from DRG to MMIT in Oct 2025, 22.7% of Kerendia plans appeared to change status in one month. This was a difference in how the two sources label status, not a real payer change.

**What we did:** used the two months where both sources exist to translate DRG statuses into their MMIT equivalent.

#### Step A — What the metric measures

"Plans changing status at the switch" = of the IQVIA plans that have a Kerendia access score in **both** Sep 2025 (last DRG month) and Oct 2025 (first MMIT month), the share whose score moves by at least one level (0 = not covered, 1 = covered with PA/ST, 2 = unrestricted, 3 = preferred and unrestricted).

Payers rarely change formularies from one month to the next (DRG changes under 0.5% a month), so a high rate at the switch points to a labelling difference, not real changes.

#### Step B — The problem: DRG and MMIT label the same plans differently

Kerendia, 3,013 plans present in both months. Rows = DRG score in Sep 2025, columns = MMIT score in Oct 2025:

| DRG Sep 2025 \ MMIT Oct 2025 | 0 Not covered | 1 Covered with PA/ST | 2 Unrestricted | 3 Preferred, unrestricted | Total |
| --- | --- | --- | --- | --- | --- |
| 0 Not covered | **63** | 82 | 1 | 0 | 146 |
| 1 Covered with PA/ST | 19 | **1,293** | 12 | 482 | 1,806 |
| 2 Unrestricted | 8 | 19 | **71** | 14 | 112 |
| 3 Preferred, unrestricted | 1 | 33 | 12 | **903** | 949 |

* Bold = same score in both sources (2,330 plans). The other **683 plans (22.67%)** change score overnight.
* The biggest block: **482 plans** DRG calls "covered with PA/ST" but MMIT calls "preferred, unrestricted". The two sources code PA / step therapy and preferred status differently for the same plan.
* Without a fix, the model would see a fake jump in Kerendia access in Oct 2025, and momentum features would flag hundreds of plans as "improved".

#### Step C — The fix, shown on one of the 482 plans

In Oct-Nov 2025 both DRG and MMIT exist, so for the same plan we can see how each source labels it. We use that to rewrite the plan's older DRG months in MMIT's language.

**Real example — IQVIA plan 11870001, Kerendia:**

*1. What each source says around the switch:*

| Source | Covered | PA / step therapy | Preferred | Score |
| --- | --- | --- | --- | --- |
| DRG (Sep 2025; same score 1 in Oct 2025) | yes | **yes** | yes | 1 (covered with PA/ST) |
| MMIT (Oct 2025) | yes | **no** | yes | 3 (preferred, unrestricted) |

Same plan: DRG records a PA / step-therapy restriction, MMIT does not. So in MMIT's language, "DRG score 1" for this plan means "score 3".

*2. Rewrite the history:* every earlier month in which DRG gave this plan the **same** label (score 1) is taken to be the same situation and gets the plan's MMIT value (score 3).

| Months | DRG said | Before fix | After fix |
| --- | --- | --- | --- |
| Mar 2023 - Sep 2025 | 1 | 1 | **3** (plan's own MMIT value) |
| Oct 2025 - May 2026 | (MMIT) | 3 | 3 |
| Jun 2026 - Oct 2026 | (MMIT) | 1 | 1 (real MMIT change, kept) |

Before the fix the plan jumped 1 -> 3 at the switch; after the fix it is 3 from 2023 to May 2026, and the real tightening in Jun 2026 is still visible.

*3. If the DRG label was different:* in Jan-Feb 2023 DRG gave this plan score 2, not 1, so its own MMIT value does not apply. Those months take the average MMIT value of all plans DRG scored 2 (patient-weighted): 1.84.

**All 482 plans:** 480 had the same DRG label in Sep 2025 as in the overlap, so they now show 3 in Sep 2025, the same as Oct 2025 (no change at the switch). The other 2 use the average route (1.14 in Sep vs 3 in Oct) and still change. Across all Kerendia DRG months, 80% of rows use the plan's own MMIT value and 20% the average.

#### Step D — Result

| Drug | Plans in both months | Changing at the switch, before | After |
| --- | --- | --- | --- |
| Kerendia | 3,013 | 683 (22.67%) | 4 (0.13%) |
| Jardiance | 3,014 | 545 (18.08%) | 0 (0.00%) |
| Farxiga | 3,013 | 567 (18.82%) | 0 (0.00%) |

**Why it falls so far:** of the 3,013 Kerendia plans compared, 3,007 take their own MMIT value in Sep 2025 (as plan 11870001 above), so they cannot differ from October: **0 of 3,007 change**. Only 6 use the average route, and 4 of those still change (2 of them from the 482 block). The drop is therefore largely **by construction**: it shows the fake jump is removed, not that the translation is perfect. The overlap is only two months, so the translation cannot be tested on older months.

**What it does not fix:**
* **Real changes are kept:** momentum features still use the raw scores within one source, so only genuine DRG-to-DRG or MMIT-to-MMIT changes count.
* **Plan mix:** MMIT links 87.3% of claim volume to a plan vs 78.7% for DRG. The extra plans have no DRG history to translate, so a smaller step remains at HCP level (Kerendia unrestricted 0.305 -> 0.366). A flag (`ACCESS_DATA_SOURCE_MMIT`) tells the model which source was used.

---

### PHASE 3 — Roll up to each HCP using their patients

**What the plan asked for:** patient-weighted features for Kerendia, Jardiance and Farxiga on all the HCP's paid claims, a 12-month lookback, a geographic fallback for HCPs without mapped plans, Kerendia-vs-competitor features, and a coverage check on the HCP universe.

**What we did:**
* Each patient with a paid claim with the HCP in the month counts once (split equally if on several plans)
* Plans without access data are left out of the share; the share of patients that *are* mapped is itself a feature
* Features are taken at the cohort's lookback end month; nothing dated on or after the prediction month is used
* Geographic fallback: share of insured lives in the HCP's ZIP and state with Kerendia access (MMIT months)

**Example — Dr. A (10 patients):**

| Feature | Calculation | Value |
| --- | --- | --- |
| `PCT_PAT_ACCESS_MAPPED` | 9 mapped / 10 | 0.90 |
| `PCT_PAT_KERENDIA_COVERED` | (6 + 3) / 9 | 1.00 |
| `PCT_PAT_KERENDIA_UNRESTRICTED` | 6 / 9 | 0.67 |
| `PCT_PAT_KERENDIA_PA_OR_ST` | 3 / 9 | 0.33 |
| `PCT_PLANS_KERENDIA_UNRESTRICTED` (NBA 3.0 style) | 1 of 2 plans | 0.50 |

**Read as:** "two thirds of Dr. A's mapped patients can get Kerendia without restriction". The NBA 3.0 plan count would say one half, because it ignores how many patients sit on each plan.

| Asked for | Status | Note |
| --- | --- | --- |
| Patient-weighted parity features, 12-month lookback | Done | 48 features + 5 volume / plan-mix features |
| Geographic fallback | Partly | ZIP and state only (no CBSA); HCP ZIP from the LAAD provider table, not MDM; MMIT months only |
| Source flag (plans / geo / none) | Done | Plus a numeric version and a DRG / MMIT flag |
| Kerendia vs competitor | Done | 8 features |
| Coverage check | Done, on the NBA 3.1 universe | 294,726 HCPs (the plan quoted 221,723, the older v5 universe) |

**Coverage result:** 90.9% (earliest cohort) to 96.4% of HCP rows have plan-based access; from cohort c18 the geographic fallback fills the rest, so no HCP is left with "none".

> **Grain:** one row per HCP x cohort = 8,252,328 rows; 0 leakage; 0 values out of range.  
> **Status:** Done (geo fallback partly).

---

### PHASE 4 — Test the features

**What the plan asked for:** experiments M0-M4 on the NBA 3.1 model, an out-of-time test, a SHAP review and a frozen feature list.

**What we did:** a **quick test model** (predict Kerendia new writers; train on cohorts c18-c24, test on c25-c26), adding one feature family at a time. This measures the value of the features themselves, not the final NBA 3.1 model.

| Experiment | What it contains | Test AUC |
| --- | --- | --- |
| M0 | Patient count only (baseline) | 0.647 |
| M2b | NBA 3.0 style, plan-count | 0.692 |
| M2 | Family 1, patient-weighted | 0.764 |
| M3 | + Family 2 (MMIT-only detail) | 0.767 |
| M4 | + Families 3, 4 and relative access | 0.775 |

*(Figures after the Phase 2b translation, same 25% sample for every run.)*

**Read as:** counting by patient instead of by plan is the biggest gain (+0.072). The new MMIT-only families add a little on top (+0.011 all together; +0.003 for family 2 alone).

| Asked for | Status |
| --- | --- |
| M0, M2, M2b, M3, M4 | Done (quick model) |
| M1 (NBA 3.0's 44 DRG features) | Not done: DRG has no values for the test cohorts; the saved NBA 3.0 model cannot be reused fairly |
| Out-of-time test | Done |
| SHAP review, freeze feature list | Not done: will happen in the full NBA 3.1 model |

> **Status:** Partly done.

---

### PHASE 5 — Production refresh and monitoring

**What the plan asked for:** add the features to the NBA 3.1 pipeline with a regular refresh and data quality monitors.

**What we did:** written up as notes only; nothing is scheduled yet.
* Suggested refresh: monthly, after each MMIT feed (DRG is frozen at Nov 2025)
* Swap in the Payer Spine when delivered and re-run the agreement checks
* Proposed alerts:

| Monitor | Alert when |
| --- | --- |
| Kerendia unrestricted share across plans | moves more than 5 points in a month |
| Share of patients mapped to a plan | below 80% |
| New HPM labels not mapped | any |
| Duplicate rows / future data used / missing months | any |
| Plan-based fill per cohort | below 90% |

> **Status:** Not done (design only). Two monitors in the plan (CONTROL file reconciliation, formulary count drift) are not covered yet.

---

## 4. Feature families: plan vs built

| # | Family | What it describes | Plan expected | Built | Example features |
| --- | --- | --- | --- | --- | --- |
| 1 | DRG parity | Covered, unrestricted, PA/ST, QL, preferred, tier, for 3 drugs, current month and 12-month lookback | 60-80 | **56** (48 parity + 5 volume / plan mix + 3 NBA 3.0 plan-count references) | `PCT_PAT_KERENDIA_UNRESTRICTED`, `PCT_PAT_FARXIGA_COVERED_LOOKBACK`, `PCT_PAT_COMMERCIAL` |
| 2 | MMIT-enhanced | Step therapy product, PA lab rules, PA restrictiveness, Bayer HPM (Kerendia) | 20-30 | **15** | `PCT_PAT_KERENDIA_STEP_REQUIRES_SGLT2`, `PCT_PAT_KERENDIA_PA_EGFR_REQ`, `PCT_PAT_KERENDIA_HPM_UNRESTRICTED` |
| 3 | Access momentum | Improved / worsened / net change over 3 and 6 months, 3 drugs | 12-18 | **18** | `KERENDIA_ACCESS_IMPROVED_L3M`, `FARXIGA_ACCESS_WORSENED_L6M` |
| 4 | Geographic fallback | Lives-weighted Kerendia access by ZIP and state, plus source flags | 8-12 | **7** | `GEO_KERENDIA_UNRESTRICTED_ZIP`, `ACCESS_SOURCE` |
| all | Relative access | Kerendia vs Jardiance and Farxiga | 6-10 | **8** | `KERENDIA_VS_JARDIANCE_ACCESS_ADVANTAGE` |
| | **Total** | | | **104** | |

The plan expects 40 to 70 features to remain after selection in the full NBA 3.1 model; selection has not been run yet.

**When each feature has data:**

| Features | First cohort with data |
| --- | --- |
| Families 1, relative, source flags | All cohorts (c1, from 2023) |
| Family 2 step / PA / MMIT flags, geography | c18 (Oct 2025) |
| PA lab rules (eGFR, UACR, potassium) | c19 (Nov 2025) |
| Bayer HPM groups | c21 (Jan 2026); HPM preferred from Jul 2026 |

---

## 5. Key decisions vs the plan

| Plan decision | Implemented? | How |
| --- | --- | --- |
| D1 Count by patient, not plan | Yes | Each patient counts once per HCP per month; plan count kept only for comparison |
| D2 Use the Bayer Payer Spine | **No** | Spine not delivered; interim MMIT bridge + MASA file |
| D3 Switch from DRG to MMIT in Oct 2025 | Yes | DRG to 202509, MMIT from 202510 |
| D4 Shared definitions for both sources | Yes | Same 6 flags and tier groups; NBA 3.0's Non-Preferred and PA-only / ST-only dropped |
| D5 Formulary as of each month | Yes | Point-in-time lookup on the plan history |
| D6 CKD therapeutic class | Yes | CKD class and CKD indication only; heart failure scope still to confirm |

---

## 6. Quality checks (built into the notebook)

| # | What we checked | Result |
| --- | --- | --- |
| V1 | MMIT's IQVIA bridge covers every MMIT month | Pass |
| V2 | Each drug has an MMIT drug code | Pass |
| V3 | No duplicate plan x month x drug rows | Pass |
| V4 | DRG has every month 2023 to Sep 2025 | Pass after fix (Jun 2025 filled from May) |
| V5 | DRG and MMIT agree at least 90% in the overlap | Pass (lowest 90.6%) |
| V6 | MMIT reaches at least as many claims as DRG | Pass (87.3% vs 78.7%) |
| V7 | No artificial jump at the switch month | Pass after fix (22.67% -> 0.13%) |
| V8 | Every HPM label maps to a group | Pass after fix (both label sets mapped) |
| V9 | PA lab requirements can be found | Pass after fix (taken from the PA criteria table, from Nov 2025) |
| V10 | No future data used | Pass |
| V11 | All shares between 0 and 1 | Pass |
| V12 | One row per HCP per cohort | Pass (8,252,328 rows) |
| V13 | Bayer Payer Spine available | **Not passed** (not delivered) |
| V14 | Kerendia access stable month to month | Pass, explained: one formulary family (61825-61827, 2,969 plans) added PA/ST in Sep 2026; to confirm with Market Access |

**13 of 14 passed.**

A separate, independent review (`53_mmit_market_access_qc.md`) re-checked the output directly: row count, cohorts, no future data, value ranges and 6 sample doctors recomputed independently from the inputs all match. It also lists follow-up actions, mainly making the notebook re-runnable end to end and reviewing two competitor tier features whose pattern changes between the DRG and MMIT years.

## 7. Readiness gates

| Gate | Meaning | Result |
| --- | --- | --- |
| G0 | Payer mapping and alignment | **Partial**: alignment passes, Spine missing |
| G1 | Unified access table | **Pass** |
| G2 | HCP feature table quality | **Pass** |
| G3 | Predictive value | **Partial**: patient weighting clearly better (+0.072 AUC); MMIT families together just clear the +0.01 bar (+0.011), family 2 alone does not (+0.003) |

---

## 8. What changed from the plan, and why

| # | Change | Why | Effect |
| --- | --- | --- | --- |
| 1 | Interim MMIT bridge + MASA file instead of the Payer Spine | Spine not delivered | Kerendia business rules (patient assistance, copay-card plans) not applied yet |
| 2 | DRG months translated into MMIT terms (Phase 2b) | Removes the false 22.7% jump at the switch | Continuous history for training |
| 3 | HPM: both old and new label sets mapped | MMIT changed labels in Jul 2026 | HPM usable from Jan 2026 |
| 4 | PA lab rules from MMIT's PA criteria table | PA notes contain no lab text | Available from Nov 2025 |
| 5 | PA restrictiveness as a share, not an average | MMIT gives a category, not a number | 1 feature instead of a mean |
| 6 | Momentum built from our own access table | Simpler and consistent with the levels | Same meaning as planned |
| 7 | Geography by ZIP and state only, ZIP from LAAD | No CBSA link; MDM ZIP not used | 4 geo features |
| 8 | DRG June 2025 filled from May 2025 | File missing in source | Cohort c14 keeps access data |
| 9 | Quick test model instead of full NBA 3.1 runs; M1 not run | Full model not yet ready; DRG has no values for test cohorts | Final selection still to do |
| 10 | NBA 3.1 universe of 294,726 HCPs | Current NBA 3.1 universe | Plan referred to the older 221,723 universe |

---

## 9. Open points

**Questions for Market Access** (background: D1 in 9.1, V14 in 9.2, C1 in 9.3, C3 in 9.4)

| # | Question | Why it matters |
| --- | --- | --- |
| D1 | Is our patient definition close to yours? | It is the unit of every feature |
| B7 / B8 / B10 | Payer Spine keys, Kerendia business rules, DRG history coverage | Needed to replace the interim mapping |
| V14 | Is the Sep 2026 change on formulary family 61825-61827 (PA/ST added for Kerendia) a real payer change or an MMIT coding change? Which payer / PBM? | Moves Kerendia unrestricted by -9.4 points |
| C1 | Is Farxiga's access deterioration linked to generic dapagliflozin? | Competitor features |
| C3 | Should the heart failure indication be in scope? | Only CKD is used today |

### 9.1 Background to D1 — count by patient, not by plan

The question every access feature answers: *for this HCP in this month, what share of their access is, for example, "Kerendia unrestricted"?*

* **NBA 3.0 (by plan):** list the plans the HCP's patients are on and count each plan once. A plan with 1 patient weighs the same as a plan with 300.
* **NBA 3.1 (by patient):** each patient with a paid claim with the HCP in the month counts once; the feature is the share of those patients whose plan has the status. A patient on two plans counts half for each. Patients on plans without access data are left out of the share, and the share that *is* mapped is its own feature (`PCT_PAT_ACCESS_MAPPED`).

*Example — Dr. A, 10 patients:*

| Plan | Patients | Kerendia unrestricted? |
| --- | --- | --- |
| Plan X | 8 | Yes |
| Plan Y | 1 | No |
| Plan Z | 1 | No |

| Method | Calculation | Result |
| --- | --- | --- |
| By plan (NBA 3.0) | 1 of 3 plans unrestricted | 0.33 |
| By patient (NBA 3.1) | 8 of 10 patients unrestricted | 0.80 |

Dr. A's patients mostly have easy access to Kerendia; counting by plan hides this because two small plans outweigh the plan most patients are on.

*Why it was chosen:*
* It reflects what the HCP actually faces when prescribing.
* It gave the largest single gain in the Phase 4 test: **+0.072 AUC**, vs +0.011 for all new MMIT-only features together.
* The two methods give clearly different pictures: on cohort c19, the 3.1 patient-based Kerendia unrestricted share correlates only 0.50 with the NBA 3.0 plan count, and its average is higher (0.369 vs 0.270).

*What was kept:* 3 plan-count features (`PCT_PLANS_KERENDIA_COVERED`, `_UNRESTRICTED`, `_PA_OR_ST`) for comparison with NBA 3.0 only.

*What we need from Market Access:* confirm that "a patient with a paid claim with the HCP in the month, on any product" matches how you think of an HCP's patient base (for example, whether you would restrict to CKD patients or use a longer window).

### 9.2 Background to V14 — the Sep 2026 drop in Kerendia access

**What V14 checks:** that Kerendia access does not jump sharply from one month to the next without a reason. Payers change formularies slowly, so a large one-month move is either a real payer decision or a data problem, and every such move must be explained before the features are used.

**What it found:** in **Sep 2026** the Kerendia unrestricted share dropped by about **9.4 points** in a single month.

**Cause:** almost all of the drop traces to one family of related MMIT formularies, **IDs 61825-61827**. In that month they added a prior authorisation or step therapy requirement for Kerendia. These formularies are used by **2,969 IQVIA plans**, enough to move the national figure.

**Status:** Pass, explained. The cause is known and it is not a pipeline error; the data is kept as delivered. What is not known is which of these it is:

| Possibility | What it would mean | Effect on the model |
| --- | --- | --- |
| Real payer change | A payer / PBM really tightened Kerendia access | Keep as is; the model should learn from it |
| MMIT coding change | The data provider relabelled these formularies | The drop is artificial; the affected months would need correcting |

**Why it matters:** the latest cohort (c28) uses access as of Aug 2026, so Sep 2026 is not yet in any of the 28 cohorts. It will enter the features at the next refresh and in production scoring, so the answer is needed before then.

**What we need from Market Access:** which payer or PBM sits behind formulary family 61825-61827, and whether the Sep 2026 PA / step therapy change for Kerendia is real.

### 9.3 Background to C1 — is the Farxiga access decline driven by generic dapagliflozin?

**What we see:** from May 2026, Farxiga's formulary position worsens sharply while Jardiance stays flat. Across IQVIA plans, Farxiga covered falls from about 97% (Oct 2025 - Apr 2026) to 68.7% (Oct 2026), unrestricted from about 75% to 46.7%, and preferred from about 90% to 47.7%. At HCP level, `FARXIGA_ACCESS_WORSENED_L3M` is non-zero for 13.9% of training rows but 92.6% of holdout rows.

**Timing:** the first US generic dapagliflozin was approved by the FDA on 6 Apr 2026 and launched on 10 Apr 2026. The Farxiga decline starts the following month and is steepest between Jun and Jul 2026.

**MMIT formularies, CKD class (number of formularies):**

| Month | Farxiga preferred | Farxiga not covered | Generic preferred | Generic not covered |
| --- | --- | --- | --- | --- |
| Oct 2025 | 1,374 | 108 | 117 | 1,021 |
| Apr 2026 | 1,362 | 106 | 244 | 447 |
| May 2026 | 1,291 | 121 | 417 | 294 |
| Jul 2026 | 982 | 397 | 822 | 191 |
| Oct 2026 | 860 | 414 | 959 | 160 |

As Farxiga loses preferred status, the generic gains it, on the same formularies.

**Formulary by formulary (Apr vs Oct 2026, 2,051 formularies):**

| Farxiga status Apr -> Oct | Formularies | Generic preferred in Oct | Generic newly preferred |
| --- | --- | --- | --- |
| Worsened | 606 | 79.2% | 384 |
| Unchanged | 1,399 | 46.5% | 424 |
| Improved | 46 | 54.3% | 14 |

Formularies that downgraded Farxiga are much more likely to prefer the generic (79% vs 47%), the expected pattern of a brand-to-generic switch. Public example: CVS Caremark's Federal Employee Program moved generic dapagliflozin to preferred and brand Farxiga to non-preferred from 1 Oct 2026.

**Our reading:** the decline is consistent with a real, generic-driven market change, not a data error, so the Farxiga and Kerendia-vs-Farxiga features are kept as they are.

**Limits:**
* About 21% of formularies that downgraded Farxiga do not prefer the generic, so other reasons (rebates, exclusions) may also play a role.
* Generic coverage already rose in Jan 2026, before the FDA approval; not yet explained.
* Generic counts combine the 5 mg and 10 mg products.

**What we need from Market Access:** confirm that the Farxiga downgrades are driven by generic dapagliflozin, and flag any payers or PBMs where another reason applies.

### 9.4 Background to C3 — should heart failure be in scope?

**Why it comes up:** MMIT records a drug's formulary status separately for each therapeutic class, and all three drugs are listed under both CKD and heart failure. Today the features use **CKD only** (decision DEC-06), because CKD is the NBA 3.1 target indication. Restrictions and PA lab rules are also taken from CKD rows only.

| Drug | Classes in MMIT (Oct 2026, 2,073 formularies each) | Used today |
| --- | --- | --- |
| Kerendia | CKD, heart failure, cardiovascular agents | CKD |
| Jardiance | CKD, heart failure | CKD |
| Farxiga | CKD, heart failure, blood glucose regulators | CKD |

**Would adding heart failure change the features?** For Kerendia's formulary status, very little: in Oct 2026 its CKD and heart failure statuses are identical on all 2,073 formularies (one month and status only checked; restrictions not compared). Heart failure could still matter for:
* PA criteria written for the heart failure indication, which can differ from CKD (for example ejection fraction instead of eGFR / UACR)
* Competitor access in heart failure, where Jardiance and Farxiga are widely used
* The patient base itself, if heart failure patients and prescribers are part of the Kerendia target (links to D1)

| Answer | What changes |
| --- | --- |
| CKD only | Nothing; C3 is closed |
| CKD and heart failure | Add heart failure versions of the restriction and PA features; possibly widen the patient definition |

**What we need from Market Access:** confirm whether the Kerendia NBA use case is CKD only, or whether heart failure patients and prescribers should be in scope.

### 9.5 For the NBA team

* Run the full NBA 3.1 model with the access block, SHAP review and feature freeze (Phase 4)
* Run M1 (NBA 3.0's 44 DRG features) on a DRG-era test window
* Trim trailing spaces in MMIT's restrictiveness rating ("R ") and rebuild
* The DRG mapped share drops from about 0.865 to 0.79 from Mar 2025 (MASA file dated Jan 2025 is getting stale)
* Schedule the refresh and the data quality monitors (Phase 5)
