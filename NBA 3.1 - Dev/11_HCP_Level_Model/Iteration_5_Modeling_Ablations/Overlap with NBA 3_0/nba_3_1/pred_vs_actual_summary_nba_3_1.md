# NBA 3.1 (LightGBM Tweedie): Predicted vs Actual Lift and Gain on the HCP Overlap (C27 and C28)

## 1. Summary

* This document checks how well the **NBA 3.1** model's own forecast describes the actual results: does the model expect the right amount of NBRx at the top of its list (predicted vs actual lift), and the right build-up of NBRx down the list (predicted vs actual cumulative gain)?
* The analysis uses only the HCPs present in both the NBA 3.1 and the NBA 3.0 HCP universes: **217,618 HCPs in C27 and 218,498 in C28**. Actual NBRx and the existing-writer flag are the same as in the NBA 3.1 vs NBA 3.0 comparison.
* **The forecast matches reality closely in every month and HCP group.** Predicted and actual cumulative gain never differ by more than 2.8 percentage points at any of the 40 groups (existing writers at most 1.8, all HCPs at most 1.2).
* **Volumes are forecast well.** Total predicted NBRx is 0.91-0.99 times actual NBRx, and in the top 2.5% group 0.94-1.06 times actual.
* **Non-writers: small tilt towards the top.** The top 10% of non-writers is expected to hold 62.1% (C27) / 62.1% (C28) of non-writer NBRx; the actual share is 59.8% / 60.8%. The top 10% is forecast close to actual (forecast / actual 0.94 in C27, 0.95 in C28), while the remaining 90% is slightly under-forecast (0.85 and 0.90).
* **Implication:** NBA 3.1's predictions can be used both to rank HCPs and to set volume expectations for target lists of any size, with a slightly conservative view for broad non-writer lists.

## 2. How to read this document

| Term | Meaning |
| --- | --- |
| Groups | The model ranks HCPs from highest to lowest predicted NBRx. The ranked list is cut into 40 groups of equal size (2.5% of HCPs each). Group 1 holds the HCPs with the highest prediction. Each population (all HCPs, existing writers, non-writers) is ranked and grouped on its own. |
| Predicted NBRx / Actual NBRx | Sum of the model's predicted NBRx / sum of actual NBRx for the HCPs in the group. |
| Forecast / actual | Predicted NBRx divided by actual NBRx in the group (1.00 = exact). |
| Predicted lift | Predicted NBRx per HCP in the group divided by the average predicted NBRx per HCP in the population: how much better than average the model expects the group to be. |
| Actual lift | Actual NBRx per HCP in the group divided by the average actual NBRx per HCP in the population: how much better than average the group really was. Lift 1.0 = a random list. |
| Predicted gain / actual gain | Share of all predicted / actual NBRx captured from group 1 down to the group shown. A random list would capture 2.5% per group (12.5% after 5 groups). |

When the predicted and actual curves lie close together, the model's expectations about where NBRx will come from are reliable.

**Population:** HCPs in both the NBA 3.1 and NBA 3.0 HCP universes, in backtest months C27 and C28.

| Month | Group | HCPs | Actual NBRx | Predicted NBRx | Forecast / actual |
| --- | --- | --- | --- | --- | --- |
| C27 | All HCPs | 217,618 | 10,040 | 9,809 | 0.98 |
| C27 | Existing writers | 29,471 | 8,162 | 8,108 | 0.99 |
| C27 | Non-writers | 188,147 | 1,878 | 1,701 | 0.91 |
| C28 | All HCPs | 218,498 | 10,949 | 10,340 | 0.94 |
| C28 | Existing writers | 30,328 | 9,067 | 8,597 | 0.95 |
| C28 | Non-writers | 188,170 | 1,882 | 1,743 | 0.93 |

## 3. Headline comparison (cumulative share of NBRx)

| Month | Group | Top 2.5%: predicted / actual | Top 10%: predicted / actual | Top 20%: predicted / actual | Top 50%: predicted / actual | Largest gap at any group |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | All HCPs | 54.4% / 53.2% | 83.7% / 82.6% | 92.9% / 92.0% | 98.6% / 98.4% | 1.2 pts |
| C27 | Existing writers | 24.9% / 23.3% | 50.6% / 49.0% | 67.9% / 67.6% | 91.5% / 91.9% | 1.8 pts |
| C27 | Non-writers | 31.9% / 30.5% | 62.1% / 59.8% | 78.3% / 76.5% | 94.3% / 93.8% | 2.8 pts |
| C28 | All HCPs | 54.3% / 54.6% | 83.8% / 83.1% | 92.9% / 92.7% | 98.6% / 98.4% | 0.7 pts |
| C28 | Existing writers | 24.8% / 23.8% | 50.6% / 50.3% | 68.0% / 68.7% | 91.6% / 91.4% | 1.2 pts |
| C28 | Non-writers | 32.0% / 29.8% | 62.1% / 60.8% | 78.3% / 77.5% | 94.3% / 93.6% | 2.4 pts |

