# Kerendia NBA 3.1: Backtesting Results, Baseline 2,000 vs 1,800 vs 2,200

_11 Dec 2026. Part 2 of 3. Part 1: [Methodology](01_methodology_summary.md). Part 3: [Feature composition and incremental features](03_feature_composition_and_incremental_features.md)._

## TL;DR
* We trained all three feature lists with identical model settings on months c1-c24 and tested them on two unseen months, c27 and c28.
* **NBRx capture is statistically the same for all three lists**, for existing writers and non-writers, at every K and in both months. No difference is larger than normal count noise. The "best" list changes from K to K and from month to month.
* For example, the top 20,000 non-writers ranked by the 2,200 model wrote 1,199 NBRx in c27 (51.4% of all non-writer NBRx), against 1,186 (50.8%) for both the baseline and the 1,800 list.
* Overall model fit (Poisson deviance) for all HCPs differs only in the fourth decimal.
* Between the two combos, 2,200 forecasts total NBRx closer to the actual than 1,800 in 5 of 6 month-and-group cells.
* **Bottom line: we go with the 2,200-feature list.** Every feature sub-category is well represented (at least 5% of its features selected), and its NBRx capture is comparable to the baseline and to the 1,800 list.

## How the test works
* For each backtest month, existing Kerendia writers and non-writers are ranked **separately** by the model's forecast.
* For the top K HCPs (K = 5,000, 10,000, 15,000, 20,000) we count:
  * **NBRx found:** the Kerendia NBRx those HCPs actually wrote
  * **HCPs with NBRx:** how many of them wrote at least one NBRx. For non-writers, these are the new writers found.
* Percentages in brackets are the share of the group's total that month.
* **Noise band:** monthly counts naturally vary by about 2 x the square root of the count. A difference smaller than that cannot be told apart from chance.

## Backtest month c27

**Existing writers** (29,471 HCPs; 8,162 NBRx; 5,031 HCPs with NBRx)

| Top K | NBRx found: Baseline 2,000 | NBRx found: 1,800 | NBRx found: 2,200 | HCPs with NBRx: Baseline 2,000 | HCPs with NBRx: 1,800 | HCPs with NBRx: 2,200 |
| --- | --- | --- | --- | --- | --- | --- |
| 5,000 | 5,135 (62.9%) | 5,157 (63.2%) | 5,140 (63.0%) | 2,593 (51.5%) | 2,604 (51.8%) | 2,597 (51.6%) |
| 10,000 | 6,732 (82.5%) | 6,759 (82.8%) | 6,758 (82.8%) | 3,792 (75.4%) | 3,819 (75.9%) | 3,815 (75.8%) |
| 15,000 | 7,538 (92.4%) | 7,534 (92.3%) | 7,528 (92.2%) | 4,466 (88.8%) | 4,460 (88.7%) | 4,450 (88.5%) |
| 20,000 | 7,946 (97.4%) | 7,935 (97.2%) | 7,939 (97.3%) | 4,828 (96.0%) | 4,816 (95.7%) | 4,821 (95.8%) |

**Non-writers** (265,255 HCPs; 2,333 NBRx; 2,058 new writers)

| Top K | NBRx found: Baseline 2,000 | NBRx found: 1,800 | NBRx found: 2,200 | New writers found: Baseline 2,000 | New writers found: 1,800 | New writers found: 2,200 |
| --- | --- | --- | --- | --- | --- | --- |
| 5,000 | 608 (26.1%) | 583 (25.0%) | 602 (25.8%) | 489 (23.8%) | 472 (22.9%) | 485 (23.6%) |
| 10,000 | 867 (37.2%) | 870 (37.3%) | 873 (37.4%) | 709 (34.5%) | 712 (34.6%) | 712 (34.6%) |
| 15,000 | 1,047 (44.9%) | 1,051 (45.0%) | 1,042 (44.7%) | 863 (41.9%) | 867 (42.1%) | 862 (41.9%) |
| 20,000 | 1,186 (50.8%) | 1,186 (50.8%) | 1,199 (51.4%) | 987 (48.0%) | 986 (47.9%) | 993 (48.3%) |

## Backtest month c28

**Existing writers** (30,354 HCPs; 9,069 NBRx; 5,463 HCPs with NBRx)

| Top K | NBRx found: Baseline 2,000 | NBRx found: 1,800 | NBRx found: 2,200 | HCPs with NBRx: Baseline 2,000 | HCPs with NBRx: 1,800 | HCPs with NBRx: 2,200 |
| --- | --- | --- | --- | --- | --- | --- |
| 5,000 | 5,764 (63.6%) | 5,773 (63.7%) | 5,773 (63.7%) | 2,770 (50.7%) | 2,755 (50.4%) | 2,758 (50.5%) |
| 10,000 | 7,434 (82.0%) | 7,439 (82.0%) | 7,440 (82.0%) | 4,050 (74.1%) | 4,053 (74.2%) | 4,053 (74.2%) |
| 15,000 | 8,289 (91.4%) | 8,299 (91.5%) | 8,288 (91.4%) | 4,764 (87.2%) | 4,776 (87.4%) | 4,761 (87.1%) |
| 20,000 | 8,763 (96.6%) | 8,769 (96.7%) | 8,747 (96.4%) | 5,186 (94.9%) | 5,191 (95.0%) | 5,172 (94.7%) |

