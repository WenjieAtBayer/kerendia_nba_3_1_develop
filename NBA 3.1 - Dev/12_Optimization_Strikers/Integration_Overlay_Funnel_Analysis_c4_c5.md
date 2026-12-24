# Integration overlay funnel analysis: F2F, speaker programs and HQ email mapped to CR4/CR5 (C27, C28)

*Written:* 24 Dec 2026. Same stages and layout as `F2F_Funnel_Analysis_strikers_iter2.md`, but for the **integration overlay**: the latest core (CR1/CR2) plans of each channel, with every recommendation mapped from its core CR1/CR2 territory to the Strikers CR4/CR5 overlay territory by step 03 of the integration output job. This is **not** a Strikers optimizer plan; the Strikers optimizer results are in `f2f_optimization_results_strikers_iter2.md`, `Speaker_Programs/..._strikers_iter2_budget.md` and `HQ_Email/..._strikers_iter2_budget.md`. One funnel per channel, writer group and cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs). These CR4/CR5 counts are the ones the Strikers iteration 2 budgets were set from (15,000 / 5,000 F2F calls, 11,000 / 12,000 speaker invitations, 19,000 / 5,000 HQ emails for existing / new writers).

## Source and run

| Item | Value |
|---|---|
| Integration job | Kerendia NBA 3.1 - Integration output (F2F, speaker, HQ email) + F2F insights (job 661351070256502). F2F: runs 1031737784770103 (C27) / 321563293062536 (C28), overlay files written 23 Dec 2026 09:06 UTC. Speaker and HQ email: runs 780720658897999 (C27) / 770930796714960 (C28), overlay files written 23 Dec 2026 14:15-14:19 UTC |
| Core plans mapped | F2F: existing writers `best_v1_iter10`, new writers `best_v1_iter10nw`. Speaker programs and HQ email: existing writers `best_v1_iter2`, new writers `best_v1`. Roster rows only (rows with TERR_ID NOT_IN_ROSTER are dropped in step 01) |
| Overlay files | `.../combined_2026_12_11_new38_prod/integration_output/<f2f_integration, speaker_programs_integration, hq_email_integration>/iteration_5_2238/lgb_tweedie_round_B_<best_v1_iter10, best_v1_iter2>/<c27, c28>/` (`overlay_territory_integration_results.csv`, `speaker_programs_overlay_territory_integration_results.csv`, `HQ_Email_overlay_territory_integration_results.csv`); rows with `WRITER_GROUP` EXISTING_WRITER / NEW_WRITER (the F2F file also holds HCPs that were not optimized, which are dropped) |
| Universe and NBRx | `counterfactuals_w_hcp_value` of the core run (`WRITER_GROUP`, `ACTUAL_NBRX`, `PRED_VALUE`): `f2f_optimization/.../lgb_tweedie_round_B_best_v1_iter10/`, `<speaker_programs, hq_email>_optimization/.../lgb_tweedie_round_B_best_v1_iter2/` |
| Actual activity in C2x | `ACTUAL_CALL_FLAG` of the core backtest per-HCP tables (`call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`), joined by BH_ID: F2F call by any Kerendia rep, speaker program attended, HQ email sent |
| Grain | PROVIDER_ID. Each mapped HCP has one overlay CR (0 HCPs in both CR4 and CR5); recommendation = max `TOTAL_F2F` over its overlay rows |

## Stage definitions

| Stage | Definition |
|---|---|
| 1. Universe | All PROVIDER_IDs of the writer group in `counterfactuals_w_hcp_value` |
| 1a / 1b (new writers only) | Non-writers with predicted NBRx > 0.01 in at least one scenario (only these can enter the core new-writer plan) / the rest. 1a + 1b = 1 |
| 2. Mapped to CR4/CR5 | Has a row in the integration overlay file: its core CR1 territory maps to a CR4 overlay territory or its core CR2 territory to a CR5 overlay territory. 2-CR4 + 2-CR5 = 2 |
| 3. Not mapped | No overlay row. 3a = on the core plan roster (core territory has no overlay territory, or is not CR1/CR2); 3b = not on the core plan roster (no territory, or not on the core roster). 3a + 3b = 3 |
| 5. Group 1 | Mapped HCPs with 0 recommended actions (F2F calls / speaker invitations / HQ emails) in the core plan |
| 6. Group 2 | Mapped HCPs with 1 or more recommended actions (F2F 1-2 calls, speaker 1 invitation, HQ 1/3/6 emails) |
| 5a / 6a, 5b / 6b | Actually active in the prediction month (CALLED / ATTENDED / EMAILED) or not, from `ACTUAL_CALL_FLAG`. Every mapped HCP has a flag |
| Checks | Existing writers: 2 + 3 = 1. New writers: 2 + 3 = 1a. Both: 5 + 6 = 2, 5a + 5b = 5, 6a + 6b = 6 (exact for HCPs, NBRx and writers; all pass) |

Percent columns are shares of the universe (stage 1).

