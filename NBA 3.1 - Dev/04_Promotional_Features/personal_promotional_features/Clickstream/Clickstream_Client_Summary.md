# ClickStream / CLM Features: NBA 3.0 vs NBA 3.1

**Audience:** Kerendia brand, analytics, field-force excellence and CRM teams  
**Scope:** ClickStream / CLM (Closed Loop Marketing): Kerendia tablet content (slides, iVAs, videos) shown by a sales rep during a call, and how the doctor reacted to it  
**Notebook:** `Clickstream/clickstream_feature` (rewrite of NBA 3.0 `Archive/18_promotional_ClickStream_features`)  
**Output:** UC feature table `kerendia_nba_3_1.fv_promotional_personal_clickstream` (one row per `PROVIDER_ID` x cohort cutoff)  
**Date:** 14 December 2026

> Face-to-face calls themselves (frequency, reach, call mix), samples, iRep email, MSL and speaker programs are **not** in this family. Each has its own feature notebook. This family only describes what happened **on the tablet** during calls.

---

## Summary in one page

* **The problem.** In NBA 3.0, **none** of the 24 ClickStream features was kept by the model (0 of 752 features). Only 3,237 doctors had a value.
* **Why.** (1) The "average" features were sums of daily averages, so they grew with the number of call days like the totals. (2) Only the single longest piece of content per call was counted; summing all content gives **1.72x** more time, so about **42%** of the tablet time was lost. (3) There was no call count, even though the code created a helper column for it. (4) One inference cohort only, keyed on BH_ID. (5) Six highly correlated windows (1 to 6 months) of the same four duration sums. (6) The content shown and the doctor's reaction were never used.
* **What NBA 3.1 does.** Same source table, keyed on **`PROVIDER_ID`** (NBA 3.1 HCP universe only), on the team's **28 promotional cohorts c1 to c28** (dynamic anchor day, currently day 28), with **1 / 3 / 6 / 12 month windows**. It counts **CLM calls**, sums **all** content time per call (capped for outliers), builds **true** per-call averages and adds recency, trend, content breadth, the **doctor's positive-reaction share**, the **share of the doctor's Kerendia calls that used the tablet** and **content-theme flags** (heart failure / dual indication, coverage). **22 fixed features.**
* **What this gives the business.** The model can separate doctors whose reps actually present Kerendia material from doctors who are only called on, see which doctors react positively to the content, and know whether the doctor has already seen the HF / dual-indication and coverage stories.
* **Main open points.** Unit of the two duration fields (section 8). ClickStream is classed as **personal promotion** (CLM is shown by reps during calls): table `fv_promotional_personal_clickstream`, folder `personal_promotional_features/Clickstream` (14 Dec 2026).

---

## 1. NBA 3.0 compared with NBA 3.1

### 1.1 Data sources used by NBA 3.0

| Source (Snowflake) | What one row is | Columns used | Role |
| --- | --- | --- | --- |
| `CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_CLKSTRM` | One piece of tablet content (key message) used in one call | `CALL_ID`, `BAYER_HCP_ID` (BH_ID), `DATE_ID` (yyyyMMdd), `USAGE_DUR`, `PRESN_DUR`; filter `BAYER_PROD_NM = 'KERENDIA'`, `DATE_ID <=` max lookback end | Time measures |
| `CPH_DB_PROD.MODEL_V2.FACT_CALL` + `MAP_CUSTOMER_XREF` | One call record; the cross-reference maps the Veeva customer to the Bayer ID | `CALL_ID` only (filters: `STAT = 'SUBMITTED_VOD'`, `DETL_PROD = 'KERENDIA'`, BH_ID not `BHO%`) | Keeps only submitted Kerendia calls to doctors |
| `hcp_level_model/dev_folder/query_output/promotional_features_hcp_model_cohort_anchor_dates.csv` | Lookback start / end of the cohort | `COHORT`, `LOOKBACK_START_DATE`, `LOOKBACK_END_DATE` | Time frame |

### 1.2 How each NBA 3.0 feature was made