"Largest gap at any group" is the biggest difference between predicted and actual cumulative gain across all 40 groups.

## 4. All HCPs

### C27 all HCPs (217,618 HCPs, 10,040 actual NBRx, 9,809 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 5,441 | 5,337 | 5,341 | 1.00 | 21.76 | 21.28 | 54.4% | 53.2% |
| 2 | 5.0% | 5,440 | 1,523 | 1,582 | 0.96 | 6.21 | 6.30 | 69.9% | 69.0% |
| 3 | 7.5% | 5,441 | 838 | 846 | 0.99 | 3.41 | 3.37 | 78.5% | 77.4% |
| 4 | 10.0% | 5,440 | 516 | 527 | 0.98 | 2.11 | 2.10 | 83.7% | 82.6% |
| 5 | 12.5% | 5,441 | 342 | 382 | 0.90 | 1.40 | 1.52 | 87.2% | 86.4% |

### C28 all HCPs (218,498 HCPs, 10,949 actual NBRx, 10,340 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 5,463 | 5,616 | 5,973 | 0.94 | 21.72 | 21.82 | 54.3% | 54.6% |
| 2 | 5.0% | 5,462 | 1,613 | 1,714 | 0.94 | 6.24 | 6.26 | 69.9% | 70.2% |
| 3 | 7.5% | 5,463 | 890 | 850 | 1.05 | 3.44 | 3.10 | 78.5% | 78.0% |
| 4 | 10.0% | 5,462 | 549 | 567 | 0.97 | 2.12 | 2.07 | 83.8% | 83.1% |
| 5 | 12.5% | 5,463 | 361 | 405 | 0.89 | 1.40 | 1.48 | 87.3% | 86.8% |

**Takeaway:** in the top 2.5% group, predicted lift is 21.76 vs actual 21.28 (C27) and 21.72 vs 21.82 (C28). After 5 groups (12.5% of HCPs) the model expects 87.2% / 87.3% of NBRx and the actual share is 86.4% / 86.8%, a gap of +0.8 and +0.5 percentage points. The two curves are close.

![C27 all hcps: predicted vs actual lift](pred_vs_actual_lift_c27_all_hcps.png)

![C28 all hcps: predicted vs actual lift](pred_vs_actual_lift_c28_all_hcps.png)

![C27 all hcps: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_all_hcps.png)

![C28 all hcps: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_all_hcps.png)

## 5. Existing writers

### C27 existing writers (29,471 HCPs, 8,162 actual NBRx, 8,108 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 737 | 2,020 | 1,900 | 1.06 | 9.96 | 9.31 | 24.9% | 23.3% |
| 2 | 5.0% | 737 | 912 | 904 | 1.01 | 4.50 | 4.43 | 36.2% | 34.4% |
| 3 | 7.5% | 737 | 654 | 686 | 0.95 | 3.23 | 3.36 | 44.2% | 42.8% |
| 4 | 10.0% | 737 | 515 | 513 | 1.00 | 2.54 | 2.51 | 50.6% | 49.0% |
| 5 | 12.5% | 736 | 429 | 466 | 0.92 | 2.12 | 2.29 | 55.9% | 54.8% |

### C28 existing writers (30,328 HCPs, 9,067 actual NBRx, 8,597 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 759 | 2,135 | 2,156 | 0.99 | 9.92 | 9.50 | 24.8% | 23.8% |
| 2 | 5.0% | 758 | 971 | 1,014 | 0.96 | 4.52 | 4.47 | 36.1% | 35.0% |
| 3 | 7.5% | 758 | 697 | 788 | 0.88 | 3.25 | 3.48 | 44.2% | 43.7% |
| 4 | 10.0% | 758 | 551 | 602 | 0.91 | 2.56 | 2.66 | 50.6% | 50.3% |
| 5 | 12.5% | 758 | 458 | 521 | 0.88 | 2.13 | 2.30 | 56.0% | 56.0% |

