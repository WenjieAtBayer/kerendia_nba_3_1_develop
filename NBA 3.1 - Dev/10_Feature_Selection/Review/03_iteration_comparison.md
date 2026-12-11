# NBA 3.1 feature selection: what the five model iterations tell us

_10 Dec 2026. Based on the five iterations in job `1021609739898059` (iteration 1: run 203549473985726; iterations 2-5: run 110877431596001). Nothing was retrained; this only compares their saved results._

## TLDR
* **LightGBM and XGBoost agree on what kind of information matters, but not on the exact features.** Their top 2,000 lists share 54% of features (not 99%). Most of the difference is that they pick different near-copies of the same information.
* **The claims-free model (iteration 4) and the "on top of claims" model (iteration 5) rank non-claims features quite differently, and that is expected.** They answer different questions. Iteration 5 shows what non-claims features add beyond claims (91 features beat the noise bar, against 259), so we base decisions on it. Adding them on top of claims finds clearly more new prescribers: among non-writers, the top 10% of doctors now contain 55% of the new prescribers instead of 53%.
* **The decision list has 73 non-claims features** (top 15 per group, noise removed). 17 of them are really claims information in another form (see "Watch-outs"); they stay in the list for now, to be discussed with the team.

## The five iterations in one line each
| # | What it is | Features | Beat the noise bar |
| --- | --- | --- | --- |
| 1 | LightGBM, all features | 11,264 | 555 |
| 2 | XGBoost, all features | 11,264 | 867 |
| 3 | Claims features only (claims, Rx market, patient events) | 9,690 | 764 |
| 4 | Non-claims features only (no claims at all) | 1,574 | 259 |
| 5 | Non-claims features on top of a claims model with the same 9,690 claims features ("what do they add beyond claims?") | 1,574 | 91 |

"Beat the noise bar" = Strong or Moderate: the feature helps the prediction more than a shuffled copy of a real feature does.

## Question 1: do LightGBM and XGBoost pick the same top 2,000?
**No, about half.** The share of features that are in both lists:

| Top of the list | In both | Share |
| --- | --- | --- |
| Top 100 | 72 | 72% |
| Top 500 | 274 | 55% |
| Top 2,000 | 1,087 | 54% |

**Should we worry? Mostly no.** Three reasons explain most of the difference:

1. **Near-copies.** We do not remove look-alike features before the model runs, so many almost identical versions sit side by side (the same count over 3 and 6 months, a count and its percentage, ...). When several features carry the same information, a tree model leans on one of them and the others get little credit. Which one "wins" is close to a coin toss, and LightGBM and XGBoost toss differently. We took 300 of the features that only LightGBM picked and checked each against XGBoost's list: **72% have a close stand-in there** (rank correlation 0.7 or more) and 33% an almost identical one (0.9 or more).
2. **Weak features at the bottom of the list.** The top 2,000 goes far below the noise bar. Of the 913 features only LightGBM has in its top 2,000, **786 do not beat the noise bar**, so their order is mostly chance.
3. **Same mix of information.** Both top 2,000 lists have almost the same number of features per category, for example Claims 1,024 vs 997, Rx market 321 vs 325, Promotional personal 42 vs 44. The two models agree on *what kind* of information matters.

**Two things to keep in mind**
* **A small part is real disagreement.** About 15% of the sampled LightGBM-only features have no look-alike in XGBoost's list, so the two models do see a few things differently.
* **The "proven" list depends on the algorithm.** XGBoost puts 867 features above the noise bar, LightGBM 555, and 352 are in both.

**What it means:** the exact names in the top 2,000 are not stable between algorithms, the type of information is. If we need a stable list, either keep the features that both models put above the noise bar (352), or remove near-copies before ranking.

## Question 2: non-claims features, without claims (iteration 4) vs on top of claims (iteration 5)

**The two runs ask different questions**
* **Iteration 4:** "Using only non-claims features, who becomes a new prescriber?" The model knows nothing about a doctor's prescribing or patients.
* **Iteration 5:** "Once we know everything claims tell us, what do non-claims features add?" It works in two steps. Step 1 is a claims model on the same 9,690 claims, Rx market and patient-event features as iteration 3. Step 2 starts every doctor from the step 1 score and only learns what is left (technically: the claims score is the starting point of every tree, and the final prediction is claims score x non-claims uplift). The importance of a feature in iteration 5 is therefore **only the part claims did not already explain**.

**Why the ranking changes so much:** only **6 of the top 15** and **45 of the top 100** are the same. Three things happen:

