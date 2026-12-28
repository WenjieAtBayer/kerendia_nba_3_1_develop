# NBA 3.1 vs NBA 3.0: Backtesting Results (C27 and C28)

## 1. Summary

* NBA 3.1 ranks HCPs better than NBA 3.0 in both backtest months (C27 and C28), for every list size tested and for every HCP group.
* **Non-writers (new-writer acquisition): the gain is large and statistically clear.** NBA 3.1's top 5,000 non-writers wrote **31-37% more NBRx** and produced **22-29% more new writers** than NBA 3.0's top 5,000. All 16 non-writer comparisons are outside the statistical noise range.
* **Existing writers: NBA 3.1 is consistently ahead, by a smaller margin.** NBA 3.1's top 5,000 existing writers captured **2-3 percentage points more** of the group's NBRx (C27: 63.1% vs 60.6%; C28: 63.1% vs 61.0%). These gaps are mostly within the noise range, so performance on existing writers should be described as at least on par, with a small edge.
* **All HCPs together:** NBA 3.1's top 10,000 HCPs captured **67-68% of all NBRx** vs 65-66% for NBA 3.0.
* The results are very similar in C27 and C28, so the improvement is stable from month to month.

## 2. How the comparison was done

| Item | Detail |
| --- | --- |
| Models compared | NBA 3.1 HCP model vs the previous NBA 3.0 HCP model (scored with its own NBA 3.0 feature data) |
| Backtest months | C27 and C28 (neither model was trained on these months) |
| HCPs compared | Only HCPs present in both the NBA 3.1 HCP universe and the NBA 3.0 data: **217,618 HCPs in C27, 218,498 in C28** |
| Outcome | Actual Kerendia NBRx in the month (same actuals for both models) |
| Groups | Existing writers (wrote Kerendia before), non-writers (never wrote Kerendia before), all HCPs. The same existing-writer flag is used for both models. |
| Method | Each model ranks HCPs from highest to lowest predicted NBRx. We then count the actual NBRx, and the number of HCPs who wrote at least one NBRx, inside the top 5k, 10k, 15k and 20k HCPs (also 25k and 50k for all HCPs). |
| Statistical noise range | About 2 standard deviations of the captured value. A difference larger than this is unlikely to be chance. |

Number of HCPs and actual outcomes in the compared population:

| Month | Group | HCPs | Actual NBRx | HCPs with NBRx |
| --- | --- | --- | --- | --- |
| C27 | Existing writers | 29,471 | 8,162 | 5,031 |
| C27 | Non-writers | 188,147 | 1,878 | 1,636 (new writers) |
| C27 | All HCPs | 217,618 | 10,040 | 6,667 |
| C28 | Existing writers | 30,328 | 9,067 | 5,462 |
| C28 | Non-writers | 188,170 | 1,882 | 1,628 (new writers) |
| C28 | All HCPs | 218,498 | 10,949 | 7,090 |

## 3. Non-writers: new-writer acquisition

NBRx captured in the top K non-writers (share of all non-writer NBRx in brackets):

| Month | Top K | NBA 3.1 | NBA 3.0 | Difference | Noise range | Clear difference? |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | 5,000 | 592 (31.5%) | 432 (23.0%) | +160 | ±61 | Yes |
| C27 | 10,000 | 846 (45.0%) | 633 (33.7%) | +213 | ±72 | Yes |
| C27 | 15,000 | 1,020 (54.3%) | 768 (40.9%) | +252 | ±79 | Yes |
| C27 | 20,000 | 1,149 (61.2%) | 882 (47.0%) | +267 | ±83 | Yes |
| C28 | 5,000 | 585 (31.1%) | 445 (23.6%) | +140 | ±63 | Yes |
| C28 | 10,000 | 863 (45.9%) | 654 (34.8%) | +209 | ±77 | Yes |
| C28 | 15,000 | 1,027 (54.6%) | 788 (41.9%) | +239 | ±83 | Yes |
| C28 | 20,000 | 1,167 (62.0%) | 917 (48.7%) | +250 | ±88 | Yes |

New writers found in the top K non-writers:

| Month | Top K | NBA 3.1 | NBA 3.0 | Difference | Noise range | Clear difference? |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | 5,000 | 476 (29.1%) | 368 (22.5%) | +108 | ±44 | Yes |
| C27 | 10,000 | 694 (42.4%) | 541 (33.1%) | +153 | ±53 | Yes |
| C27 | 15,000 | 842 (51.5%) | 658 (40.2%) | +184 | ±58 | Yes |
| C27 | 20,000 | 956 (58.4%) | 755 (46.1%) | +201 | ±62 | Yes |
| C28 | 5,000 | 456 (28.0%) | 373 (22.9%) | +83 | ±43 | Yes |
| C28 | 10,000 | 693 (42.6%) | 546 (33.5%) | +147 | ±53 | Yes |
| C28 | 15,000 | 833 (51.2%) | 663 (40.7%) | +170 | ±58 | Yes |
| C28 | 20,000 | 958 (58.8%) | 775 (47.6%) | +183 | ±62 | Yes |

