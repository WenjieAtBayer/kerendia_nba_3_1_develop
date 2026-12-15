# Hurdle LightGBM: Predicted vs Actual Lift and Gain (C27 and C28)

## 1. Summary

* This document checks how well the **Hurdle LightGBM** model's own forecast describes the shape of the actual results: does the model expect the right amount of NBRx at the top of its list (predicted vs actual lift), and the right build-up of NBRx down the list (predicted vs actual cumulative gain)?
* **Existing writers and all HCPs: the forecast matches reality closely.** After the top 10% of HCPs, predicted and actual cumulative gain differ by at most 1.8 percentage points, and across all 50 groups by at most 2.2 points.
* **Top-group volumes are forecast well.** In the top 2% group, predicted NBRx is 0.93-1.10 times actual NBRx across all months and HCP groups.
* **Non-writers: the model expects NBRx to be more concentrated at the top than it is.** Predicted top-2% lift is 15.2 (C27) and 15.2 (C28), against an actual 13.3 and 13.6. The top 10% of non-writers is expected to hold 63.8% (C27) / 63.8% (C28) of non-writer NBRx; the actual share is 58.3% / 60.9%.
* **Why:** for the top 10% of non-writers the forecast is close to actual (predicted 1,336 vs actual 1,359 NBRx in C27; 1,377 vs 1,334 in C28). For the remaining 90% of non-writers the model forecasts fewer NBRx than occur (759 vs 974 in C27; 781 vs 855 in C28). Because predicted gain is measured against the model's own (smaller) total, the predicted curve looks more concentrated than the actual one: some new writers come from HCPs the model ranks lower.
* **Implication:** the ranking is sound (actual lift is still 13.3-13.6 times average in the top 2% of non-writers, and top-list volumes are forecast well). Volumes from the lower-ranked non-writers are under-forecast (forecast / actual 0.78 in C27 and 0.91 in C28 beyond the top 10%), so expected new-writer volume from very broad non-writer lists is conservative.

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
| C27 | All HCPs | 294,726 | 10,495 | 10,283 | 0.98 |
| C27 | Existing writers | 29,471 | 8,162 | 8,188 | 1.00 |
| C27 | Non-writers | 265,255 | 2,333 | 2,095 | 0.90 |
| C28 | All HCPs | 294,726 | 11,258 | 10,728 | 0.95 |
| C28 | Existing writers | 30,354 | 9,069 | 8,570 | 0.95 |
| C28 | Non-writers | 264,372 | 2,189 | 2,158 | 0.99 |

## 3. Headline comparison (cumulative share of NBRx)

| Month | Group | Top 2%: predicted / actual | Top 10%: predicted / actual | Top 20%: predicted / actual | Top 50%: predicted / actual | Largest gap at any group |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | All HCPs | 53.9% / 51.9% | 85.7% / 83.9% | 93.3% / 91.7% | 98.4% / 98.2% | 2.2 pts |
| C27 | Existing writers | 21.2% / 20.3% | 49.9% / 49.0% | 67.6% / 66.8% | 91.5% / 92.0% | 1.1 pts |
| C27 | Non-writers | 30.3% / 26.5% | 63.8% / 58.3% | 78.8% / 75.1% | 93.9% / 93.7% | 6.5 pts |
| C28 | All HCPs | 53.4% / 54.6% | 85.6% / 85.5% | 93.3% / 93.0% | 98.4% / 98.2% | 1.3 pts |
| C28 | Existing writers | 21.0% / 21.1% | 49.7% / 50.1% | 67.5% / 68.5% | 91.4% / 91.3% | 1.0 pts |
| C28 | Non-writers | 30.3% / 27.3% | 63.8% / 60.9% | 78.8% / 76.4% | 93.9% / 92.6% | 3.6 pts |

"Largest gap at any group" is the biggest difference between predicted and actual cumulative gain across all 50 groups.

## 4. All HCPs

### C27 all HCPs (294,726 HCPs, 10,495 actual NBRx, 10,283 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,895 | 5,545 | 5,452 | 1.02 | 26.96 | 25.97 | 53.9% | 51.9% |
| 2 | 4% | 5,895 | 1,565 | 1,653 | 0.95 | 7.61 | 7.87 | 69.1% | 67.7% |
| 3 | 6% | 5,894 | 845 | 852 | 0.99 | 4.11 | 4.06 | 77.4% | 75.8% |
| 4 | 8% | 5,895 | 516 | 480 | 1.07 | 2.51 | 2.29 | 82.4% | 80.4% |
| 5 | 10% | 5,894 | 345 | 369 | 0.94 | 1.68 | 1.76 | 85.7% | 83.9% |

### C28 all HCPs (294,726 HCPs, 11,258 actual NBRx, 10,728 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,895 | 5,724 | 6,148 | 0.93 | 26.67 | 27.30 | 53.4% | 54.6% |
| 2 | 4% | 5,895 | 1,645 | 1,704 | 0.97 | 7.67 | 7.57 | 68.7% | 69.7% |
| 3 | 6% | 5,894 | 898 | 828 | 1.08 | 4.18 | 3.68 | 77.1% | 77.1% |
| 4 | 8% | 5,895 | 554 | 550 | 1.01 | 2.58 | 2.44 | 82.2% | 82.0% |
| 5 | 10% | 5,894 | 367 | 392 | 0.94 | 1.71 | 1.74 | 85.6% | 85.5% |

