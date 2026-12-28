# NBA 3.1 Model Options: Hurdle LightGBM vs LightGBM Tweedie, Lift and Gain Results (C27 and C28)

## 1. Summary

* We compared two candidate NBA 3.1 HCP models:
  * **Hurdle LightGBM** (two stages): first predicts whether an HCP will write Kerendia NBRx in the month, then how many NBRx they will write if they do.
  * **LightGBM Tweedie** (one stage): predicts the expected number of NBRx directly.
* **The two models rank HCPs almost identically.** Across all 50 groups, both months and all three HCP groups, the cumulative share of NBRx captured never differs by more than 1.5 percentage points, and in most cases by less than 1 point.
* **Neither model is consistently ahead.** Each model is slightly ahead in some groups and slightly behind in others, and the order changes between C27 and C28.
* Both models concentrate NBRx strongly at the top of the list:
  * **Existing writers:** the top 10% capture about 49-50% of existing-writer NBRx.
  * **Non-writers:** the top 10% capture about 57-61% of non-writer NBRx, and the top 2% of non-writers write NBRx at 13-14 times the average rate.
  * **All HCPs:** the top 2% capture 52-55% of all NBRx.
* **Implication:** ranking quality does not separate the two options. The choice can rest on other criteria (for example forecast accuracy and calibration, simplicity, and maintenance). The single-stage LightGBM Tweedie model is the simpler of the two.

## 2. How to read lift and gain

| Term | Meaning |
| --- | --- |
| Groups | Each model ranks HCPs from highest to lowest predicted NBRx. The ranked list is cut into 50 groups of equal size (2% of HCPs each). Group 1 holds the HCPs with the highest prediction. |
| Lift (NBRx) | NBRx per HCP in the group divided by the average NBRx per HCP in the whole population. Lift 1.0 = the same as a random list; lift 10 = 10 times the average. |
| Lift (writers) | Same idea, using the share of HCPs who wrote at least one NBRx in the month (for non-writers: new writers). |
| Cumulative gain | Share of all NBRx (or of all writers) captured by group 1 down to the group shown. A random list would capture 2% per group (10% after 5 groups). |

**Compared population:** all 294,726 HCPs in the NBA 3.1 HCP universe, in backtest months C27 and C28 (neither model was trained on these months). Both models are judged on the same HCPs and the same actual NBRx. Each population (existing writers, non-writers, all HCPs) is ranked and grouped on its own.

| Month | Group | HCPs | HCPs per 2% group | Actual NBRx | HCPs with NBRx |
| --- | --- | --- | --- | --- | --- |
| C27 | Existing writers | 29,471 | about 589-590 | 8,162 | 5,031 |
| C27 | Non-writers | 265,255 | about 5,305 | 2,333 | 2,058 (new writers) |
| C27 | All HCPs | 294,726 | about 5,894 | 10,495 | 7,089 |
| C28 | Existing writers | 30,354 | about 607-608 | 9,069 | 5,463 |
| C28 | Non-writers | 264,372 | about 5,287 | 2,189 | 1,892 (new writers) |
| C28 | All HCPs | 294,726 | about 5,894 | 11,258 | 7,355 |

The tables below show the top 5 groups (top 10% of HCPs). All 50 groups are shown in the charts.

## 3. Headline comparison (cumulative share of NBRx captured)

| Month | Group | Top 2%: Hurdle / Tweedie | Top 10%: Hurdle / Tweedie | Top 20%: Hurdle / Tweedie | Top 50%: Hurdle / Tweedie | Largest gap at any group |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | Existing writers | 20.3% / 20.2% | 49.0% / 49.0% | 66.8% / 67.6% | 92.0% / 91.9% | 0.9 pts |
| C27 | Non-writers | 26.5% / 26.7% | 58.3% / 57.4% | 75.1% / 74.5% | 93.7% / 93.9% | 1.5 pts |
| C27 | All HCPs | 51.9% / 52.6% | 83.9% / 83.9% | 91.7% / 91.4% | 98.2% / 98.1% | 0.6 pts |
| C28 | Existing writers | 21.1% / 20.8% | 50.1% / 50.3% | 68.5% / 68.7% | 91.3% / 91.4% | 0.5 pts |
| C28 | Non-writers | 27.3% / 28.2% | 60.9% / 61.0% | 76.4% / 76.9% | 92.6% / 92.6% | 1.5 pts |
| C28 | All HCPs | 54.6% / 54.7% | 85.5% / 85.5% | 93.0% / 93.0% | 98.2% / 98.1% | 0.3 pts |

"Largest gap at any group" is the biggest difference in cumulative NBRx share between the two models across all 50 groups.

## 4. Existing writers

### C27 existing writers (29,471 HCPs, 8,162 NBRx, 5,031 HCPs with NBRx)