## 1. F2F calls: existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,162** | **100.0%** | **5,031** | **17.07%** |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 20,637 | 70.0% | 5,822 | 71.3% | 3,621 | 17.55% |
| 2-CR4 | Mapped to CR4 (home CR1) | 13,088 | 44.4% | 2,361 | 28.9% | 1,666 | 12.73% |
| 2-CR5 | Mapped to CR5 (home CR2) | 7,549 | 25.6% | 3,461 | 42.4% | 1,955 | 25.90% |
| 3 | Not mapped to CR4/CR5 | 8,834 | 30.0% | 2,340 | 28.7% | 1,410 | 15.96% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 6,316 | 21.4% | 1,749 | 21.4% | 1,029 | 16.29% |
| 3b | Not mapped: not on the core plan roster | 2,518 | 8.5% | 591 | 7.2% | 381 | 15.13% |
| 5 | Group 1: mapped, 0 recommended F2F calls | 8,069 | 27.4% | 284 | 3.5% | 259 | 3.21% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 1,090 | 3.7% | 67 | 0.8% | 60 | 5.50% |
| 5b | Group 1: NOT CALLED | 6,979 | 23.7% | 217 | 2.7% | 199 | 2.85% |
| **6** | **Group 2: mapped, 1+ recommended F2F calls** | **12,568** | **42.6%** | **5,538** | **67.9%** | **3,362** | **26.75%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 5,504 | 18.7% | 3,370 | 41.3% | 1,861 | 33.81% |
| 6b | Group 2: NOT CALLED | 7,064 | 24.0% | 2,168 | 26.6% | 1,501 | 21.25% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 21,199 | 69.8% | 6,522 | 71.9% | 3,929 | 18.53% |
| 2-CR4 | Mapped to CR4 (home CR1) | 13,391 | 44.1% | 2,680 | 29.6% | 1,811 | 13.52% |
| 2-CR5 | Mapped to CR5 (home CR2) | 7,808 | 25.7% | 3,842 | 42.4% | 2,118 | 27.13% |
| 3 | Not mapped to CR4/CR5 | 9,155 | 30.2% | 2,547 | 28.1% | 1,534 | 16.76% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 6,496 | 21.4% | 1,898 | 20.9% | 1,131 | 17.41% |
| 3b | Not mapped: not on the core plan roster | 2,659 | 8.8% | 649 | 7.2% | 403 | 15.16% |
| 5 | Group 1: mapped, 0 recommended F2F calls | 8,624 | 28.4% | 387 | 4.3% | 338 | 3.92% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 1,298 | 4.3% | 109 | 1.2% | 91 | 7.01% |
| 5b | Group 1: NOT CALLED | 7,326 | 24.1% | 278 | 3.1% | 247 | 3.37% |
| **6** | **Group 2: mapped, 1+ recommended F2F calls** | **12,575** | **41.4%** | **6,135** | **67.6%** | **3,591** | **28.56%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 5,722 | 18.9% | 3,744 | 41.3% | 1,999 | 34.94% |
| 6b | Group 2: NOT CALLED | 6,853 | 22.6% | 2,391 | 26.4% | 1,592 | 23.23% |

**By overlay CR**

| Cohort | Overlay CR | Mapped HCPs | Group 1 HCPs | Group 2 HCPs | Recommended calls | Group 1 NBRx / conv. | Group 2 NBRx / conv. |
|---|---|---|---|---|---|---|---|
| C27 | CR4 | 13,088 | 6,193 | 6,895 | 7,882 | 182 / 2.71% | 2,179 / 21.73% |
| C27 | CR5 | 7,549 | 1,876 | 5,673 | 6,013 | 102 / 4.85% | 3,359 / 32.86% |
| C28 | CR4 | 13,391 | 6,576 | 6,815 | 7,804 | 239 / 3.24% | 2,441 / 23.45% |
| C28 | CR5 | 7,808 | 2,048 | 5,760 | 6,130 | 148 / 6.10% | 3,694 / 34.60% |

**Group 2 by recommended calls**

| Cohort | Calls | Status | HCPs | HCPs with NBRx > 0 | Actual NBRx | NBRx per HCP | Conversion rate |
|---|---|---|---|---|---|---|---|
| C27 | 1 | CALLED | 5,049 | 1,780 | 3,262 | 0.646 | 35.25% |
| C27 | 1 | NOT CALLED | 6,192 | 1,399 | 2,053 | 0.332 | 22.59% |
| C27 | 1 | Total | 11,241 | 3,179 | 5,315 | 0.473 | 28.28% |
| C27 | 2 | CALLED | 455 | 81 | 108 | 0.237 | 17.80% |
| C27 | 2 | NOT CALLED | 872 | 102 | 115 | 0.132 | 11.70% |
| C27 | 2 | Total | 1,327 | 183 | 223 | 0.168 | 13.79% |
| C28 | 1 | CALLED | 5,212 | 1,903 | 3,626 | 0.696 | 36.51% |
| C28 | 1 | NOT CALLED | 6,004 | 1,457 | 2,228 | 0.371 | 24.27% |
| C28 | 1 | Total | 11,216 | 3,360 | 5,854 | 0.522 | 29.96% |
| C28 | 2 | CALLED | 510 | 96 | 118 | 0.231 | 18.82% |
| C28 | 2 | NOT CALLED | 849 | 135 | 163 | 0.192 | 15.90% |
| C28 | 2 | Total | 1,359 | 231 | 281 | 0.207 | 17.00% |

* 70.0% / 69.8% of the existing writers are mapped to CR4/CR5 (C27 / C28), holding 71.3% / 71.9% of their NBRx. CR4 has 13,088 / 13,391 and CR5 7,549 / 7,808.
* Group 2 converts at 26.75% / 28.56% vs 3.21% / 3.92% for Group 1, and holds 67.9% / 67.6% of the universe NBRx.
* Within Group 2, called HCPs convert at 33.81% / 34.94% vs 21.25% / 23.23% not called (5,504 / 5,722 called). Group 1 has 1,090 / 1,298 called HCPs without a recommendation.
* Not mapped: 6,316 / 6,496 are on the core plan roster but their core territory has no CR4/CR5 overlay territory; 2,518 / 2,659 are not on the core plan roster at all.

