# LightGBM Tweedie: Predicted vs Actual Lift and Gain (C27 and C28)

## 1. Summary

* This document checks how well the **LightGBM Tweedie** model's own forecast describes the shape of the actual results: does the model expect the right amount of NBRx at the top of its list (predicted vs actual lift), and the right build-up of NBRx down the list (predicted vs actual cumulative gain)?
* **Existing writers and all HCPs: the forecast matches reality closely.** After the top 10% of HCPs, predicted and actual cumulative gain differ by at most 2.7 percentage points, and across all 50 groups by at most 2.9 points.
* **Top-group volumes are forecast well.** In the top 2% group, predicted NBRx is 0.94-1.08 times actual NBRx across all months and HCP groups.
* **Non-writers: the model expects NBRx to be more concentrated at the top than it is.** Predicted top-2% lift is 15.4 (C27) and 15.4 (C28), against an actual 13.3 and 14.1. The top 10% of non-writers is expected to hold 64.6% (C27) / 64.6% (C28) of non-writer NBRx; the actual share is 57.4% / 61.0%.
* **Why:** for the top 10% of non-writers the forecast is close to actual (predicted 1,245 vs actual 1,340 NBRx in C27; 1,271 vs 1,336 in C28). For the remaining 90% of non-writers the model forecasts fewer NBRx than occur (683 vs 993 in C27; 698 vs 853 in C28). Because predicted gain is measured against the model's own (smaller) total, the predicted curve looks more concentrated than the actual one: some new writers come from HCPs the model ranks lower.
* **Implication:** the ranking is sound (actual lift is still 13.3-14.1 times average in the top 2% of non-writers, and top-list volumes are forecast well). Volumes from the lower-ranked non-writers are under-forecast (forecast / actual 0.69 in C27 and 0.82 in C28 beyond the top 10%), so expected new-writer volume from very broad non-writer lists is conservative.

## 2. How to read this document

| Term | Meaning |
| --- | --- |
| Groups | The model ranks HCPs from highest to lowest predicted NBRx. The ranked list is cut into 50 groups of equal size (2% of HCPs each). Group 1 holds the HCPs with the highest prediction. Each population (all HCPs, existing writers, non-writers) is ranked and grouped on its own. |
| Predicted NBRx / Actual NBRx | Sum of the model's predicted NBRx / sum of actual NBRx for the HCPs in the group. |
| Forecast / actual | Predicted NBRx divided by actual NBRx in the group (1.00 = exact). |
| Predicted lift | Predicted NBRx per HCP in the group divided by the average predicted NBRx per HCP in the population: how much better than average the model expects the group to be. |
| Actual lift | Actual NBRx per HCP in the group divided by the average actual NBRx per HCP in the population: how much better than average the group really was. Lift 1.0 = a random list. |
| Predicted gain / actual gain | Share of all predicted / actual NBRx captured from group 1 down to the group shown. A random list would capture 2% per group (10% after 5 groups). |

When the predicted and actual curves lie close together, the model's expectations about who will write, and how much, are reliable.

**Population:** all 294,726 HCPs in the NBA 3.1 HCP universe, in backtest months C27 and C28 (not used to train the model).

| Month | Group | HCPs | Actual NBRx | Predicted NBRx | Forecast / actual |
| --- | --- | --- | --- | --- | --- |
| C27 | All HCPs | 294,726 | 10,495 | 10,037 | 0.96 |
| C27 | Existing writers | 29,471 | 8,162 | 8,108 | 0.99 |
| C27 | Non-writers | 265,255 | 2,333 | 1,929 | 0.83 |
| C28 | All HCPs | 294,726 | 11,258 | 10,567 | 0.94 |
| C28 | Existing writers | 30,354 | 9,069 | 8,598 | 0.95 |
| C28 | Non-writers | 264,372 | 2,189 | 1,969 | 0.90 |

## 3. Headline comparison (cumulative share of NBRx)