1. Read the ClickStream rows and the submitted Kerendia call IDs (no date filter on the calls).
2. **One row per call:** keep the row with the highest `USAGE_DUR` (ties: highest `PRESN_DUR`).
3. Inner join to the submitted call IDs; drop rows without BH_ID or with a `BHO` (organisation) ID.
4. Per BH_ID x day: `TOTAL_USAGE_DURATION` = sum, `TOTAL_PRESN_DURATION` = sum, `AVG_USAGE_DURATION` = mean, `AVG_PRESN_DURATION` = mean.
5. Cross join with the cohort dates, keep days in the lookback, `HCP_COHORT_ID` = BH_ID + `_` + cohort.
6. Fill a daily calendar with 0 and take rolling **sums** of all 4 columns over 30, 60, 90, 120, 150 and 180 rows (days).
7. Keep the row of the lookback end date, prefix `CLICKSTREAM_`, save.

**24 features** = 4 measures x 6 windows:

| NBA 3.0 feature (N = 1..6) | Meaning | Problem |
| --- | --- | --- |
| `CLICKSTREAM_TOTAL_USAGE_DURATION_IN_LAST_N_MONTH` | Sum of the longest content usage time per call in the last N x 30 days | Ignores all but one content item per call |
| `CLICKSTREAM_TOTAL_PRESN_DURATION_IN_LAST_N_MONTH` | Same for presentation time | Same |
| `CLICKSTREAM_AVG_USAGE_DURATION_IN_LAST_N_MONTH` | **Sum** of daily average usage time | Not an average: grows with the number of call days |
| `CLICKSTREAM_AVG_PRESN_DURATION_IN_LAST_N_MONTH` | **Sum** of daily average presentation time | Same |

Model use: 0 of 24 kept by the NBA 3.0 LightGBM model (752 features, SHAP file checked 26 Oct 2026, see `13_clickstream_clm_nba_3_0.md`).

### 1.3 What the data shows today (profiling 14 Dec 2026, Kerendia rows since 1 Jun 2023)

| Finding | Evidence | Consequence for NBA 3.1 |
| --- | --- | --- |
| **A. Volume is small but steady** | 111,635 rows, 43,153 calls, 13,913 BH_IDs; about 300 to 900 doctors with CLM per month; data to 12 Dec 2026 | Expect few doctors per cohort; sparse features need clear defaults |
| **B. NPI is available** | `HCP_NPI_NUM` is a valid 10-digit NPI on 97.9% of rows | Use the same NPI -> `PROVIDER_ID` route as HQ Email, BH_ID as fallback |
| **C. Several content items per call** | 2.6 rows and about 1.9 key messages per call; sum of all rows = 1.72x the max-per-call time | Sum all content per call (NBA 3.0 lost ~42% of the time) |
| **D. Most calls are submitted Kerendia calls** | 40,333 of 43,153 calls (93.5%) match a `SUBMITTED_VOD` Kerendia call | Keep the NBA 3.0 rule (drop the 6.5% unmatched) |
| **E. The content and the reaction are recorded** | `CLM_PRESN_NM` 135 presentations (top: BACC Standalone iVA, BACC Standalone Vault, Dynamic Coverage iVA, Digital MVA, 2024 HCP MVA with Patient Profiles, Dual Indication MVA); `KEY_MSG_NM` 195 key messages; `KEY_MSG_RACTN` Neutral 61,571 / Positive 49,750 / Negative 299 rows; `KEY_MSG_GRP` always NULL | New breadth, reaction and theme features |
| **F. Durations are skewed, unit unknown** | Usage median 413, max 850,559; presentation median 39, max 11,309 (all history) | Cap per-call totals at the 99th percentile; confirm unit with the CLM team |

### 1.4 What changed in NBA 3.1

| Topic | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| Source | `ANLT_BASE_FACT_CLKSTRM` + `FACT_CALL` | Same two tables, read live from Snowflake; content, key message and reaction columns added |
| Doctor key | BH_ID (`HCP_COHORT_ID` = BH_ID + `_I01`) | `PROVIDER_ID`: NPI (`HCP_NPI_NUM`, else BH_ID -> NPI) -> `PROVIDER_ID` via `SOURCE_PROVIDER_BHID_NPI_MAPPING`, else BH_ID -> `PROVIDER_ID`; NBA 3.1 HCP universe only; ties to the smallest `PROVIDER_ID` |
| Time grain | One inference cohort | 28 team promotional cohorts c1 to c28 (`cohorts/promotional/cohorts.parquet`; c1-c24 training, c25-c26 testing, c27-c28 holdout) |
| Windows | 30 to 180 days (6 windows) | 1 / 3 / 6 / 12 months ending on the cohort cutoff, inclusive: `(cutoff - w months, cutoff]` |
| Content per call | Longest item only | All items summed; per-call total capped at the 99th percentile of training-period calls |
| Averages | Sum of daily averages | True average per CLM call |
| Call count | Not built | CLM calls per window |
| Content and reaction | Not used | Distinct presentations / key messages, positive-reaction share, theme flags |
| Rows | Doctors with CLM only (3,237) | Every universe doctor x cohort, with documented defaults |
| Feature list | 24 window sums | **22 fixed features** with manifest and expected schema |
| Quality checks | None | QC gate (section 7); the notebook refuses to write when a check fails |