## 2. F2F calls: new writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (new-writer threshold; can enter the core plan) | 41,509 | 15.6% | 1,595 | 68.4% | 1,358 | 3.27% |
| 1b | Predicted NBRx <= 0.01 | 223,746 | 84.4% | 738 | 31.6% | 700 | 0.31% |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 28,843 | 10.9% | 1,144 | 49.0% | 963 | 3.34% |
| 2-CR4 | Mapped to CR4 (home CR1) | 19,517 | 7.4% | 640 | 27.4% | 549 | 2.81% |
| 2-CR5 | Mapped to CR5 (home CR2) | 9,326 | 3.5% | 504 | 21.6% | 414 | 4.44% |
| 3 | Not mapped to CR4/CR5 | 12,666 | 4.8% | 451 | 19.3% | 395 | 3.12% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 8,284 | 3.1% | 295 | 12.6% | 261 | 3.15% |
| 3b | Not mapped: not on the core plan roster | 4,382 | 1.7% | 156 | 6.7% | 134 | 3.06% |
| 5 | Group 1: mapped, 0 recommended F2F calls | 25,275 | 9.5% | 713 | 30.6% | 619 | 2.45% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 5,100 | 1.9% | 231 | 9.9% | 196 | 3.84% |
| 5b | Group 1: NOT CALLED | 20,175 | 7.6% | 482 | 20.7% | 423 | 2.10% |
| **6** | **Group 2: mapped, 1+ recommended F2F calls** | **3,568** | **1.3%** | **431** | **18.5%** | **344** | **9.64%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 1,329 | 0.5% | 194 | 8.3% | 151 | 11.36% |
| 6b | Group 2: NOT CALLED | 2,239 | 0.8% | 237 | 10.2% | 193 | 8.62% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (new-writer threshold; can enter the core plan) | 42,411 | 16.0% | 1,586 | 72.5% | 1,327 | 3.13% |
| 1b | Predicted NBRx <= 0.01 | 221,961 | 84.0% | 603 | 27.5% | 565 | 0.25% |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 29,453 | 11.1% | 1,124 | 51.3% | 922 | 3.13% |
| 2-CR4 | Mapped to CR4 (home CR1) | 19,799 | 7.5% | 613 | 28.0% | 531 | 2.68% |
| 2-CR5 | Mapped to CR5 (home CR2) | 9,654 | 3.7% | 511 | 23.3% | 391 | 4.05% |
| 3 | Not mapped to CR4/CR5 | 12,958 | 4.9% | 462 | 21.1% | 405 | 3.13% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 8,539 | 3.2% | 309 | 14.1% | 270 | 3.16% |
| 3b | Not mapped: not on the core plan roster | 4,419 | 1.7% | 153 | 7.0% | 135 | 3.05% |
| 5 | Group 1: mapped, 0 recommended F2F calls | 25,882 | 9.8% | 726 | 33.2% | 610 | 2.36% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 5,403 | 2.0% | 266 | 12.2% | 207 | 3.83% |
| 5b | Group 1: NOT CALLED | 20,479 | 7.7% | 460 | 21.0% | 403 | 1.97% |
| **6** | **Group 2: mapped, 1+ recommended F2F calls** | **3,571** | **1.4%** | **398** | **18.2%** | **312** | **8.74%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 1,332 | 0.5% | 189 | 8.6% | 133 | 9.98% |
| 6b | Group 2: NOT CALLED | 2,239 | 0.8% | 209 | 9.5% | 179 | 7.99% |

**By overlay CR**

| Cohort | Overlay CR | Mapped HCPs | Group 1 HCPs | Group 2 HCPs | Recommended calls | Group 1 NBRx / conv. | Group 2 NBRx / conv. |
|---|---|---|---|---|---|---|---|
| C27 | CR4 | 19,517 | 17,209 | 2,308 | 2,308 | 402 / 2.06% | 238 / 8.41% |
| C27 | CR5 | 9,326 | 8,066 | 1,260 | 1,260 | 311 / 3.27% | 193 / 11.90% |
| C28 | CR4 | 19,799 | 17,482 | 2,317 | 2,317 | 408 / 2.04% | 205 / 7.51% |
| C28 | CR5 | 9,654 | 8,400 | 1,254 | 1,254 | 318 / 3.01% | 193 / 11.00% |

**Group 2 by recommended calls**

| Cohort | Calls | Status | HCPs | HCPs with NBRx > 0 | Actual NBRx | NBRx per HCP | Conversion rate |
|---|---|---|---|---|---|---|---|
| C27 | 1 | CALLED | 1,329 | 151 | 194 | 0.146 | 11.36% |
| C27 | 1 | NOT CALLED | 2,239 | 193 | 237 | 0.106 | 8.62% |
| C27 | 1 | Total | 3,568 | 344 | 431 | 0.121 | 9.64% |
| C28 | 1 | CALLED | 1,332 | 133 | 189 | 0.142 | 9.98% |
| C28 | 1 | NOT CALLED | 2,239 | 179 | 209 | 0.093 | 7.99% |
| C28 | 1 | Total | 3,571 | 312 | 398 | 0.111 | 8.74% |