**Non-writers** (264,372 HCPs; 2,189 NBRx; 1,892 new writers)

| Top K | NBRx found: Baseline 2,000 | NBRx found: 1,800 | NBRx found: 2,200 | New writers found: Baseline 2,000 | New writers found: 1,800 | New writers found: 2,200 |
| --- | --- | --- | --- | --- | --- | --- |
| 5,000 | 574 (26.2%) | 566 (25.9%) | 582 (26.6%) | 457 (24.2%) | 449 (23.7%) | 458 (24.2%) |
| 10,000 | 852 (38.9%) | 872 (39.8%) | 855 (39.1%) | 690 (36.5%) | 698 (36.9%) | 688 (36.4%) |
| 15,000 | 1,065 (48.7%) | 1,041 (47.6%) | 1,060 (48.4%) | 863 (45.6%) | 846 (44.7%) | 862 (45.6%) |
| 20,000 | 1,194 (54.5%) | 1,185 (54.1%) | 1,193 (54.5%) | 976 (51.6%) | 969 (51.2%) | 979 (51.7%) |

## Are the differences real?
No. In all 32 cells above (2 months x 2 groups x 2 measures x 4 K values), the largest gap between any two lists is well inside the noise band.

| Group | Largest gap between lists (NBRx found) | Noise band (approx.) |
| --- | --- | --- |
| Existing writers | 27 NBRx (c27, top 10,000) | 143 to 187 NBRx |
| Non-writers | 25 NBRx (c27, top 5,000) | 48 to 69 NBRx |

The same holds in the detailed analysis, which also covers the top 1,000 and 2,500 HCPs. Across all 48 cells there (2 months x 2 groups x 2 measures x 6 K values), no difference between any pair of lists exceeds the noise band.

## Model fit and calibration
**Poisson deviance** measures how well each model's forecasts fit what actually happened; lower is better. **Forecast / actual** is the forecast total NBRx divided by the actual total; 1.00 is perfect.

| Month | Group | Deviance: Baseline 2,000 | Deviance: 1,800 | Deviance: 2,200 | Forecast / actual: Baseline 2,000 | Forecast / actual: 1,800 | Forecast / actual: 2,200 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| c27 | All HCPs | 0.12646 | 0.12625 | 0.12598 | 1.023 | 0.945 | 0.965 |
| c27 | Existing writers | 0.64258 | 0.64088 | 0.63873 | 1.083 | 0.993 | 1.013 |
| c27 | Non-writers | 0.06912 | 0.06908 | 0.06901 | 0.810 | 0.778 | 0.794 |
| c28 | All HCPs | 0.12629 | 0.12660 | 0.12631 | 0.981 | 0.890 | 0.925 |
| c28 | Existing writers | 0.65923 | 0.66060 | 0.65911 | 1.009 | 0.908 | 0.945 |
| c28 | Non-writers | 0.06510 | 0.06529 | 0.06514 | 0.864 | 0.817 | 0.843 |

* **Deviance:** 2,200 is lowest in c27 for every group. In c28 the baseline and 2,200 are almost tied and 1,800 is slightly higher. All differences are small: at most 0.0005 for all HCPs and 0.0039 for existing writers (c27).
* **Calibration:** the two combos forecast lower totals than the baseline. 2,200 always forecasts more than 1,800, and is closer to 1.00 than 1,800 in 5 of 6 cells. The exception is c27 existing writers, where 1,800 is at 0.993 and 2,200 at 1.013.
* **Ranking is what drives targeting.** Rankings are the same across lists, so calibration is a secondary point. Forecast totals can be rescaled if absolute volumes are needed.

## Bottom line
**We go with the 2,200-feature list.** Every feature sub-category is well represented (at least 5% of its features selected), and its NBRx capture is comparable to the baseline and to the 1,800 list.
* It finds the same NBRx and new writers as the baseline and the 1,800 list in both unseen months.
* It gives the business levers (market access, promotion, Veeva Link) much more room in the model at no measurable cost. See [Part 3](03_feature_composition_and_incremental_features.md).
* Its forecast totals are closer to actual than the 1,800 list.

## Sources
* `11_HCP_Level_Model/Iteration_4_feature_combinations/feature_combinations_analysis_c27_c28.md` (Analysis 2, with all six K values)
* Per-list `top_k_c25_c28.csv` and `analysis2_backtest_c27_c28_calibration_deviance.csv` in `combined_2026_12_10_step2_full/modelling/feature_combinations/`