| Group | Cumulative HCPs | NBRx: Hurdle | NBRx: Tweedie | Lift NBRx: Hurdle | Lift NBRx: Tweedie | Gain NBRx: Hurdle | Gain NBRx: Tweedie | Lift writers: Hurdle | Lift writers: Tweedie | Gain writers: Hurdle | Gain writers: Tweedie |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 1,659 | 1,648 | 10.15 | 10.09 | 20.3% | 20.2% | 5.02 | 5.01 | 10.1% | 10.0% |
| 2 | 4% | 815 | 803 | 5.00 | 4.92 | 30.3% | 30.0% | 4.08 | 4.10 | 18.2% | 18.2% |
| 3 | 6% | 638 | 663 | 3.90 | 4.06 | 38.1% | 38.2% | 3.51 | 3.53 | 25.2% | 25.3% |
| 4 | 8% | 451 | 480 | 2.76 | 2.94 | 43.7% | 44.0% | 2.92 | 2.87 | 31.1% | 31.0% |
| 5 | 10% | 435 | 409 | 2.66 | 2.50 | 49.0% | 49.0% | 2.64 | 2.72 | 36.4% | 36.5% |

### C28 existing writers (30,354 HCPs, 9,069 NBRx, 5,463 HCPs with NBRx)

| Group | Cumulative HCPs | NBRx: Hurdle | NBRx: Tweedie | Lift NBRx: Hurdle | Lift NBRx: Tweedie | Gain NBRx: Hurdle | Gain NBRx: Tweedie | Lift writers: Hurdle | Lift writers: Tweedie | Gain writers: Hurdle | Gain writers: Tweedie |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 1,911 | 1,885 | 10.52 | 10.38 | 21.1% | 20.8% | 4.85 | 4.81 | 9.7% | 9.6% |
| 2 | 4% | 892 | 926 | 4.92 | 5.11 | 30.9% | 31.0% | 3.93 | 4.01 | 17.6% | 17.6% |
| 3 | 6% | 684 | 705 | 3.77 | 3.89 | 38.4% | 38.8% | 3.39 | 3.31 | 24.3% | 24.3% |
| 4 | 8% | 624 | 556 | 3.44 | 3.07 | 45.3% | 44.9% | 3.16 | 3.05 | 30.7% | 30.4% |
| 5 | 10% | 437 | 491 | 2.41 | 2.71 | 50.1% | 50.3% | 2.58 | 2.76 | 35.8% | 35.9% |

**Takeaway:** for existing writers the two models are practically the same. The top 2% write NBRx at about 10 times the average rate with either model, and the top 10% capture about half of existing-writer NBRx. The cumulative gains differ by at most 0.4 percentage points in the top 5 groups.

![C27 existing writers: lift and gain, Hurdle LightGBM vs LightGBM Tweedie](lift_compare_c27_existing_writers.png)

![C28 existing writers: lift and gain, Hurdle LightGBM vs LightGBM Tweedie](lift_compare_c28_existing_writers.png)

## 5. Non-writers

### C27 non-writers (265,255 HCPs, 2,333 NBRx, 2,058 new writers)

| Group | Cumulative HCPs | NBRx: Hurdle | NBRx: Tweedie | Lift NBRx: Hurdle | Lift NBRx: Tweedie | Gain NBRx: Hurdle | Gain NBRx: Tweedie | Lift writers: Hurdle | Lift writers: Tweedie | Gain writers: Hurdle | Gain writers: Tweedie |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 619 | 622 | 13.26 | 13.33 | 26.5% | 26.7% | 12.12 | 12.17 | 24.2% | 24.3% |
| 2 | 4% | 271 | 275 | 5.81 | 5.89 | 38.1% | 38.4% | 5.47 | 5.69 | 35.2% | 35.7% |
| 3 | 6% | 190 | 185 | 4.07 | 3.96 | 46.3% | 46.4% | 4.11 | 3.84 | 43.4% | 43.4% |
| 4 | 8% | 138 | 144 | 2.96 | 3.09 | 52.2% | 52.6% | 2.92 | 3.16 | 49.2% | 49.7% |
| 5 | 10% | 141 | 114 | 3.02 | 2.44 | 58.3% | 57.4% | 3.11 | 2.50 | 55.4% | 54.7% |

### C28 non-writers (264,372 HCPs, 2,189 NBRx, 1,892 new writers)

| Group | Cumulative HCPs | NBRx: Hurdle | NBRx: Tweedie | Lift NBRx: Hurdle | Lift NBRx: Tweedie | Gain NBRx: Hurdle | Gain NBRx: Tweedie | Lift writers: Hurdle | Lift writers: Tweedie | Gain writers: Hurdle | Gain writers: Tweedie |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 597 | 618 | 13.63 | 14.11 | 27.3% | 28.2% | 12.60 | 12.74 | 25.2% | 25.5% |
| 2 | 4% | 275 | 286 | 6.28 | 6.53 | 39.8% | 41.3% | 6.03 | 6.50 | 37.3% | 38.5% |
| 3 | 6% | 206 | 170 | 4.70 | 3.88 | 49.2% | 49.1% | 4.41 | 3.86 | 46.1% | 46.2% |
| 4 | 8% | 146 | 156 | 3.34 | 3.56 | 55.9% | 56.2% | 3.46 | 3.57 | 53.0% | 53.3% |
| 5 | 10% | 110 | 106 | 2.51 | 2.42 | 60.9% | 61.0% | 2.64 | 2.33 | 58.3% | 58.0% |