1. **Features drop when they were standing in for prescribing history.** In iteration 4, any feature linked to "this doctor already prescribes" looks strong, because nothing else in that model carries that information. Once claims are in, that part is already known. Examples ("keeps" = share of its iteration 4 importance left in iteration 5):
   * `KERENDIA_TRX_APPROVED_IN_LAST_3_MONTH`: number 1 of its group in iteration 4, keeps 5%.
   * `MONTHS_SINCE_FIRST_KERENDIA_RX`: number 1 of its group in iteration 4, keeps 9%.
   * Rep-contact share features such as `FLD_INT_KER_PRIMARY_3M` keep about 30%, partly because reps focus on doctors who already write.
2. **Features rise when their real effect was hidden.** In iteration 4 the strong history stand-ins take most of the credit. Once claims explain prescribing volume, the remaining differences between doctors show up in other features.
3. **Fewer features beat the noise bar.** What is left to explain after claims is small and noisy. The best shuffled copy of a feature scores about 3x higher than in iteration 4 (0.0099 vs 0.0029), so only 91 features beat the bar instead of 259.

| Feature | Rank without claims (it4) | Rank on top of claims (it5) | What it means |
| --- | --- | --- | --- |
| `FLD_DAYS_SINCE_LAST_INT` (days since last rep contact) | 2 | 1 | Top in both: strong with and without claims |
| `HCP_DEGREE_NP_PA` (nurse practitioner / PA) | 13 | 2 | Keeps all its importance: information claims do not have |
| `COLOC_PRAC_PEER_SHARE_3M` (peer writers in the practice) | 34 | 5 | Gains: information claims do not have |
| `FLD_INT_F2F_3M` (face-to-face calls, 3 months) | 133 | 7 | 4.3x more important once claims are known |
| `KERENDIA_VS_FARXIGA_ACCESS_ADVANTAGE` | 382 (noise) | 23 (Moderate) | 11x: its effect was hidden behind the history stand-ins |
| `KERENDIA_TRX_APPROVED_IN_LAST_6_MONTH` | 5 | 14 | Keeps 19%: mostly repeats prescribing history |

**Do the non-claims features actually help?** Yes, on top of claims. Test months c25-c26, from the team's iteration 5 output:

| Non-writers (532,635 doctor-months, 3,809 new prescribers) | Claims only | Claims + non-claims |
| --- | --- | --- |
| New prescribers found in the top 5% of doctors | 37.8% | 41.4% |
| New prescribers found in the top 10% | 52.6% | 55.4% |
| New prescribers found in the top 20% | 69.5% | 72.8% |

For existing writers the non-claims features change almost nothing (their prescribing history already says most).

**We base decisions on iteration 5**, as agreed: it answers "what do these features add beyond what claims already tell us", which is what matters for levers like rep visits, access and DTC.

## Question 3: top 15 per group, and the decision list (iteration 5)
For each non-claims group we took the top 15 in iteration 5 and removed anything that does not beat the noise bar.

| Group | Features in group | Beat noise (it4 / it5) | Same top 15 in it4 and it5 | In the decision list |
| --- | --- | --- | --- | --- |
| Market access - access (MMIT, copay, FTP) | 168 | 35 / 18 | 7 | 15 |
| Market access - payer split of claims | 573 | 125 / 23 | 3 | 15 |
| Promotional - personal | 142 | 23 / 15 | 10 | 15 |
| Static HCP | 79 | 36 / 22 | 11 | 15 |
| Promotional - non-personal | 523 | 33 / 8 | 6 | 8 |
| Veeva Link | 86 | 7 / 5 | 9 | 5 |
| Calendar | 3 | 0 / 0 | 3 | 0 |
| **Total** | **1,574** | **259 / 91** | | **73** |

Promotional non-personal and Veeva Link have fewer than 15 features that beat the noise bar, so their lists are shorter. Calendar has none.

### The decision list
Rank = position within the group in iteration 5. "it4" = position within the group in iteration 4.

**Market access - access (MMIT, copay, FTP)**

| # | Feature | Tier | it4 |
| --- | --- | --- | --- |
| 1 | PCT_PAT_FARXIGA_COVERED | Strong | 9 |
| 2 | GEO_KERENDIA_UNRESTRICTED_STATE | Strong | 3 |
| 3 | KERENDIA_VS_FARXIGA_ACCESS_ADVANTAGE | Moderate | 62 |
| 4 | PCT_PAT_KERENDIA_HPM_UNRESTRICTED | Moderate | 15 |
| 5 | PCT_PAT_KERENDIA_STEP_REQUIRES_SGLT2 | Moderate | 16 |
| 6 | GEO_KERENDIA_UNRESTRICTED_ZIP | Moderate | 4 |
| 7 | PCT_PAT_KERENDIA_PA_EGFR_REQ | Moderate | 34 |
| 8 | KERENDIA_VS_FARXIGA_ACCESS_DISADVANTAGE | Moderate | 10 |
| 9 | PCT_PAT_KERENDIA_PA_ARS_RESTRICTIVE | Moderate | 72 |
| 10 | PCT_PAT_FARXIGA_QL | Moderate | 64 |
| 11 | PCT_PAT_FARXIGA_COVERED_LOOKBACK | Moderate | 7 |
| 12 | KERENDIA_VS_JARDIANCE_ACCESS_DISADVANTAGE | Moderate | 5 |
| 13 | FARXIGA_NET_CHANGE_L6M | Moderate | 55 |
| 14 | PCT_PAT_KERENDIA_TIER_4_PLUS_LOOKBACK | Moderate | 20 |
| 15 | PCT_PAT_JARDIANCE_COVERED | Moderate | 73 |