**Takeaway:** a 5,000-HCP non-writer list from NBA 3.1 is about 12 times better than a random list (lift 11.7-11.9), compared with about 9 times for NBA 3.0 (lift 8.7-8.9).

## 4. Existing writers

NBRx captured in the top K existing writers (share of all existing-writer NBRx in brackets):

| Month | Top K | NBA 3.1 | NBA 3.0 | Difference | Noise range | Clear difference? |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | 5,000 | 5,151 (63.1%) | 4,946 (60.6%) | +205 | ±262 | Within noise |
| C27 | 10,000 | 6,736 (82.5%) | 6,505 (79.7%) | +231 | ±283 | Within noise |
| C27 | 15,000 | 7,538 (92.4%) | 7,309 (89.5%) | +229 | ±291 | Within noise |
| C27 | 20,000 | 7,943 (97.3%) | 7,804 (95.6%) | +139 | ±295 | Within noise |
| C28 | 5,000 | 5,723 (63.1%) | 5,530 (61.0%) | +193 | ±288 | Within noise |
| C28 | 10,000 | 7,462 (82.3%) | 7,245 (79.9%) | +217 | ±307 | Within noise |
| C28 | 15,000 | 8,279 (91.3%) | 8,104 (89.4%) | +175 | ±315 | Within noise |
| C28 | 20,000 | 8,754 (96.5%) | 8,663 (95.5%) | +91 | ±318 | Within noise |

Existing writers who wrote at least one NBRx, found in the top K:

| Month | Top K | NBA 3.1 | NBA 3.0 | Difference | Noise range | Clear difference? |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | 5,000 | 2,596 (51.6%) | 2,508 (49.9%) | +88 | ±102 | Within noise |
| C27 | 10,000 | 3,799 (75.5%) | 3,682 (73.2%) | +117 | ±123 | Within noise |
| C27 | 15,000 | 4,466 (88.8%) | 4,331 (86.1%) | +135 | ±134 | Yes (borderline) |
| C27 | 20,000 | 4,821 (95.8%) | 4,719 (93.8%) | +102 | ±139 | Within noise |
| C28 | 5,000 | 2,739 (50.1%) | 2,675 (49.0%) | +64 | ±105 | Within noise |
| C28 | 10,000 | 4,064 (74.4%) | 3,943 (72.2%) | +121 | ±127 | Within noise |
| C28 | 15,000 | 4,762 (87.2%) | 4,640 (85.0%) | +122 | ±138 | Within noise |
| C28 | 20,000 | 5,176 (94.8%) | 5,116 (93.7%) | +60 | ±144 | Within noise |

**Takeaway:** NBA 3.1 is ahead in all 16 existing-writer comparisons, but the gaps are mostly within the noise range. Both models already concentrate most existing-writer NBRx in the top 10,000 HCPs (80-83%).

## 5. All HCPs (one combined list)

NBRx captured in the top K HCPs (share of all NBRx in brackets):

| Month | Top K | NBA 3.1 | NBA 3.0 | Difference | Noise range | Clear difference? |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | 5,000 | 5,155 (51.3%) | 4,947 (49.3%) | +208 | ±262 | Within noise |
| C27 | 10,000 | 6,761 (67.3%) | 6,485 (64.6%) | +276 | ±283 | Within noise |
| C27 | 15,000 | 7,589 (75.6%) | 7,348 (73.2%) | +241 | ±292 | Within noise |
| C27 | 20,000 | 8,135 (81.0%) | 7,865 (78.3%) | +270 | ±297 | Within noise |
| C27 | 25,000 | 8,549 (85.1%) | 8,245 (82.1%) | +304 | ±301 | Yes (borderline) |
| C27 | 50,000 | 9,367 (93.3%) | 9,098 (90.6%) | +269 | ±308 | Within noise |
| C28 | 5,000 | 5,743 (52.5%) | 5,533 (50.5%) | +210 | ±288 | Within noise |
| C28 | 10,000 | 7,487 (68.4%) | 7,255 (66.3%) | +232 | ±308 | Within noise |
| C28 | 15,000 | 8,386 (76.6%) | 8,160 (74.5%) | +226 | ±316 | Within noise |
| C28 | 20,000 | 8,930 (81.6%) | 8,728 (79.7%) | +202 | ±321 | Within noise |
| C28 | 25,000 | 9,337 (85.3%) | 9,144 (83.5%) | +193 | ±325 | Within noise |
| C28 | 50,000 | 10,271 (93.8%) | 10,018 (91.5%) | +253 | ±333 | Within noise |