* 69.5% / 69.4% of the above-threshold non-writers (stage 1a) are mapped to CR4/CR5 (C27 / C28), holding 71.7% / 70.9% of their NBRx. CR4 has 19,517 / 19,799 and CR5 9,326 / 9,654.
* Group 2 converts at 9.64% / 8.74% vs 2.45% / 2.36% for Group 1, and holds 18.5% / 18.2% of the universe NBRx.
* Within Group 2, called HCPs convert at 11.36% / 9.98% vs 8.62% / 7.99% not called (1,329 / 1,332 called). Group 1 has 5,100 / 5,403 called HCPs without a recommendation.
* Not mapped: 8,284 / 8,539 are on the core plan roster but their core territory has no CR4/CR5 overlay territory; 4,382 / 4,419 are not on the core plan roster at all.

## 3. Speaker programs: existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,162** | **100.0%** | **5,031** | **17.07%** |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 20,729 | 70.3% | 5,825 | 71.4% | 3,623 | 17.48% |
| 2-CR4 | Mapped to CR4 (home CR1) | 13,155 | 44.6% | 2,363 | 29.0% | 1,667 | 12.67% |
| 2-CR5 | Mapped to CR5 (home CR2) | 7,574 | 25.7% | 3,462 | 42.4% | 1,956 | 25.83% |
| 3 | Not mapped to CR4/CR5 | 8,742 | 29.7% | 2,337 | 28.6% | 1,408 | 16.11% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 6,224 | 21.1% | 1,746 | 21.4% | 1,027 | 16.50% |
| 3b | Not mapped: not on the core plan roster | 2,518 | 8.5% | 591 | 7.2% | 381 | 15.13% |
| 5 | Group 1: mapped, 0 recommended speaker program invitations | 10,903 | 37.0% | 604 | 7.4% | 534 | 4.90% |
| 5a | Group 1: ATTENDED (actually attended a speaker program in C2x) | 6 | 0.0% | 2 | 0.0% | 2 | 33.33% |
| 5b | Group 1: NOT ATTENDED | 10,897 | 37.0% | 602 | 7.4% | 532 | 4.88% |
| **6** | **Group 2: mapped, 1+ recommended speaker program invitations** | **9,826** | **33.3%** | **5,221** | **64.0%** | **3,089** | **31.44%** |
| 6a | Group 2: ATTENDED (actually attended a speaker program in C2x) | 20 | 0.1% | 48 | 0.6% | 13 | 65.00% |
| 6b | Group 2: NOT ATTENDED | 9,806 | 33.3% | 5,173 | 63.4% | 3,076 | 31.37% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 21,305 | 70.2% | 6,529 | 72.0% | 3,934 | 18.47% |
| 2-CR4 | Mapped to CR4 (home CR1) | 13,465 | 44.4% | 2,685 | 29.6% | 1,814 | 13.47% |
| 2-CR5 | Mapped to CR5 (home CR2) | 7,840 | 25.8% | 3,844 | 42.4% | 2,120 | 27.04% |
| 3 | Not mapped to CR4/CR5 | 9,049 | 29.8% | 2,540 | 28.0% | 1,529 | 16.90% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 6,390 | 21.1% | 1,891 | 20.9% | 1,126 | 17.62% |
| 3b | Not mapped: not on the core plan roster | 2,659 | 8.8% | 649 | 7.2% | 403 | 15.16% |
| 5 | Group 1: mapped, 0 recommended speaker program invitations | 11,474 | 37.8% | 727 | 8.0% | 637 | 5.55% |
| 5a | Group 1: ATTENDED (actually attended a speaker program in C2x) | 27 | 0.1% | 1 | 0.0% | 1 | 3.70% |
| 5b | Group 1: NOT ATTENDED | 11,447 | 37.7% | 726 | 8.0% | 636 | 5.56% |
| **6** | **Group 2: mapped, 1+ recommended speaker program invitations** | **9,831** | **32.4%** | **5,802** | **64.0%** | **3,297** | **33.54%** |
| 6a | Group 2: ATTENDED (actually attended a speaker program in C2x) | 55 | 0.2% | 41 | 0.5% | 24 | 43.64% |
| 6b | Group 2: NOT ATTENDED | 9,776 | 32.2% | 5,761 | 63.5% | 3,273 | 33.48% |

**By overlay CR**

| Cohort | Overlay CR | Mapped HCPs | Group 1 HCPs | Group 2 HCPs | Recommended invitations | Group 1 NBRx / conv. | Group 2 NBRx / conv. |
|---|---|---|---|---|---|---|---|
| C27 | CR4 | 13,155 | 8,084 | 5,071 | 5,071 | 373 / 4.17% | 1,990 / 26.23% |
| C27 | CR5 | 7,574 | 2,819 | 4,755 | 4,755 | 231 / 6.99% | 3,231 / 36.99% |
| C28 | CR4 | 13,465 | 8,476 | 4,989 | 4,989 | 452 / 4.74% | 2,233 / 28.30% |
| C28 | CR5 | 7,840 | 2,998 | 4,842 | 4,842 | 275 / 7.84% | 3,569 / 38.93% |

* 70.3% / 70.2% of the existing writers are mapped to CR4/CR5 (C27 / C28), holding 71.4% / 72.0% of their NBRx. CR4 has 13,155 / 13,465 and CR5 7,574 / 7,840.
* Group 2 converts at 31.44% / 33.54% vs 4.90% / 5.55% for Group 1, and holds 64.0% / 64.0% of the universe NBRx.
* Within Group 2, attended HCPs convert at 65.00% / 43.64% vs 31.37% / 33.48% not attended (20 / 55 attended). Group 1 has 6 / 27 attended HCPs without a recommendation.
* Not mapped: 6,224 / 6,390 are on the core plan roster but their core territory has no CR4/CR5 overlay territory; 2,518 / 2,659 are not on the core plan roster at all.