**Market access - payer split of claims** (see "Watch-outs")

| # | Feature | Tier | it4 |
| --- | --- | --- | --- |
| 1 | KERENDIA_TRX_APPROVED_IN_LAST_12_MONTH | Strong | 8 |
| 2 | KERENDIA_TRX_APPROVED_IN_LAST_6_MONTH | Strong | 3 |
| 3 | RUNNING_TOTAL_REJECTED_RX_CLAIMS_SGLT2 | Strong | 90 |
| 4 | RUNNING_TOTAL_HCP_NRX_CLAIMS_PAY_TYPE_FEDERAL_PROGRAM | Moderate | 58 |
| 5 | TOTAL_REJECTED_RX_CLAIMS_SGLT2_WO_INVOKANA_300MG_IN_LAST_6_MONTH | Moderate | 53 |
| 6 | PCT_TOTAL_REJECTED_RX_CLAIMS_SGLT2_WO_INVOKANA_300MG_IN_LAST_3_MONTH | Moderate | 27 |
| 7 | TOTAL_RX_CLAIMS_FARXIGA_MEDICARE_PART_D_IN_LAST_12_MONTH | Moderate | 279 |
| 8 | KERENDIA_TRX_APPROVED_IN_LAST_3_MONTH | Moderate | 1 |
| 9 | PCT_TOTAL_REJECTED_RX_CLAIMS_OTHER_GLUCOSE_MGMT_IN_LAST_3_MONTH | Moderate | 99 |
| 10 | PCT_TOTAL_RX_CLAIMS_CALCIUM_CHANNEL_OR_BETA_BLOCKER_MEDICARE_PART_D_IN_LAST_12_MONTH | Moderate | 21 |
| 11 | PCT_TOTAL_REJECTED_RX_CLAIMS_SGLT2_WO_INVOKANA_300MG_IN_LAST_12_MONTH | Moderate | 19 |
| 12 | TOTAL_REJECTED_RX_CLAIMS_CALCIUM_CHANNEL_OR_BETA_BLOCKER_IN_LAST_3_MONTH | Moderate | 215 |
| 13 | RUNNING_TOTAL_HCP_TRX_CLAIMS_PAY_TYPE_FEDERAL_PROGRAM | Moderate | 56 |
| 14 | PCT_TOTAL_REJECTED_RX_CLAIMS_CALCIUM_CHANNEL_OR_BETA_BLOCKER_IN_LAST_6_MONTH | Moderate | 132 |
| 15 | TOTAL_RX_CLAIMS_MEDICARE_PART_D_IN_LAST_12_MONTH | Moderate | 77 |

**Promotional - personal**

| # | Feature | Tier | it4 |
| --- | --- | --- | --- |
| 1 | FLD_DAYS_SINCE_LAST_INT | Strong | 1 |
| 2 | FLD_INT_F2F_3M | Strong | 17 |
| 3 | FLD_INT_TOTAL_3M | Strong | 4 |
| 4 | FLD_INT_TOTAL_1M | Strong | 11 |
| 5 | FLD_KER_PRIMARY_SHARE_12M | Strong | 2 |
| 6 | FLD_INT_F2F_1M | Strong | 20 |
| 7 | FLD_INT_KER_PRIMARY_3M | Moderate | 3 |
| 8 | FLD_INT_MEAL_6M | Moderate | 27 |
| 9 | FLD_MAIN_REP_SHARE_12M | Moderate | 6 |
| 10 | FLD_MEDIAN_GAP_DAYS_12M | Moderate | 10 |
| 11 | FLD_INT_TOTAL_6M | Moderate | 9 |
| 12 | FLD_INT_MEAL_SHARE_6M | Moderate | 18 |
| 13 | FLD_KER_PRIMARY_SHARE_6M | Moderate | 14 |
| 14 | FLD_INT_MEAL_SHARE_12M | Moderate | 30 |
| 15 | FLD_INT_F2F_6M | Moderate | 12 |