**Takeaway:** both models find future new writers very well: the top 2% of non-writers write NBRx at 13-14 times the average rate, and the top 10% capture 57-61% of non-writer NBRx. The two models swap places from group to group (for example LightGBM Tweedie is about 1 point ahead in C28 groups 1-2, Hurdle LightGBM about 1 point ahead in C27 group 5). These gaps are a few dozen NBRx out of about 2,200-2,300 and are consistent with normal month-to-month variation.

![C27 non-writers: lift and gain, Hurdle LightGBM vs LightGBM Tweedie](lift_compare_c27_non_writers.png)

![C28 non-writers: lift and gain, Hurdle LightGBM vs LightGBM Tweedie](lift_compare_c28_non_writers.png)

## 6. All HCPs (one combined ranking)

### C27 all HCPs (294,726 HCPs, 10,495 NBRx, 7,089 HCPs with NBRx)

| Group | Cumulative HCPs | NBRx: Hurdle | NBRx: Tweedie | Lift NBRx: Hurdle | Lift NBRx: Tweedie | Gain NBRx: Hurdle | Gain NBRx: Tweedie | Lift writers: Hurdle | Lift writers: Tweedie | Gain writers: Hurdle | Gain writers: Tweedie |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 5,452 | 5,518 | 25.97 | 26.29 | 51.9% | 52.6% | 20.01 | 20.26 | 40.0% | 40.5% |
| 2 | 4% | 1,653 | 1,573 | 7.87 | 7.49 | 67.7% | 67.6% | 8.84 | 8.60 | 57.7% | 57.7% |
| 3 | 6% | 852 | 824 | 4.06 | 3.93 | 75.8% | 75.4% | 5.02 | 4.82 | 67.7% | 67.3% |
| 4 | 8% | 480 | 541 | 2.29 | 2.58 | 80.4% | 80.6% | 2.94 | 3.21 | 73.6% | 73.8% |
| 5 | 10% | 369 | 345 | 1.76 | 1.64 | 83.9% | 83.9% | 2.20 | 2.11 | 78.0% | 78.0% |

### C28 all HCPs (294,726 HCPs, 11,258 NBRx, 7,355 HCPs with NBRx)

| Group | Cumulative HCPs | NBRx: Hurdle | NBRx: Tweedie | Lift NBRx: Hurdle | Lift NBRx: Tweedie | Gain NBRx: Hurdle | Gain NBRx: Tweedie | Lift writers: Hurdle | Lift writers: Tweedie | Gain writers: Hurdle | Gain writers: Tweedie |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2% | 6,148 | 6,160 | 27.30 | 27.36 | 54.6% | 54.7% | 20.73 | 20.66 | 41.5% | 41.3% |
| 2 | 4% | 1,704 | 1,692 | 7.57 | 7.51 | 69.7% | 69.7% | 8.97 | 9.03 | 59.4% | 59.4% |
| 3 | 6% | 828 | 834 | 3.68 | 3.70 | 77.1% | 77.2% | 4.77 | 4.85 | 68.9% | 69.1% |
| 4 | 8% | 550 | 547 | 2.44 | 2.43 | 82.0% | 82.0% | 3.26 | 3.17 | 75.5% | 75.4% |
| 5 | 10% | 392 | 397 | 1.74 | 1.76 | 85.5% | 85.5% | 2.24 | 2.33 | 79.9% | 80.1% |

**Takeaway:** on one combined list, the top 2% of HCPs hold more than half of all NBRx with either model, and the top 10% hold 84-86%. The curves of the two models lie on top of each other.

![C27 all HCPs: lift and gain, Hurdle LightGBM vs LightGBM Tweedie](lift_compare_c27_all_hcps.png)

![C28 all HCPs: lift and gain, Hurdle LightGBM vs LightGBM Tweedie](lift_compare_c28_all_hcps.png)

## 7. Reading the charts

* Each chart has four panels. Top row: NBRx. Bottom row: HCPs with at least one NBRx (new writers for non-writers).
* Left panels: lift by group for all 50 groups, one bar per model (see the chart legend). A lift of 1.0 is a random list.
* Right panels: cumulative gain against the share of HCPs targeted. A random list would follow the diagonal; a curve further above it is better. The small inset zooms in on the top 20% of HCPs.

## 8. Notes for interpretation

* The comparison measures **ranking quality** (who is placed at the top of the list), which drives targeting. Both models are judged on the same HCPs, the same months and the same actual NBRx.
* Single-group lift can move up and down between neighbouring groups (for example C27 existing writers, group 5: 2.66 vs 2.50); cumulative gain is the more reliable measure of how good a target list of a given size is.
* This document covers ranking only; forecast accuracy and calibration are not covered here.

## 9. Source files (this folder)

* `lift_compare_hurdle_vs_lgb_round_B_c27_c28.csv`: all 50 groups for both months, both models and all three populations, with the difference between the models.
* `lift_compare_c27_*.png`, `lift_compare_c28_*.png`: the charts above.
* `README.md`: source model runs and method.