## 4. Speaker programs: new writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (new-writer threshold; can enter the core plan) | 74,309 | 28.0% | 1,911 | 81.9% | 1,654 | 2.23% |
| 1b | Predicted NBRx <= 0.01 | 190,946 | 72.0% | 422 | 18.1% | 404 | 0.21% |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 50,899 | 19.2% | 1,338 | 57.4% | 1,145 | 2.25% |
| 2-CR4 | Mapped to CR4 (home CR1) | 37,467 | 14.1% | 778 | 33.3% | 681 | 1.82% |
| 2-CR5 | Mapped to CR5 (home CR2) | 13,432 | 5.1% | 560 | 24.0% | 464 | 3.45% |
| 3 | Not mapped to CR4/CR5 | 23,410 | 8.8% | 573 | 24.6% | 509 | 2.17% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 15,365 | 5.8% | 362 | 15.5% | 325 | 2.12% |
| 3b | Not mapped: not on the core plan roster | 8,045 | 3.0% | 211 | 9.0% | 184 | 2.29% |
| 5 | Group 1: mapped, 0 recommended speaker program invitations | 40,338 | 15.2% | 591 | 25.3% | 535 | 1.33% |
| 5a | Group 1: ATTENDED (actually attended a speaker program in C2x) | 33 | 0.0% | 0 | 0.0% | 0 | 0.00% |
| 5b | Group 1: NOT ATTENDED | 40,305 | 15.2% | 591 | 25.3% | 535 | 1.33% |
| **6** | **Group 2: mapped, 1+ recommended speaker program invitations** | **10,561** | **4.0%** | **747** | **32.0%** | **610** | **5.78%** |
| 6a | Group 2: ATTENDED (actually attended a speaker program in C2x) | 17 | 0.0% | 11 | 0.5% | 6 | 35.29% |
| 6b | Group 2: NOT ATTENDED | 10,544 | 4.0% | 736 | 31.5% | 604 | 5.73% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (new-writer threshold; can enter the core plan) | 77,332 | 29.3% | 1,833 | 83.7% | 1,561 | 2.02% |
| 1b | Predicted NBRx <= 0.01 | 187,040 | 70.7% | 356 | 16.3% | 331 | 0.18% |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 52,962 | 20.0% | 1,278 | 58.4% | 1,069 | 2.02% |
| 2-CR4 | Mapped to CR4 (home CR1) | 39,097 | 14.8% | 732 | 33.4% | 646 | 1.65% |
| 2-CR5 | Mapped to CR5 (home CR2) | 13,865 | 5.2% | 546 | 24.9% | 423 | 3.05% |
| 3 | Not mapped to CR4/CR5 | 24,370 | 9.2% | 555 | 25.4% | 492 | 2.02% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 16,122 | 6.1% | 368 | 16.8% | 327 | 2.03% |
| 3b | Not mapped: not on the core plan roster | 8,248 | 3.1% | 187 | 8.5% | 165 | 2.00% |
| 5 | Group 1: mapped, 0 recommended speaker program invitations | 41,999 | 15.9% | 561 | 25.6% | 497 | 1.18% |
| 5a | Group 1: ATTENDED (actually attended a speaker program in C2x) | 62 | 0.0% | 1 | 0.0% | 1 | 1.61% |
| 5b | Group 1: NOT ATTENDED | 41,937 | 15.9% | 560 | 25.6% | 496 | 1.18% |
| **6** | **Group 2: mapped, 1+ recommended speaker program invitations** | **10,963** | **4.1%** | **717** | **32.8%** | **572** | **5.22%** |
| 6a | Group 2: ATTENDED (actually attended a speaker program in C2x) | 44 | 0.0% | 4 | 0.2% | 3 | 6.82% |
| 6b | Group 2: NOT ATTENDED | 10,919 | 4.1% | 713 | 32.6% | 569 | 5.21% |

**By overlay CR**

| Cohort | Overlay CR | Mapped HCPs | Group 1 HCPs | Group 2 HCPs | Recommended invitations | Group 1 NBRx / conv. | Group 2 NBRx / conv. |
|---|---|---|---|---|---|---|---|
| C27 | CR4 | 37,467 | 30,786 | 6,681 | 6,681 | 399 / 1.19% | 379 / 4.71% |
| C27 | CR5 | 13,432 | 9,552 | 3,880 | 3,880 | 192 / 1.77% | 368 / 7.60% |
| C28 | CR4 | 39,097 | 32,213 | 6,884 | 6,884 | 358 / 1.03% | 374 / 4.58% |
| C28 | CR5 | 13,865 | 9,786 | 4,079 | 4,079 | 203 / 1.70% | 343 / 6.30% |

* 68.5% / 68.5% of the above-threshold non-writers (stage 1a) are mapped to CR4/CR5 (C27 / C28), holding 70.0% / 69.7% of their NBRx. CR4 has 37,467 / 39,097 and CR5 13,432 / 13,865.
* Group 2 converts at 5.78% / 5.22% vs 1.33% / 1.18% for Group 1, and holds 32.0% / 32.8% of the universe NBRx.
* Within Group 2, attended HCPs convert at 35.29% / 6.82% vs 5.73% / 5.21% not attended (17 / 44 attended). Group 1 has 33 / 62 attended HCPs without a recommendation.
* Not mapped: 15,365 / 16,122 are on the core plan roster but their core territory has no CR4/CR5 overlay territory; 8,045 / 8,248 are not on the core plan roster at all.