**Static HCP**

| # | Feature | Tier | it4 |
| --- | --- | --- | --- |
| 1 | HCP_DEGREE_NP_PA | Strong | 1 |
| 2 | COLOC_PRAC_PEER_SHARE_3M | Strong | 3 |
| 3 | COLOC_PRAC_HCP_COUNT | Strong | 16 |
| 4 | COLOC_BLDG_PEER_WRITERS_3M | Strong | 4 |
| 5 | COLOC_BLDG_PEER_WRITER_FLAG | Strong | 20 |
| 6 | ACCT_MD_DO_COUNT | Strong | 15 |
| 7 | COLOC_HQ_PEER_SHARE_3M | Strong | 7 |
| 8 | AFFL_CARD_ACCT_COUNT | Strong | 2 |
| 9 | TERR_SDOH_LT_HS | Moderate | 8 |
| 10 | ACS_PCT_1UP_PERS_1ROOM_ZC | Moderate | 13 |
| 11 | PCT_OF_PATIENTS_IN_HCP_DX_PANEL_WITH_CKD_STAGE_3_IN_LAST_365_DAYS_DX | Moderate | 9 |
| 12 | COUNTY_SDOH_LT_HS | Moderate | 11 |
| 13 | PCT_OF_PATIENTS_IN_HCP_DX_PANEL_WITH_T2D_CKD_IN_LAST_365_DAYS_DX | Moderate | 14 |
| 14 | ACS_PCT_HS_GRADUATE_ZC | Moderate | 21 |
| 15 | ACS_PCT_GRADUATE_DGR_ZC | Moderate | 28 |

**Promotional - non-personal**

| # | Feature | Tier | it4 |
| --- | --- | --- | --- |
| 1 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M | Strong | 3 |
| 2 | DTC_SEARCH_CLICKS_PER_1K_ADULTS_1M | Moderate | 4 |
| 3 | MONTHS_SINCE_FIRST_KERENDIA_RX | Moderate | 1 |
| 4 | KERENDIA_WRITER_EVER_FLAG | Moderate | 2 |
| 5 | DTC_SOCIAL_IMPRESSIONS_PER_1K_ADULTS_1M | Moderate | 35 |
| 6 | DTC_SOCIAL_IMPRESSIONS_PER_1K_ADULTS_3M | Moderate | 6 |
| 7 | DTC_SEARCH_CLICKS_PER_1K_ADULTS_3M | Moderate | 16 |
| 8 | HQ_EMAIL_DAYS_SINCE_LAST_SENT | Moderate | 45 |

**Veeva Link**

| # | Feature | Tier | it4 |
| --- | --- | --- | --- |
| 1 | veeva_network_breadth | Strong | 1 |
| 2 | veeva_practice_n_peers | Strong | 2 |
| 3 | veeva_pay_log_total_3y | Moderate | 7 |
| 4 | veeva_cl_decile_htn | Moderate | 13 |
| 5 | veeva_pub_months_since_last | Moderate | 6 |

## Watch-outs before we decide
* **"Market access - payer split of claims" is claims information.** The team's new category rule moved the payer / claim-status features (names with APPROVED, REJECTED, REVERSED, PAY_TYPE, MEDICARE, MEDICAID; 573 of them are non-claims candidates here) into Market access. In iteration 5 they sit on the non-claims side, so the step 1 claims model never saw them. Part of their "incremental" importance is therefore prescribing history the claims model just did not have in that form (for example `KERENDIA_TRX_APPROVED_IN_LAST_12_MONTH` counts approved Kerendia prescriptions). They are not an access lever, and they take 15 places in the list. Suggestion: treat them as claims, and keep only the real access features (MMIT, copay, FTP) as Market access.
* **Two "High intent signals" features describe writing status:** `MONTHS_SINCE_FIRST_KERENDIA_RX` and `KERENDIA_WRITER_EVER_FLAG`. They also come from claims. **Decision for now (10 Dec): all 17 stay in the list**; to discuss with the team whether to move them to the claims side (the 4 rejection shares are the closest to an access signal). Without them, the decision list would be 56 features.
* **Ranks are association, not cause.** A feature can rank high because reps target doctors who were going to write anyway.

## Where the numbers come from
* Saved results of each iteration: `combined_2026_12_10_step2_full/feature_selection/_sample_all_hcps_24_train_months/model_based<tag>/all/shap_importance_test.parquet`.
* CSV copies of the tables in this file: `.../_sample_all_hcps_24_train_months/iteration_comparison/`.
* The near-copy check used a 2% sample of doctor-months (29,393 rows) from the training months c20-c24.