---

## 2. Step-by-step feature creation (NBA 3.1)

| Step | What happens | Why / business rule |
| --- | --- | --- |
| **1. Configuration** | Source tables, universe, cohort file, mapping tables, output paths, windows 1/3/6/12, load start 1 Jun 2023, cap percentile 0.99 | All rules in one place |
| **2. Team cohorts and self-test** | Reads the 28 promotional cohorts and checks c28's cutoff against the stored anchor day | Same cohorts as every other promotional block |
| **3. Load ClickStream and calls** | Kerendia ClickStream rows since 1 Jun 2023 and submitted Kerendia calls (`CALL_ID`, doctor, `DATE_ID`) staged as parquet | c1's 12-month window starts in June 2023, so every cohort has a full year |
| **4. Doctor key** | NPI -> `PROVIDER_ID`, else BH_ID -> `PROVIDER_ID`; universe only | Same key as the other NBA 3.1 promotional blocks |
| **5. Call-level facts** | Inner join to submitted Kerendia calls; one row per call with summed usage / presentation time (capped), key messages, presentations and reactions | Fixes the NBA 3.0 longest-item rule |
| **6. Cross join with cohorts** | Each call joins every cohort whose cutoff is on or after the call date | No information after the cutoff |
| **7. Build features** | 22 features per `PROVIDER_ID` x cohort (section 3) | |
| **8. Fixed schema and manifest** | Checks the columns against the fixed list; writes a manifest with the default for doctors without CLM | Same columns every run |
| **9. QC gate** | Section 7 | |
| **10. Write** | `write_feature_view(final, "clickstream")` -> UC feature table, PK (`PROVIDER_ID`, `CUTOFF_DATE_TS`) | Same writer as the other 11 promotional channels |

---

## 3. NBA 3.1 features (22)

| Group | Feature | Rule | Why it helps NBA 3.1 |
| --- | --- | --- | --- |
| **Volume** | `CLICKSTREAM_CALLS_1M`, `_3M`, `_6M`, `_12M` | Distinct submitted Kerendia calls with CLM content in the window | The reach signal NBA 3.0 meant to build; the most direct measure of digital detailing exposure |
| **Duration** | `CLICKSTREAM_USAGE_DUR_3M`, `_6M`, `_12M`; `CLICKSTREAM_PRESN_DUR_3M`, `_12M` | Sum of all content time per call (capped), summed over calls in the window | Depth of the detail, fixed to include every content item |
| **True averages** | `CLICKSTREAM_AVG_USAGE_DUR_PER_CALL_6M`, `_12M`; `CLICKSTREAM_AVG_PRESN_DUR_PER_CALL_12M` | Duration / CLM calls in the window; NULL without calls | Separates "many short calls" from "few long, engaged calls" |
| **Recency** | `CLICKSTREAM_DAYS_SINCE_LAST_CALL` | Days from the last CLM call (since Jun 2023) to the cutoff; NULL if never | NBA timing: a doctor detailed last week needs a different next action than one not seen for months |
| **Trend** | `CLICKSTREAM_CALLS_3M_VS_PRIOR_3M` | (calls last 3M - prior 3M) / (sum), -1 to +1; NULL if both 0 | Shows whether CLM use is growing or fading for this doctor |
| **Consistency** | `CLICKSTREAM_ACTIVE_MONTHS_12M` | Distinct months with a CLM call in the last 12 months | Steady relationship vs a one-off visit |
| **Content breadth** | `CLICKSTREAM_DISTINCT_PRESENTATIONS_12M`, `CLICKSTREAM_DISTINCT_KEY_MESSAGES_12M` | Distinct `CLM_PRESN_NM` / `KEY_MSG_NM` shown in 12 months | How much of the Kerendia story the doctor has seen; NBA can propose content not yet shown |
| **Reaction** | `CLICKSTREAM_POSITIVE_REACTION_SHARE_6M`, `_12M` | Key-message rows with reaction `Positive` / rows with a reaction; NULL without reactions | The only direct, rep-recorded receptivity signal for content; a strong candidate for propensity |
| **CLM share of calls** | `CLICKSTREAM_SHARE_OF_KERENDIA_CALLS_6M` | CLM calls / all submitted Kerendia calls to the doctor in 6 months, capped at 1; NULL without calls | Tells apart reps who use the tablet from reps who do not; no F2F feature captures this |
| **Content themes** | `CLICKSTREAM_HF_DUAL_INDICATION_FLAG_12M`, `CLICKSTREAM_COVERAGE_CONTENT_FLAG_12M` | 1 if a presentation / key message mentioning dual indication / heart failure (or coverage / access / formulary / savings) was shown in 12 months | Ties to the new HF indication and to market-access messaging; NBA can tell whether the doctor has already heard these stories |