HCPs with at least one NBRx found in the top K HCPs:

| Month | Top K | NBA 3.1 | NBA 3.0 | Difference | Noise range | Clear difference? |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | 5,000 | 2,600 (39.0%) | 2,509 (37.6%) | +91 | ±102 | Within noise |
| C27 | 10,000 | 3,812 (57.2%) | 3,671 (55.1%) | +141 | ±123 | Yes |
| C27 | 15,000 | 4,505 (67.6%) | 4,364 (65.5%) | +141 | ±134 | Yes |
| C27 | 20,000 | 4,962 (74.4%) | 4,774 (71.6%) | +188 | ±141 | Yes |
| C27 | 25,000 | 5,307 (79.6%) | 5,095 (76.4%) | +212 | ±146 | Yes |
| C27 | 50,000 | 6,035 (90.5%) | 5,830 (87.4%) | +205 | ±155 | Yes |
| C28 | 5,000 | 2,743 (38.7%) | 2,676 (37.7%) | +67 | ±105 | Within noise |
| C28 | 10,000 | 4,072 (57.4%) | 3,947 (55.7%) | +125 | ±128 | Within noise |
| C28 | 15,000 | 4,806 (67.8%) | 4,679 (66.0%) | +127 | ±139 | Within noise |
| C28 | 20,000 | 5,294 (74.7%) | 5,153 (72.7%) | +141 | ±146 | Within noise |
| C28 | 25,000 | 5,631 (79.4%) | 5,513 (77.8%) | +118 | ±150 | Within noise |
| C28 | 50,000 | 6,451 (91.0%) | 6,262 (88.3%) | +189 | ±161 | Yes |

**Takeaway:** on a single combined list, existing writers dominate the top ranks for both models, so the overall gain is smaller (2-3 percentage points of NBRx). Most of NBA 3.1's extra value comes from finding more new writers.

## 6. Cumulative gain (share captured by the top 10% and top 20% of HCPs)

Ranking split into 40 equal groups of 2.5% of HCPs each; values are the cumulative share of NBRx (or of HCPs with NBRx) captured.

| Month | Group | NBRx, top 10%: NBA 3.1 / NBA 3.0 | NBRx, top 20%: NBA 3.1 / NBA 3.0 | HCPs with NBRx, top 20%: NBA 3.1 / NBA 3.0 |
| --- | --- | --- | --- | --- |
| C27 | All HCPs | 82.6% / 79.9% | 92.0% / 88.9% | 88.7% / 85.2% |
| C27 | Existing writers | 49.0% / 46.9% | 67.6% / 64.8% | 57.1% / 55.0% |
| C27 | Non-writers | **59.8% / 44.9%** | **76.5% / 65.3%** | **74.2% / 64.6%** |
| C28 | All HCPs | 83.1% / 81.1% | 92.7% / 90.2% | 89.4% / 86.5% |
| C28 | Existing writers | 50.3% / 48.2% | 68.7% / 66.3% | 56.7% / 55.1% |
| C28 | Non-writers | **60.8% / 47.6%** | **77.5% / 64.0%** | **75.1% / 63.0%** |

Lift and gain charts for each month and group: `lift_gain_40_c27_*.png` and `lift_gain_40_c28_*.png` in this folder.

## 7. Notes for interpretation

* The comparison is about **ranking quality** (who is placed at the top of the list), which is what drives targeting. Both models are judged on the same HCPs, the same months and the same actual NBRx.
* NBA 3.0's predicted NBRx totals are lower than actual NBRx (about 55-62% of the actual total for all HCPs), while NBA 3.1's totals are close to actual (94-98%). This does not affect the ranking comparison above, but NBA 3.0's predicted volumes should not be read as monthly NBRx forecasts here.
* About 26% of the NBA 3.1 HCP universe of 294,726 HCPs (77,108 in C27, 76,228 in C28) is not in the NBA 3.0 data and is therefore not part of this comparison.

## 8. Source files (this folder)

* `backtest_topk_nba31_vs_nba30_c27_c28.csv`: all top-K results above, side by side.
* `lift_gain_40_nba31_vs_nba30_c27_c28.csv`: 40-group lift and gain tables.
* `overlap_summary.csv`: HCP counts, actual NBRx and forecast totals per month and group.
* Notebooks `01_overlap_and_nba30_predictions`, `02_topk_backtest_nba31_vs_nba30`, `03_lift_gain_40_nba31_vs_nba30`.