**Takeaway:** on one combined list the top 2% of HCPs is expected to hold 53.9% (C27) / 53.4% (C28) of all NBRx and actually holds 51.9% / 54.6%. Predicted and actual gain differ by at most 2.2 points at any group.

![C27 all hcps: predicted vs actual lift](pred_vs_actual_lift_c27_all_hcps.png)

![C28 all hcps: predicted vs actual lift](pred_vs_actual_lift_c28_all_hcps.png)

![C27 all hcps: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_all_hcps.png)

![C28 all hcps: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_all_hcps.png)

## 5. Existing writers

### C27 existing writers (29,471 HCPs, 8,162 actual NBRx, 8,188 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 590 | 1,735 | 1,659 | 1.05 | 10.58 | 10.15 | 21.2% | 20.3% |
| 2 | 4% | 589 | 828 | 815 | 1.02 | 5.06 | 5.00 | 31.3% | 30.3% |
| 3 | 6% | 590 | 618 | 638 | 0.97 | 3.77 | 3.90 | 38.8% | 38.1% |
| 4 | 8% | 589 | 488 | 451 | 1.08 | 2.98 | 2.76 | 44.8% | 43.7% |
| 5 | 10% | 590 | 415 | 435 | 0.95 | 2.53 | 2.66 | 49.9% | 49.0% |

### C28 existing writers (30,354 HCPs, 9,069 actual NBRx, 8,570 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 608 | 1,800 | 1,911 | 0.94 | 10.48 | 10.52 | 21.0% | 21.1% |
| 2 | 4% | 607 | 868 | 892 | 0.97 | 5.06 | 4.92 | 31.1% | 30.9% |
| 3 | 6% | 607 | 640 | 684 | 0.94 | 3.74 | 3.77 | 38.6% | 38.4% |
| 4 | 8% | 607 | 516 | 624 | 0.83 | 3.01 | 3.44 | 44.6% | 45.3% |
| 5 | 10% | 607 | 435 | 437 | 1.00 | 2.54 | 2.41 | 49.7% | 50.1% |

**Takeaway:** for existing writers the model's expectations match reality closely. Predicted and actual lift in the top 2% are 10.58 vs 10.15 (C27) and 10.48 vs 10.52 (C28), and the top 10% is expected to hold 49.9% / 49.7% of existing-writer NBRx against an actual 49.0% / 50.1%.

![C27 existing writers: predicted vs actual lift](pred_vs_actual_lift_c27_existing_writers.png)

![C28 existing writers: predicted vs actual lift](pred_vs_actual_lift_c28_existing_writers.png)

![C27 existing writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c27_existing_writers.png)

![C28 existing writers: predicted vs actual cumulative gain](pred_vs_actual_gain_c28_existing_writers.png)

## 6. Non-writers

### C27 non-writers (265,255 HCPs, 2,333 actual NBRx, 2,095 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,306 | 636 | 619 | 1.03 | 15.17 | 13.26 | 30.3% | 26.5% |
| 2 | 4% | 5,305 | 274 | 271 | 1.01 | 6.55 | 5.81 | 43.4% | 38.1% |
| 3 | 6% | 5,305 | 184 | 190 | 0.97 | 4.39 | 4.07 | 52.2% | 46.3% |
| 4 | 8% | 5,305 | 136 | 138 | 0.98 | 3.24 | 2.96 | 58.7% | 52.2% |
| 5 | 10% | 5,305 | 107 | 141 | 0.76 | 2.54 | 3.02 | 63.8% | 58.3% |

### C28 non-writers (264,372 HCPs, 2,189 actual NBRx, 2,158 predicted NBRx)

| Group | Cumulative HCPs | HCPs in group | Predicted NBRx | Actual NBRx | Forecast / actual | Predicted lift | Actual lift | Predicted gain | Actual gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,288 | 655 | 597 | 1.10 | 15.17 | 13.63 | 30.3% | 27.3% |
| 2 | 4% | 5,287 | 283 | 275 | 1.03 | 6.56 | 6.28 | 43.5% | 39.8% |
| 3 | 6% | 5,288 | 190 | 206 | 0.92 | 4.39 | 4.70 | 52.3% | 49.2% |
| 4 | 8% | 5,287 | 140 | 146 | 0.96 | 3.24 | 3.34 | 58.7% | 55.9% |
| 5 | 10% | 5,288 | 109 | 110 | 0.99 | 2.53 | 2.51 | 63.8% | 60.9% |

**Takeaway:** in the top 2% group the forecast volume is close to actual (forecast/actual 1.03 in C27, 1.10 in C28), and actual lift is high (13.3 and 13.6). Predicted lift is higher still (15.2 and 15.2) because the model expects fewer NBRx from the rest of the non-writers than actually occur. As a result the predicted gain curve sits above the actual curve: by 5.5 points (C27) and 2.9 points (C28) at the top 10%.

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
* A matching document for the LightGBM Tweedie model is in the sibling folder `../lgb_tweedie/`.

## 9. Source files (this folder)

* `pred_vs_actual_lift_gain_50_c{27,28}_{all_hcps,existing_writers,non_writers}.csv`: all 50 groups with predicted and actual NBRx, lift and gain.
* `pred_vs_actual_lift_c*.png`, `pred_vs_actual_gain_c*.png`: the charts above.
* `README.md`: source model run (`1e0be89d8b2c4f44996546ba4eeaac34`) and definitions.