Defaults for doctors without CLM (column `NULL_IN_COMBINE` of the manifest): counts, durations and flags 0; averages, rates, shares, trend and days-since NULL.

---

## 4. Business explanation

| Business question | Features | How NBA can use it |
| --- | --- | --- |
| Does the rep actually present Kerendia material to this doctor? | Calls, CLM share of calls | Recommend CLM-led calls where it is missing; weigh F2F impact by content use |
| How much time does the doctor give to our material? | Durations, true averages | Engagement depth signal for prioritisation |
| Is the doctor receptive? | Positive-reaction share | Prioritise follow-ups with receptive doctors; change message for unreceptive ones |
| What has the doctor already seen? | Breadth, theme flags | Next best content (e.g. HF / dual indication if not yet shown) |
| Is engagement current and rising? | Days since last call, trend, active months | Timing of the next action |

---

## 5. Changes in preprocessing

| Step | NBA 3.0 | NBA 3.1 | Effect |
| --- | --- | --- | --- |
| Content per call | Longest item | All items summed, capped at p99 | ~42% more time counted; outliers bounded |
| Average | Sum of daily means | Total / calls | A real average |
| Calls | Any date | Submitted Kerendia, any date, joined by `CALL_ID` | Same scope as NBA 3.0 |
| Doctor key | BH_ID | `PROVIDER_ID`, universe only | Joins directly in combine |
| Time window | 30-180 days, one cohort | 1/3/6/12 months, 28 cohorts, cutoff inclusive | No leakage; full windows for every cohort |
| Missing values | Doctors without CLM absent | One row per universe doctor x cohort with defaults | Consistent with the other promotional tables |

---

## 6. Inputs and outputs

* **Inputs:** Snowflake `ANLT_BASE_FACT_CLKSTRM`, `FACT_CALL`, `MAP_CUSTOMER_XREF`; `kerendia_nba_3_1_volume/HCP_Universe_without_call_hcps/`; `kerendia_nba_3_1_volume/cohorts/promotional/cohorts.parquet`; `kerendia_nba_3.SOURCE_PROVIDER_BHID_NPI_MAPPING`; `kerendia_oe_journey.kerendia_oe_npi_bhid_mapping_inference`.
* **Outputs:** `kerendia_nba_3_1.fv_promotional_personal_clickstream`; staging, `feature_manifest.parquet` and `expected_schema.json` in `kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/clickstream_nba_3_1/`.

---

## 7. Run results and quality checks

**Run of 14 Dec 2026** (notebook `clickstream_feature`, serverless).

* **Load:** 111,635 ClickStream rows (43,153 calls, 13,913 BH_IDs, 1 Jun 2023 to 12 Dec 2026); 1,859,716 submitted Kerendia calls.
* **Doctor key:** 99.7% of rows have an NPI; 97.1% reach a universe `PROVIDER_ID` (universe 294,726).
* **Calls:** 40,295 of 43,153 ClickStream calls (93.4%) are submitted Kerendia calls; 39,092 calls on 12,221 universe doctors are kept, one doctor per call.
* **Duration cap (p99 of training calls, up to 28 May 2026):** usage 27,039, presentation 3,506; 384 / 451 calls capped. All items summed = 1.70x the NBA 3.0 longest-item time. **Note:** the capped usage is only 47% of the uncapped total, so a few very long calls hold most of the recorded time. This is another reason to confirm the unit and how usage time is logged.
* **Output:** `kerendia_nba_3_1.fv_promotional_personal_clickstream`, 8,252,328 rows (294,726 x 28), 22 features, PK (`PROVIDER_ID`, `CUTOFF_DATE_TS`); 263,859 doctor x cohort rows have CLM history.