| Month | Group | Top 2%: predicted / actual | Top 10%: predicted / actual | Top 20%: predicted / actual | Top 50%: predicted / actual | Largest gap at any group |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | All HCPs | 54.9% / 52.6% | 86.5% / 83.9% | 93.8% / 91.4% | 98.6% / 98.1% | 2.9 pts |
| C27 | Existing writers | 22.0% / 20.2% | 50.6% / 49.0% | 67.9% / 67.6% | 91.5% / 91.9% | 2.1 pts |
| C27 | Non-writers | 30.8% / 26.7% | 64.6% / 57.4% | 79.5% / 74.5% | 94.3% / 93.9% | 7.2 pts |
| C28 | All HCPs | 54.8% / 54.7% | 86.7% / 85.5% | 93.9% / 93.0% | 98.7% / 98.1% | 1.4 pts |
| C28 | Existing writers | 21.9% / 20.8% | 50.7% / 50.3% | 68.0% / 68.7% | 91.6% / 91.4% | 1.1 pts |
| C28 | Non-writers | 30.9% / 28.2% | 64.6% / 61.0% | 79.5% / 76.9% | 94.3% / 92.6% | 3.9 pts |

"Largest gap at any group" is the biggest difference between predicted and actual cumulative gain across all 50 groups.

## 4. All HCPs

### C27 all HCPs (294,726 HCPs, 10,495 actual NBRx, 10,037 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,895 | 5,511 | 5,518 | 1.00 | 27.45 | 26.29 | 54.9% | 52.6% |
| 2 | 4% | 5,895 | 1,526 | 1,573 | 0.97 | 7.60 | 7.49 | 70.1% | 67.6% |
| 3 | 6% | 5,894 | 820 | 824 | 1.00 | 4.09 | 3.93 | 78.3% | 75.4% |
| 4 | 8% | 5,895 | 500 | 541 | 0.92 | 2.49 | 2.58 | 83.3% | 80.6% |
| 5 | 10% | 5,894 | 330 | 345 | 0.96 | 1.64 | 1.64 | 86.5% | 83.9% |

### C28 all HCPs (294,726 HCPs, 11,258 actual NBRx, 10,567 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,895 | 5,790 | 6,160 | 0.94 | 27.39 | 27.36 | 54.8% | 54.7% |
| 2 | 4% | 5,895 | 1,616 | 1,692 | 0.96 | 7.65 | 7.51 | 70.1% | 69.7% |
| 3 | 6% | 5,894 | 874 | 834 | 1.05 | 4.13 | 3.70 | 78.4% | 77.2% |
| 4 | 8% | 5,895 | 531 | 547 | 0.97 | 2.51 | 2.43 | 83.4% | 82.0% |
| 5 | 10% | 5,894 | 348 | 397 | 0.88 | 1.65 | 1.76 | 86.7% | 85.5% |

**Takeaway:** on one combined list the top 2% of HCPs is expected to hold 54.9% (C27) / 54.8% (C28) of all NBRx and actually holds 52.6% / 54.7%. Predicted and actual gain differ by at most 2.9 points at any group.

![C27 all hcps: predicted vs actual lift](pred_vs_actual_lift_c27_all_hcps.png)

![C28 all hcps: predicted vs actual lift](pred_vs_actual_lift_c28_all_hcps.png)

![C27 all hcps: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_all_hcps.png)

![C28 all hcps: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_all_hcps.png)

## 5. Existing writers

### C27 existing writers (29,471 HCPs, 8,162 actual NBRx, 8,108 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 590 | 1,783 | 1,648 | 1.08 | 10.98 | 10.09 | 22.0% | 20.2% |
| 2 | 4% | 589 | 825 | 803 | 1.03 | 5.09 | 4.92 | 32.2% | 30.0% |
| 3 | 6% | 590 | 608 | 663 | 0.92 | 3.75 | 4.06 | 39.7% | 38.2% |
| 4 | 8% | 589 | 482 | 480 | 1.00 | 2.97 | 2.94 | 45.6% | 44.0% |
| 5 | 10% | 590 | 404 | 409 | 0.99 | 2.49 | 2.50 | 50.6% | 49.0% |

### C28 existing writers (30,354 HCPs, 9,069 actual NBRx, 8,598 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 608 | 1,882 | 1,885 | 1.00 | 10.93 | 10.38 | 21.9% | 20.8% |
| 2 | 4% | 607 | 881 | 926 | 0.95 | 5.12 | 5.11 | 32.1% | 31.0% |
| 3 | 6% | 607 | 645 | 705 | 0.91 | 3.75 | 3.89 | 39.6% | 38.8% |
| 4 | 8% | 607 | 516 | 556 | 0.93 | 3.00 | 3.07 | 45.6% | 44.9% |
| 5 | 10% | 607 | 431 | 491 | 0.88 | 2.51 | 2.71 | 50.7% | 50.3% |