## 5. HQ email: existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,162** | **100.0%** | **5,031** | **17.07%** |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 20,715 | 70.3% | 5,824 | 71.4% | 3,622 | 17.48% |
| 2-CR4 | Mapped to CR4 (home CR1) | 13,142 | 44.6% | 2,362 | 28.9% | 1,666 | 12.68% |
| 2-CR5 | Mapped to CR5 (home CR2) | 7,573 | 25.7% | 3,462 | 42.4% | 1,956 | 25.83% |
| 3 | Not mapped to CR4/CR5 | 8,756 | 29.7% | 2,338 | 28.6% | 1,409 | 16.09% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 6,238 | 21.2% | 1,747 | 21.4% | 1,028 | 16.48% |
| 3b | Not mapped: not on the core plan roster | 2,518 | 8.5% | 591 | 7.2% | 381 | 15.13% |
| 5 | Group 1: mapped, 0 recommended HQ emails | 4,219 | 14.3% | 83 | 1.0% | 79 | 1.87% |
| 5a | Group 1: EMAILED (actually sent an HQ email in C2x) | 1,576 | 5.3% | 32 | 0.4% | 30 | 1.90% |
| 5b | Group 1: NOT EMAILED | 2,643 | 9.0% | 51 | 0.6% | 49 | 1.85% |
| **6** | **Group 2: mapped, 1+ recommended HQ emails** | **16,496** | **56.0%** | **5,741** | **70.3%** | **3,543** | **21.48%** |
| 6a | Group 2: EMAILED (actually sent an HQ email in C2x) | 8,208 | 27.9% | 2,904 | 35.6% | 1,797 | 21.89% |
| 6b | Group 2: NOT EMAILED | 8,288 | 28.1% | 2,837 | 34.8% | 1,746 | 21.07% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 21,253 | 70.0% | 6,524 | 71.9% | 3,931 | 18.50% |
| 2-CR4 | Mapped to CR4 (home CR1) | 13,433 | 44.3% | 2,683 | 29.6% | 1,813 | 13.50% |
| 2-CR5 | Mapped to CR5 (home CR2) | 7,820 | 25.8% | 3,841 | 42.4% | 2,118 | 27.08% |
| 3 | Not mapped to CR4/CR5 | 9,101 | 30.0% | 2,545 | 28.1% | 1,532 | 16.83% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 6,442 | 21.2% | 1,896 | 20.9% | 1,129 | 17.53% |
| 3b | Not mapped: not on the core plan roster | 2,659 | 8.8% | 649 | 7.2% | 403 | 15.16% |
| 5 | Group 1: mapped, 0 recommended HQ emails | 4,804 | 15.8% | 110 | 1.2% | 97 | 2.02% |
| 5a | Group 1: EMAILED (actually sent an HQ email in C2x) | 2,685 | 8.8% | 65 | 0.7% | 58 | 2.16% |
| 5b | Group 1: NOT EMAILED | 2,119 | 7.0% | 45 | 0.5% | 39 | 1.84% |
| **6** | **Group 2: mapped, 1+ recommended HQ emails** | **16,449** | **54.2%** | **6,414** | **70.7%** | **3,834** | **23.31%** |
| 6a | Group 2: EMAILED (actually sent an HQ email in C2x) | 9,781 | 32.2% | 3,967 | 43.7% | 2,324 | 23.76% |
| 6b | Group 2: NOT EMAILED | 6,668 | 22.0% | 2,447 | 27.0% | 1,510 | 22.65% |

**By overlay CR**

| Cohort | Overlay CR | Mapped HCPs | Group 1 HCPs | Group 2 HCPs | Recommended emails | Group 1 NBRx / conv. | Group 2 NBRx / conv. |
|---|---|---|---|---|---|---|---|
| C27 | CR4 | 13,142 | 3,293 | 9,849 | 10,214 | 49 / 1.46% | 2,313 / 16.43% |
| C27 | CR5 | 7,573 | 926 | 6,647 | 7,015 | 34 / 3.35% | 3,428 / 28.96% |
| C28 | CR4 | 13,433 | 3,783 | 9,650 | 10,012 | 63 / 1.56% | 2,620 / 18.18% |
| C28 | CR5 | 7,820 | 1,021 | 6,799 | 7,149 | 47 / 3.72% | 3,794 / 30.59% |

**Group 2 by recommended emails**