**Quality checks: 17 passed / 0 not passed**

| Check | Result |
| --- | --- |
| QC1 `HCP_COHORT_ID` unique | Passed (8,252,328 keys) |
| QC2 no event after the cutoff | Passed |
| QC3 fixed schema | Passed |
| QC4 / 4b / 4c / 4d universe only, one row per doctor x cohort, every history row kept, defaults correct | Passed |
| QC5 reaction shares and CLM share in [0, 1] | Passed |
| QC6 trend in [-1, 1]; QC7 days since >= 0; QC8 nested windows | Passed |
| QC9 / 9b CLM calls 12M per cohort = direct Snowflake count | Passed (0 of 28 cohorts differ; 39,092 = 39,092) |
| QC10 hand recompute (calls 3M, usage 12M, positive share 12M) for 5 c28 doctors | Passed (5 of 5) |
| QC11 NBA 3.0 longest-item time <= NBA 3.1 all-item time | Passed (ratio 1.70) |
| Read-back: rows = distinct PK = 294,726 x 28, cutoffs match `cohorts.parquet` | Passed |

**By cohort (selected):**

| Cohort | Dataset | Cutoff | Doctors with CLM 12M | Doctors with CLM 3M | CLM calls 3M | Avg positive share 12M | Avg CLM share of calls 6M | Doctors HF content 12M | Doctors coverage content 12M |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| c1 | Training | 2024-06-28 | 6,376 | 2,488 | 4,615 | 0.338 | 0.408 | 0 | 21 |
| c8 | Training | 2025-01-28 | 5,287 | 1,451 | 1,877 | 0.329 | 0.351 | 0 | 1,688 |
| c14 | Training | 2025-07-28 | 4,344 | 1,060 | 1,655 | 0.358 | 0.379 | 87 | 3,367 |
| c20 | Training | 2026-01-28 | 3,994 | 1,051 | 1,461 | 0.414 | 0.421 | 1,208 | 2,360 |
| c25 | Testing | 2026-06-28 | 3,084 | 884 | 1,163 | 0.492 | 0.433 | 1,673 | 315 |
| c28 | Holdout | 2026-09-28 | 3,096 | 1,029 | 1,388 | 0.519 | 0.372 | 1,585 | 0 |

**What the cohorts show:**

* **CLM reach is falling:** doctors with CLM in 12 months go from 6,376 (c1) to about 3,100 (c24 to c28).
* **Doctors react more positively over time:** the average positive share rises from 0.33 to 0.52.
* **HF / dual-indication content first appears in c14 (Jul 2025)** and reaches about 1,600 to 1,700 doctors from c24 on. This fits the HF indication launch.
* **Coverage content stops:** it peaks at 3,367 doctors (c14), then falls to 0 in c26 to c28. The flag has no positive values in the holdout cohorts. Review it before modelling (it may act as a time proxy).
* **Sparse:** CLM calls 12M are non-zero on 1.52% of doctor x cohort rows, and CLM calls 1M on 0.20%. Rates, averages and days-since are NULL for doctors without CLM.

---

## 8. Open decisions

| Topic | Decision | Why | Alternative |
| --- | --- | --- | --- |
| Feature-table family | **Done (14 Dec 2026):** personal promotion, `fv_promotional_personal_clickstream`, folder `personal_promotional_features/Clickstream` | CLM is delivered by reps during calls | - |
| Duration unit | Used as recorded, per-call total capped at p99 of training-period calls | Unit not documented; max values look like outliers | Confirm unit (seconds?) with the CLM / Veeva team, then convert |
| Unmatched calls (6.5%) | Dropped | Same rule as NBA 3.0 (submitted Kerendia calls only) | Keep them as CLM activity |
| Rows | Every universe doctor x cohort | Same as HQ Email (D9) and the other promotional tables | Only doctors with CLM |
| Pipeline | **In the combine step (14 Dec 2026):** 22 features + `CLK_HISTORY_MONTHS` in `fv_combined_physician_data` (category Promotional - personal). Not yet in the promotional job | Job needs team sign-off | Add as a task of job 709387065218991 |
| Overlap with F2F | CLM share uses submitted Kerendia calls as the denominator | Gives a signal F2F does not have | Drop it if the F2F block adds a CLM flag |
| Coverage flag drift | Kept, flagged for review | 0 in c26-c28 because the coverage content stopped | Drop it, or keep it only if feature selection shows a stable effect |
| Writer registry | **Done (14 Dec 2026):** `"clickstream": ("personal", "COHORT", "SVC_DT")` in `FV_CHANNELS` of `feature_view_writer` (_sa and shared repo) | Needed by the combine step | - |
| Repo | Built in the `_sa` folder you named | Your request | Copy to the shared `kerendia_nba_3_1_develop` repo, branch `combine` |