**Takeaway:** in the top 2.5% group, predicted lift is 9.96 vs actual 9.31 (C27) and 9.92 vs 9.50 (C28). After 5 groups (12.5% of HCPs) the model expects 55.9% / 56.0% of NBRx and the actual share is 54.8% / 56.0%, a gap of +1.1 and -0.1 percentage points. The two curves are close.

![C27 existing writers: predicted vs actual lift](pred_vs_actual_lift_c27_existing_writers.png)

![C28 existing writers: predicted vs actual lift](pred_vs_actual_lift_c28_existing_writers.png)

![C27 existing writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_existing_writers.png)

![C28 existing writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_existing_writers.png)

## 6. Non-writers

### C27 non-writers (188,147 HCPs, 1,878 actual NBRx, 1,701 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 4,704 | 542 | 572 | 0.95 | 12.75 | 12.18 | 31.9% | 30.5% |
| 2 | 5.0% | 4,704 | 238 | 247 | 0.96 | 5.60 | 5.26 | 45.9% | 43.6% |
| 3 | 7.5% | 4,704 | 159 | 174 | 0.91 | 3.74 | 3.71 | 55.2% | 52.9% |
| 4 | 10.0% | 4,703 | 118 | 130 | 0.90 | 2.76 | 2.77 | 62.1% | 59.8% |
| 5 | 12.5% | 4,704 | 91 | 97 | 0.94 | 2.15 | 2.07 | 67.5% | 65.0% |

### C28 non-writers (188,170 HCPs, 1,882 actual NBRx, 1,743 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 4,705 | 558 | 561 | 0.99 | 12.80 | 11.92 | 32.0% | 29.8% |
| 2 | 5.0% | 4,704 | 241 | 257 | 0.94 | 5.54 | 5.46 | 45.9% | 43.5% |
| 3 | 7.5% | 4,704 | 163 | 177 | 0.92 | 3.74 | 3.76 | 55.2% | 52.9% |
| 4 | 10.0% | 4,704 | 121 | 150 | 0.80 | 2.77 | 3.19 | 62.1% | 60.8% |
| 5 | 12.5% | 4,705 | 94 | 83 | 1.13 | 2.15 | 1.76 | 67.5% | 65.2% |

**Takeaway:** in the top 2.5% group, predicted lift is 12.75 vs actual 12.18 (C27) and 12.80 vs 11.92 (C28). After 5 groups (12.5% of HCPs) the model expects 67.5% / 67.5% of NBRx and the actual share is 65.0% / 65.2%, a gap of +2.5 and +2.2 percentage points. The two curves are close.

![C27 non-writers: predicted vs actual lift](pred_vs_actual_lift_c27_non_writers.png)

![C28 non-writers: predicted vs actual lift](pred_vs_actual_lift_c28_non_writers.png)

![C27 non-writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_non_writers.png)

![C28 non-writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_non_writers.png)

## 7. Reading the charts

* **Lift charts** (`pred_vs_actual_lift_*.png`): one pair of bars per group for all 40 groups; blue = predicted lift, orange = actual lift. The dashed line at 1.0 is a random list. Bars of similar height mean the model correctly expected how strong each group would be.
* **Gain charts** (`pred_vs_actual_gain_*.png`): blue = predicted cumulative gain, orange = actual cumulative gain, dashed diagonal = random list. The inset zooms in on the top 20% of HCPs. Curves lying on top of each other mean the model correctly expected how NBRx builds up down the list.

## 8. Notes for interpretation

* Predicted lift and gain come from the model's own predictions and show what the model *expects*; actual lift and gain show what happened. Both use the same ranking.
* Predicted lift is scaled by the model's own average predicted NBRx per HCP, so predicted and actual curves are compared on their shape. Differences in total volume show in the forecast / actual column.
* Single-group values can move up and down between neighbouring groups; cumulative gain is the more stable measure.
* About 26% of the NBA 3.1 HCP universe (294,726 HCPs) is not in the NBA 3.0 data and is not part of this analysis.
* A matching document for the NBA 3.0 model is in the sibling folder `../nba_3_0/`.

## 9. Source files (this folder)

* `pred_vs_actual_lift_gain_40_c{27,28}_{all_hcps,existing_writers,non_writers}.csv`: all 40 groups with predicted and actual NBRx, lift and gain.
* `pred_vs_actual_lift_c*.png`, `pred_vs_actual_gain_c*.png`: the charts above.
* `README.md`: source predictions and definitions.
