# NBA 3.0 (LightGBM Tweedie): Predicted vs Actual Lift and Gain on the HCP Overlap (C27 and C28)

## 1. Summary

* This document checks how well the **NBA 3.0** model's own forecast describes the actual results: does the model expect the right amount of NBRx at the top of its list (predicted vs actual lift), and the right build-up of NBRx down the list (predicted vs actual cumulative gain)?
* The analysis uses only the HCPs present in both the NBA 3.1 and the NBA 3.0 HCP universes: **217,618 HCPs in C27 and 218,498 in C28**. Actual NBRx and the existing-writer flag are the same as in the NBA 3.1 vs NBA 3.0 comparison.
* **NBA 3.0's forecast is well below actual NBRx.** Total predicted NBRx is only 0.30-0.68 times actual NBRx (existing writers 0.68 / 0.60, non-writers 0.32 / 0.30 in C27 / C28).
* **The shortfall grows down the list.** For all HCPs, the top 10% is forecast at 0.70 (C27) / 0.61 (C28) times actual, but the remaining 90% at only 0.28 / 0.26 times actual.
* **As a result, NBA 3.0 expects NBRx to be far more concentrated at the top than it is.** The top 10% of all HCPs is expected to hold 90.9% / 91.0% of NBRx against an actual 79.9% / 81.1%. The largest gap between predicted and actual gain is 14.1 points for all HCPs, 10.3 for existing writers and 23.3 for non-writers.
* **The ranking itself still works.** The top 2.5% of HCPs actually writes NBRx at 20.5 / 21.0 times the average rate (non-writers 9.0 / 9.2), but less than NBA 3.0 expects (26.1 / 26.1; non-writers 15.4 / 15.4).
* **Implication:** NBA 3.0's predictions can be used to rank HCPs, but not to set NBRx volume expectations for this target: they understate total volume and overstate how much of it sits at the top of the list. The reason for the gap between NBA 3.0's forecast and this NBRx target is still being confirmed.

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
| C27 | All HCPs | 217,618 | 10,040 | 6,176 | 0.62 |
| C27 | Existing writers | 29,471 | 8,162 | 5,572 | 0.68 |
| C27 | Non-writers | 188,147 | 1,878 | 604 | 0.32 |
| C28 | All HCPs | 218,498 | 10,949 | 5,972 | 0.55 |
| C28 | Existing writers | 30,328 | 9,067 | 5,405 | 0.60 |
| C28 | Non-writers | 188,170 | 1,882 | 567 | 0.30 |

## 3. Headline comparison (cumulative share of NBRx)

| Month | Group | Top 2.5%: predicted / actual | Top 10%: predicted / actual | Top 20%: predicted / actual | Top 50%: predicted / actual | Largest gap at any group |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | All HCPs | 65.3% / 51.2% | 90.9% / 79.9% | 96.5% / 88.9% | 99.3% / 97.5% | 14.1 pts |
| C27 | Existing writers | 28.9% / 21.8% | 57.2% / 46.9% | 74.4% / 64.8% | 94.3% / 89.2% | 10.3 pts |
| C27 | Non-writers | 38.6% / 22.4% | 68.2% / 44.9% | 82.0% / 65.3% | 95.3% / 89.7% | 23.3 pts |
| C28 | All HCPs | 65.4% / 52.4% | 91.0% / 81.1% | 96.6% / 90.2% | 99.4% / 97.2% | 12.9 pts |
| C28 | Existing writers | 29.4% / 22.1% | 57.7% / 48.2% | 74.8% / 66.3% | 94.5% / 89.7% | 9.7 pts |
| C28 | Non-writers | 38.5% / 23.0% | 68.0% / 47.6% | 81.9% / 64.0% | 95.3% / 88.7% | 21.4 pts |

"Largest gap at any group" is the biggest difference between predicted and actual cumulative gain across all 40 groups.

## 4. All HCPs

### C27 all HCPs (217,618 HCPs, 10,040 actual NBRx, 6,176 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 5,441 | 4,032 | 5,139 | 0.78 | 26.11 | 20.47 | 65.3% | 51.2% |
| 2 | 5.0% | 5,440 | 928 | 1,512 | 0.61 | 6.01 | 6.02 | 80.3% | 66.2% |
| 3 | 7.5% | 5,441 | 427 | 842 | 0.51 | 2.77 | 3.35 | 87.2% | 74.6% |
| 4 | 10.0% | 5,440 | 230 | 529 | 0.43 | 1.49 | 2.11 | 90.9% | 79.9% |
| 5 | 12.5% | 5,441 | 140 | 342 | 0.41 | 0.91 | 1.36 | 93.2% | 83.3% |

### C28 all HCPs (218,498 HCPs, 10,949 actual NBRx, 5,972 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 5,463 | 3,904 | 5,741 | 0.68 | 26.15 | 20.97 | 65.4% | 52.4% |
| 2 | 5.0% | 5,462 | 893 | 1,712 | 0.52 | 5.98 | 6.25 | 80.3% | 68.1% |
| 3 | 7.5% | 5,463 | 412 | 874 | 0.47 | 2.76 | 3.19 | 87.2% | 76.1% |
| 4 | 10.0% | 5,462 | 222 | 555 | 0.40 | 1.49 | 2.03 | 91.0% | 81.1% |
| 5 | 12.5% | 5,463 | 136 | 395 | 0.34 | 0.91 | 1.44 | 93.2% | 84.7% |