**Takeaway:** for existing writers the model's expectations match reality closely. Predicted and actual lift in the top 2% are 10.98 vs 10.09 (C27) and 10.93 vs 10.38 (C28), and the top 10% is expected to hold 50.6% / 50.7% of existing-writer NBRx against an actual 49.0% / 50.3%.

![C27 existing writers: predicted vs actual lift](pred_vs_actual_lift_c27_existing_writers.png)

![C28 existing writers: predicted vs actual lift](pred_vs_actual_lift_c28_existing_writers.png)

![C27 existing writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_existing_writers.png)

![C28 existing writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_existing_writers.png)

## 6. Non-writers

### C27 non-writers (265,255 HCPs, 2,333 actual NBRx, 1,929 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,306 | 595 | 622 | 0.96 | 15.42 | 13.33 | 30.8% | 26.7% |
| 2 | 4% | 5,305 | 256 | 275 | 0.93 | 6.64 | 5.89 | 44.1% | 38.4% |
| 3 | 6% | 5,305 | 170 | 185 | 0.92 | 4.42 | 3.96 | 53.0% | 46.4% |
| 4 | 8% | 5,305 | 126 | 144 | 0.88 | 3.27 | 3.09 | 59.5% | 52.6% |
| 5 | 10% | 5,305 | 98 | 114 | 0.86 | 2.54 | 2.44 | 64.6% | 57.4% |

### C28 non-writers (264,372 HCPs, 2,189 actual NBRx, 1,969 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,288 | 608 | 618 | 0.98 | 15.45 | 14.11 | 30.9% | 28.2% |
| 2 | 4% | 5,287 | 260 | 286 | 0.91 | 6.59 | 6.53 | 44.1% | 41.3% |
| 3 | 6% | 5,288 | 174 | 170 | 1.03 | 4.43 | 3.88 | 52.9% | 49.1% |
| 4 | 8% | 5,287 | 129 | 156 | 0.83 | 3.27 | 3.56 | 59.5% | 56.2% |
| 5 | 10% | 5,288 | 100 | 106 | 0.94 | 2.54 | 2.42 | 64.6% | 61.0% |

**Takeaway:** in the top 2% group the forecast volume is close to actual (forecast/actual 0.96 in C27, 0.98 in C28), and actual lift is high (13.3 and 14.1). Predicted lift is higher still (15.4 and 15.4) because the model expects fewer NBRx from the rest of the non-writers than actually occur. As a result the predicted gain curve sits above the actual curve: by 7.1 points (C27) and 3.5 points (C28) at the top 10%.

![C27 non-writers: predicted vs actual lift](pred_vs_actual_lift_c27_non_writers.png)

![C28 non-writers: predicted vs actual lift](pred_vs_actual_lift_c28_non_writers.png)

![C27 non-writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_non_writers.png)

![C28 non-writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_non_writers.png)

## 7. Reading the charts

* **Lift charts** (`pred_vs_actual_lift_*.png`): one pair of bars per group for all 50 groups; blue = predicted lift, orange = actual lift. The dashed line at 1.0 is a random list. Bars of similar height mean the model correctly expected how strong each group would be.
* **Gain charts** (`pred_vs_actual_gain_*.png`): blue = predicted cumulative gain, orange = actual cumulative gain, dashed diagonal = random list. The inset zooms in on the top 20% of HCPs. Curves lying on top of each other mean the model correctly expected how NBRx builds up down the list.

## 8. Notes for interpretation

* Predicted lift and gain are calculated from the model's own predictions, so they show what the model *expects*. Actual lift and gain show what happened. The ranking used for both is the same.
* Predicted lift is scaled by the average *predicted* NBRx per HCP, so predicted and actual curves are compared on their shape. A difference in total volume shows up in the forecast / actual column.
* Single-group values can move up and down between neighbouring groups; cumulative gain is the more stable measure.
* A matching document for the Hurdle LightGBM model is in the sibling folder `../hurdle_lgb/`.

## 9. Source files (this folder)

* `pred_vs_actual_lift_gain_50_c{27,28}_{all_hcps,existing_writers,non_writers}.csv`: all 50 groups with predicted and actual NBRx, lift and gain.
* `pred_vs_actual_lift_c*.png`, `pred_vs_actual_gain_c*.png`: the charts above.
* `README.md`: source model run (`3f2934e4eefc4170b4844db39e97d010`) and definitions.