---

## 9. Feature profile (all 28 cohorts, 8,252,328 rows)

Read from `kerendia_nba_3_1.fv_promotional_personal_clickstream` (then named `fv_promotional_non_personal_clickstream`) on 14 Dec 2026 (notebook cell "Feature profile").

* **Fill rate** = % of all rows that are not NULL.
* **Zero rate** = % of all rows equal to 0.
* **Min, max, mean, median** are taken over the non-NULL values. Doctors without CLM have 0 for counts, durations and flags, so for those features the median is 0.
* **Mean / median non-zero** are taken over values different from 0, which shows the typical value for doctors who do have CLM activity.
* Durations are in the source unit, which is not documented, and each call is capped at p99.

| Feature | Fill rate % | Zero rate % | Min | Max | Mean | Median | Mean non-zero | Median non-zero |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `CLICKSTREAM_CALLS_1M` | 100 | 99.799 | 0 | 9 | 0.0024 | 0 | 1.21 | 1 |
| `CLICKSTREAM_CALLS_3M` | 100 | 99.514 | 0 | 19 | 0.0077 | 0 | 1.58 | 1 |
| `CLICKSTREAM_CALLS_6M` | 100 | 99.152 | 0 | 34 | 0.0165 | 0 | 1.95 | 1 |
| `CLICKSTREAM_CALLS_12M` | 100 | 98.478 | 0 | 64 | 0.0375 | 0 | 2.46 | 1 |
| `CLICKSTREAM_USAGE_DUR_3M` | 100 | 99.694 | 0 | 61,220 | 5.95 | 0 | 1,945.43 | 28 |
| `CLICKSTREAM_USAGE_DUR_6M` | 100 | 99.420 | 0 | 88,259 | 13.30 | 0 | 2,294.22 | 42 |
| `CLICKSTREAM_USAGE_DUR_12M` | 100 | 98.831 | 0 | 122,394 | 32.13 | 0 | 2,748.86 | 63 |
| `CLICKSTREAM_PRESN_DUR_3M` | 100 | 99.542 | 0 | 10,518 | 1.58 | 0 | 345.64 | 26 |
| `CLICKSTREAM_PRESN_DUR_12M` | 100 | 98.565 | 0 | 20,262 | 7.25 | 0 | 505.01 | 56 |
| `CLICKSTREAM_AVG_USAGE_DUR_PER_CALL_6M` | 0.848 | 0.268 | 0 | 27,039 | 1,129.32 | 4 | 1,651.97 | 23.25 |
| `CLICKSTREAM_AVG_USAGE_DUR_PER_CALL_12M` | 1.522 | 0.353 | 0 | 27,039 | 1,299.88 | 7.5 | 1,692.67 | 30 |
| `CLICKSTREAM_AVG_PRESN_DUR_PER_CALL_12M` | 1.522 | 0.087 | 0 | 3,506 | 272.73 | 20 | 289.34 | 26 |
| `CLICKSTREAM_DAYS_SINCE_LAST_CALL` | 3.197 | 0.008 | 0 | 1,215 | 423.53 | 385 | 424.64 | 386 |
| `CLICKSTREAM_CALLS_3M_VS_PRIOR_3M` | 0.848 | 0.075 | -1 | 1 | -0.0739 | 0 | -0.081 | -0.333 |
| `CLICKSTREAM_ACTIVE_MONTHS_12M` | 100 | 98.478 | 0 | 13 | 0.0305 | 0 | 2.01 | 1 |
| `CLICKSTREAM_DISTINCT_PRESENTATIONS_12M` | 100 | 98.565 | 0 | 17 | 0.0274 | 0 | 1.91 | 1 |
| `CLICKSTREAM_DISTINCT_KEY_MESSAGES_12M` | 100 | 98.478 | 0 | 21 | 0.0366 | 0 | 2.40 | 2 |
| `CLICKSTREAM_POSITIVE_REACTION_SHARE_6M` | 0.848 | 0.493 | 0 | 1 | 0.397 | 0 | 0.949 | 1 |
| `CLICKSTREAM_POSITIVE_REACTION_SHARE_12M` | 1.522 | 0.914 | 0 | 1 | 0.376 | 0 | 0.940 | 1 |
| `CLICKSTREAM_SHARE_OF_KERENDIA_CALLS_6M` | 0.847 | 0 | 0.022 | 1 | 0.394 | 0.273 | 0.394 | 0.273 |
| `CLICKSTREAM_HF_DUAL_INDICATION_FLAG_12M` | 100 | 99.785 | 0 | 1 | 0.0021 | 0 | 1 | 1 |
| `CLICKSTREAM_COVERAGE_CONTENT_FLAG_12M` | 100 | 99.448 | 0 | 1 | 0.0055 | 0 | 1 | 1 |