**Takeaway:** in the top 2.5% group, predicted lift is 26.11 vs actual 20.47 (C27) and 26.15 vs 20.97 (C28). After 5 groups (12.5% of HCPs) the model expects 93.2% / 93.2% of NBRx and the actual share is 83.3% / 84.7%, a gap of +9.9 and +8.5 percentage points. The predicted curve sits well above the actual curve, because the forecast falls further below actual for lower-ranked HCPs.

![C27 all hcps: predicted vs actual lift](pred_vs_actual_lift_c27_all_hcps.png)

![C28 all hcps: predicted vs actual lift](pred_vs_actual_lift_c28_all_hcps.png)

![C27 all hcps: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_all_hcps.png)

![C28 all hcps: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_all_hcps.png)

## 5. Existing writers

### C27 existing writers (29,471 HCPs, 8,162 actual NBRx, 5,572 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 737 | 1,613 | 1,779 | 0.91 | 11.57 | 8.72 | 28.9% | 21.8% |
| 2 | 5.0% | 737 | 706 | 866 | 0.82 | 5.07 | 4.24 | 41.6% | 32.4% |
| 3 | 7.5% | 737 | 491 | 629 | 0.78 | 3.53 | 3.08 | 50.4% | 40.1% |
| 4 | 10.0% | 737 | 375 | 555 | 0.68 | 2.69 | 2.72 | 57.2% | 46.9% |
| 5 | 12.5% | 736 | 300 | 469 | 0.64 | 2.16 | 2.30 | 62.6% | 52.7% |

### C28 existing writers (30,328 HCPs, 9,067 actual NBRx, 5,405 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 759 | 1,590 | 2,002 | 0.79 | 11.75 | 8.82 | 29.4% | 22.1% |
| 2 | 5.0% | 758 | 689 | 1,032 | 0.67 | 5.10 | 4.55 | 42.2% | 33.5% |
| 3 | 7.5% | 758 | 477 | 763 | 0.62 | 3.53 | 3.37 | 51.0% | 41.9% |
| 4 | 10.0% | 758 | 363 | 576 | 0.63 | 2.69 | 2.54 | 57.7% | 48.2% |
| 5 | 12.5% | 758 | 294 | 476 | 0.62 | 2.17 | 2.10 | 63.1% | 53.5% |

**Takeaway:** in the top 2.5% group, predicted lift is 11.57 vs actual 8.72 (C27) and 11.75 vs 8.82 (C28). After 5 groups (12.5% of HCPs) the model expects 62.6% / 63.1% of NBRx and the actual share is 52.7% / 53.5%, a gap of +9.9 and +9.7 percentage points. The predicted curve sits well above the actual curve, because the forecast falls further below actual for lower-ranked HCPs.

![C27 existing writers: predicted vs actual lift](pred_vs_actual_lift_c27_existing_writers.png)

![C28 existing writers: predicted vs actual lift](pred_vs_actual_lift_c28_existing_writers.png)

![C27 existing writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_existing_writers.png)

![C28 existing writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_existing_writers.png)

## 6. Non-writers

### C27 non-writers (188,147 HCPs, 1,878 actual NBRx, 604 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 4,704 | 233 | 421 | 0.55 | 15.44 | 8.97 | 38.6% | 22.4% |
| 2 | 5.0% | 4,704 | 87 | 185 | 0.47 | 5.73 | 3.94 | 52.9% | 32.3% |
| 3 | 7.5% | 4,704 | 54 | 149 | 0.36 | 3.57 | 3.17 | 61.9% | 40.2% |
| 4 | 10.0% | 4,703 | 38 | 88 | 0.43 | 2.51 | 1.87 | 68.2% | 44.9% |
| 5 | 12.5% | 4,704 | 28 | 125 | 0.23 | 1.88 | 2.66 | 72.9% | 51.5% |

### C28 non-writers (188,170 HCPs, 1,882 actual NBRx, 567 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5% | 4,705 | 218 | 432 | 0.51 | 15.41 | 9.18 | 38.5% | 23.0% |
| 2 | 5.0% | 4,704 | 81 | 209 | 0.39 | 5.72 | 4.44 | 52.8% | 34.1% |
| 3 | 7.5% | 4,704 | 51 | 118 | 0.43 | 3.57 | 2.51 | 61.7% | 40.3% |
| 4 | 10.0% | 4,704 | 36 | 137 | 0.26 | 2.51 | 2.91 | 68.0% | 47.6% |
| 5 | 12.5% | 4,705 | 27 | 105 | 0.25 | 1.89 | 2.23 | 72.7% | 53.2% |

**Takeaway:** in the top 2.5% group, predicted lift is 15.44 vs actual 8.97 (C27) and 15.41 vs 9.18 (C28). After 5 groups (12.5% of HCPs) the model expects 72.9% / 72.7% of NBRx and the actual share is 51.5% / 53.2%, a gap of +21.3 and +19.5 percentage points. The predicted curve sits well above the actual curve, because the forecast falls further below actual for lower-ranked HCPs.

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
* A matching document for the NBA 3.1 model is in the sibling folder `../nba_3_1/`.

## 9. Source files (this folder)

* `pred_vs_actual_lift_gain_40_c{27,28}_{all_hcps,existing_writers,non_writers}.csv`: all 40 groups with predicted and actual NBRx, lift and gain.
* `pred_vs_actual_lift_c*.png`, `pred_vs_actual_gain_c*.png`: the charts above.
* `README.md`: source predictions and definitions.