| Cohort | Emails | Status | HCPs | HCPs with NBRx > 0 | Actual NBRx | NBRx per HCP | Conversion rate |
|---|---|---|---|---|---|---|---|
| C27 | 1 | EMAILED | 8,037 | 1,752 | 2,843 | 0.354 | 21.80% |
| C27 | 1 | NOT EMAILED | 8,130 | 1,696 | 2,772 | 0.341 | 20.86% |
| C27 | 1 | Total | 16,167 | 3,448 | 5,615 | 0.347 | 21.33% |
| C27 | 3 | EMAILED | 152 | 40 | 56 | 0.368 | 26.32% |
| C27 | 3 | NOT EMAILED | 152 | 49 | 64 | 0.421 | 32.24% |
| C27 | 3 | Total | 304 | 89 | 120 | 0.395 | 29.28% |
| C27 | 6 | EMAILED | 19 | 5 | 5 | 0.263 | 26.32% |
| C27 | 6 | NOT EMAILED | 6 | 1 | 1 | 0.167 | 16.67% |
| C27 | 6 | Total | 25 | 6 | 6 | 0.240 | 24.00% |
| C28 | 1 | EMAILED | 9,583 | 2,271 | 3,900 | 0.407 | 23.70% |
| C28 | 1 | NOT EMAILED | 6,546 | 1,481 | 2,407 | 0.368 | 22.62% |
| C28 | 1 | Total | 16,129 | 3,752 | 6,307 | 0.391 | 23.26% |
| C28 | 3 | EMAILED | 180 | 50 | 64 | 0.356 | 27.78% |
| C28 | 3 | NOT EMAILED | 116 | 29 | 40 | 0.345 | 25.00% |
| C28 | 3 | Total | 296 | 79 | 104 | 0.351 | 26.69% |
| C28 | 6 | EMAILED | 18 | 3 | 3 | 0.167 | 16.67% |
| C28 | 6 | NOT EMAILED | 6 | 0 | 0 | 0.000 | 0.00% |
| C28 | 6 | Total | 24 | 3 | 3 | 0.125 | 12.50% |

* 70.3% / 70.0% of the existing writers are mapped to CR4/CR5 (C27 / C28), holding 71.4% / 71.9% of their NBRx. CR4 has 13,142 / 13,433 and CR5 7,573 / 7,820.
* Group 2 converts at 21.48% / 23.31% vs 1.87% / 2.02% for Group 1, and holds 70.3% / 70.7% of the universe NBRx.
* Within Group 2, emailed HCPs convert at 21.89% / 23.76% vs 21.07% / 22.65% not emailed (8,208 / 9,781 emailed). Group 1 has 1,576 / 2,685 emailed HCPs without a recommendation.
* Not mapped: 6,238 / 6,442 are on the core plan roster but their core territory has no CR4/CR5 overlay territory; 2,518 / 2,659 are not on the core plan roster at all.

## 6. HQ email: new writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (new-writer threshold; can enter the core plan) | 40,999 | 15.5% | 1,591 | 68.2% | 1,352 | 3.30% |
| 1b | Predicted NBRx <= 0.01 | 224,256 | 84.5% | 742 | 31.8% | 706 | 0.31% |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 28,466 | 10.7% | 1,138 | 48.8% | 958 | 3.37% |
| 2-CR4 | Mapped to CR4 (home CR1) | 19,210 | 7.2% | 637 | 27.3% | 546 | 2.84% |
| 2-CR5 | Mapped to CR5 (home CR2) | 9,256 | 3.5% | 501 | 21.5% | 412 | 4.45% |
| 3 | Not mapped to CR4/CR5 | 12,533 | 4.7% | 453 | 19.4% | 394 | 3.14% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 8,198 | 3.1% | 293 | 12.6% | 259 | 3.16% |
| 3b | Not mapped: not on the core plan roster | 4,335 | 1.6% | 160 | 6.9% | 135 | 3.11% |
| 5 | Group 1: mapped, 0 recommended HQ emails | 24,908 | 9.4% | 707 | 30.3% | 614 | 2.47% |
| 5a | Group 1: EMAILED (actually sent an HQ email in C2x) | 10,017 | 3.8% | 285 | 12.2% | 247 | 2.47% |
| 5b | Group 1: NOT EMAILED | 14,891 | 5.6% | 422 | 18.1% | 367 | 2.46% |
| **6** | **Group 2: mapped, 1+ recommended HQ emails** | **3,558** | **1.3%** | **431** | **18.5%** | **344** | **9.67%** |
| 6a | Group 2: EMAILED (actually sent an HQ email in C2x) | 1,489 | 0.6% | 178 | 7.6% | 142 | 9.54% |
| 6b | Group 2: NOT EMAILED | 2,069 | 0.8% | 253 | 10.8% | 202 | 9.76% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (new-writer threshold; can enter the core plan) | 41,876 | 15.8% | 1,574 | 71.9% | 1,316 | 3.14% |
| 1b | Predicted NBRx <= 0.01 | 222,496 | 84.2% | 615 | 28.1% | 576 | 0.26% |
| 2 | Mapped to a Strikers territory (CR4 or CR5) by the integration overlay | 29,076 | 11.0% | 1,119 | 51.1% | 917 | 3.15% |
| 2-CR4 | Mapped to CR4 (home CR1) | 19,479 | 7.4% | 609 | 27.8% | 527 | 2.71% |
| 2-CR5 | Mapped to CR5 (home CR2) | 9,597 | 3.6% | 510 | 23.3% | 390 | 4.06% |
| 3 | Not mapped to CR4/CR5 | 12,800 | 4.8% | 455 | 20.8% | 399 | 3.12% |
| 3a | Not mapped: on the core plan roster (core territory has no overlay territory, or not CR1/CR2) | 8,443 | 3.2% | 303 | 13.8% | 265 | 3.14% |
| 3b | Not mapped: not on the core plan roster | 4,357 | 1.6% | 152 | 6.9% | 134 | 3.08% |
| 5 | Group 1: mapped, 0 recommended HQ emails | 25,517 | 9.7% | 722 | 33.0% | 606 | 2.37% |
| 5a | Group 1: EMAILED (actually sent an HQ email in C2x) | 12,138 | 4.6% | 346 | 15.8% | 295 | 2.43% |
| 5b | Group 1: NOT EMAILED | 13,379 | 5.1% | 376 | 17.2% | 311 | 2.32% |
| **6** | **Group 2: mapped, 1+ recommended HQ emails** | **3,559** | **1.3%** | **397** | **18.1%** | **311** | **8.74%** |
| 6a | Group 2: EMAILED (actually sent an HQ email in C2x) | 1,844 | 0.7% | 212 | 9.7% | 160 | 8.68% |
| 6b | Group 2: NOT EMAILED | 1,715 | 0.6% | 185 | 8.5% | 151 | 8.80% |