**How to read it:**

* **The features are very sparse.** Only 1.5% of doctor x cohort rows have a CLM call in the last 12 months, and only 0.2% in the last month.
* **Durations are heavily skewed.** The mean usage per call is about 1,650 to 1,690, while the median is only 23 to 30. A small number of very long sessions drives the mean, even after the p99 cap. A log transform or rank-based model handling is advisable.
* **Reaction shares are close to all-or-nothing.** Among doctors with a reaction, the median positive share is 1, and the overall mean is pulled down by doctors whose reactions were all Neutral. Doctors without any reaction are NULL.
* **Days since last call:** this is the only feature that uses the full history since Jun 2023. 3.2% of rows have a value, and the median is about 385 days. Most doctors with CLM history last saw the tablet more than a year before the cutoff.

---

## 10. Why the two content-theme flags need a review before modelling

Calls with theme content per month (submitted Kerendia CLM calls in the universe):

| Period | Coverage / access content | HF / dual-indication content |
| --- | --- | --- |
| Jun 2023 to Sep 2024 | Almost none (2 to 32 calls a month) | None |
| Oct 2024 to Jun 2025 | 370 to 1,255 calls a month | None |
| Jul 2025 | 345 | 141 (first shown 16 Jul 2025) |
| Aug 2025 to Oct 2026 | **0** | 104 to 450 a month |
| Nov to Dec 2026 (after the c28 cutoff) | Back: 226 and 124 (plus 48 calls with HF access content) | 104 and 29 |

**What this means for the flags:**

* **Coverage flag.** The coverage / access iVAs were shown from Oct 2024 to Jul 2025, then not at all for 15 months, and came back in Nov 2026. A 12-month flag at the cutoff is therefore positive mainly in cohorts c5 to c24 (534 to 3,367 doctors), with only 21 to 63 doctors in c1 to c4 and 315 in c25. It is 0 for **every** doctor in c26 to c28, because their 12-month windows (28 Jul 2025 to 28 Sep 2026) fall entirely in the gap.
  * **Training vs test:** the model sees the flag in training (c1 to c24) but almost never in testing or holdout (315 doctors in c25, then 0 in c26 to c28), so its effect cannot really be validated.
  * **Inference:** the content is back since Nov 2026, so the flag will be positive again at scoring time, with no recent data to support how the model treats it.
  * **Time proxy:** "flag = 1" mostly means "this cohort is in late 2024 to mid 2025", not "this doctor responds to coverage messages". The model could learn the period instead of the doctor.
* **HF / dual-indication flag.** HF content was not shown before 16 Jul 2025 (most likely because it was released with the HF indication), so the flag is 0 for everybody in c1 to c13 and only becomes positive from c14.
  * In early cohorts, 0 means "content not available yet", not "rep did not show it". The model cannot tell these apart.
  * The flag rises over time. If Kerendia writing also grows over time, the flag can look predictive simply because later cohorts have more writers.

**Options (not applied, for team decision):**

1. Keep both flags but check them in feature selection with a cohort-stability test (importance in training vs testing / holdout). Drop them if the effect does not hold.
2. Replace the coverage flag with a longer-lived signal, such as "ever shown coverage content" (full history), or drop it.
3. For HF, only use the flag in cohorts where the content existed (c14 onwards). Alternatively, use the share of the doctor's CLM calls with HF content, which compares doctors within the same period instead of across periods.