**By overlay CR**

| Cohort | Overlay CR | Mapped HCPs | Group 1 HCPs | Group 2 HCPs | Recommended emails | Group 1 NBRx / conv. | Group 2 NBRx / conv. |
|---|---|---|---|---|---|---|---|
| C27 | CR4 | 19,210 | 16,912 | 2,298 | 2,298 | 399 / 2.08% | 238 / 8.44% |
| C27 | CR5 | 9,256 | 7,996 | 1,260 | 1,260 | 308 / 3.28% | 193 / 11.90% |
| C28 | CR4 | 19,479 | 17,174 | 2,305 | 2,305 | 403 / 2.05% | 206 / 7.59% |
| C28 | CR5 | 9,597 | 8,343 | 1,254 | 1,254 | 319 / 3.04% | 191 / 10.85% |

**Group 2 by recommended emails**

| Cohort | Emails | Status | HCPs | HCPs with NBRx > 0 | Actual NBRx | NBRx per HCP | Conversion rate |
|---|---|---|---|---|---|---|---|
| C27 | 1 | EMAILED | 1,489 | 142 | 178 | 0.120 | 9.54% |
| C27 | 1 | NOT EMAILED | 2,069 | 202 | 253 | 0.122 | 9.76% |
| C27 | 1 | Total | 3,558 | 344 | 431 | 0.121 | 9.67% |
| C28 | 1 | EMAILED | 1,844 | 160 | 212 | 0.115 | 8.68% |
| C28 | 1 | NOT EMAILED | 1,715 | 151 | 185 | 0.108 | 8.80% |
| C28 | 1 | Total | 3,559 | 311 | 397 | 0.112 | 8.74% |

* 69.4% / 69.4% of the above-threshold non-writers (stage 1a) are mapped to CR4/CR5 (C27 / C28), holding 71.5% / 71.1% of their NBRx. CR4 has 19,210 / 19,479 and CR5 9,256 / 9,597.
* Group 2 converts at 9.67% / 8.74% vs 2.47% / 2.37% for Group 1, and holds 18.5% / 18.1% of the universe NBRx.
* Within Group 2, emailed HCPs convert at 9.54% / 8.68% vs 9.76% / 8.80% not emailed (1,489 / 1,844 emailed). Group 1 has 10,017 / 12,138 emailed HCPs without a recommendation.
* Not mapped: 8,198 / 8,443 are on the core plan roster but their core territory has no CR4/CR5 overlay territory; 4,335 / 4,357 are not on the core plan roster at all.

## 7. Reconciliation with the integration output counts

| Channel | Cohort | CR | Existing writers (funnel 2-CR) | Existing-writer actions | New writers (funnel 2-CR) | New-writer actions |
|---|---|---|---|---|---|---|
| F2F calls | C27 | CR4 | 13,088 | 7,882 | 19,517 | 2,308 |
| F2F calls | C27 | CR5 | 7,549 | 6,013 | 9,326 | 1,260 |
| F2F calls | C28 | CR4 | 13,391 | 7,804 | 19,799 | 2,317 |
| F2F calls | C28 | CR5 | 7,808 | 6,130 | 9,654 | 1,254 |
| Speaker programs | C27 | CR4 | 13,155 | 5,071 | 37,467 | 6,681 |
| Speaker programs | C27 | CR5 | 7,574 | 4,755 | 13,432 | 3,880 |
| Speaker programs | C28 | CR4 | 13,465 | 4,989 | 39,097 | 6,884 |
| Speaker programs | C28 | CR5 | 7,840 | 4,842 | 13,865 | 4,079 |
| HQ email | C27 | CR4 | 13,142 | 10,214 | 19,210 | 2,298 |
| HQ email | C27 | CR5 | 7,573 | 7,015 | 9,256 | 1,260 |
| HQ email | C28 | CR4 | 13,433 | 10,012 | 19,479 | 2,305 |
| HQ email | C28 | CR5 | 7,820 | 7,149 | 9,597 | 1,254 |

All values equal the CR4/CR5 tables checked on 23 Dec 2026 (HCPs and recommended actions per overlay CR). F2F actions are calls (an HCP can get 2), speaker actions invitations (0/1), HQ actions emails (0/1/3/6).

## Notes and limits

* The overlay keeps the core recommendation unchanged; it only re-labels the territory. Budgets, territory limits and doctor caps are those of the core plans, not of the Strikers optimizer runs.
* Speaker and HQ email patient counts for non-optimized HCPs now come from the 3.1 counterfactuals (step 02 change of 23 Dec 2026); this does not affect the mapped (optimized) HCPs shown here.
* Activity flags count any activity in C2x (any Kerendia rep for F2F), so they do not isolate Strikers rep activity. Speaker program attendance is rare (a few dozen HCPs), so the speaker a / b split is thin.
* Group 1 / Group 2 = recommended actions in the plan, not actions taken. One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of the actions.

