# F2F call plan funnel: Group 1 vs Group 2, NBA 3.0 vs NBA 3.1 (C27, Sep 2026)

*Written:* 18 Dec 2026. Funnel view of the F2F plan backtest: total doctors, split into Group 1 (no recommended call) and Group 2 (1 or more recommended calls). NBA 3.0 is on the left, NBA 3.1 on the right. Called / not called is not split out.

| Item | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| Source file | `13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md` (sections 1-2, 18 Dec 2026 rerun) | `12_Optimization_Shared/f2f_optimization_results.md` (sections 1-2, 18 Dec 2026 rerun) |
| Job run | 584604444776833 (job 705649357121991) | 1065961688305288 (job 76904572586914) |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` | LightGBM Tweedie Round B (`iteration_5_2238`) |
| Actual NBRx and existing writers | NBA 3.0 target variable | NBA 3.1 target variable |
| Existing writers in the plan (C27) | 26,953 | 26,953 |

Same rules for both versions: fixed top 5,000 existing writers at 1 call, up to 40 optimizer calls per territory for the other existing writers; new writers = top 11 per territory by predicted NBRx, 1 call each.

Definitions: HCPs = doctors (BH_ID); HCPs who wrote = Kerendia NBRx > 0 in the prediction month (C27 = Sep 2026); Actual NBRx = `KERENDIA_NBRX` from the target variable. Total HCP Universe = Group 1 + Group 2.

## 0. Call budget settings (job runs)

The settings come from the job run parameters (runs 584604444776833 and 1065961688305288, both SUCCESS on 18 Dec 2026). The existing-writer total budget is not a job parameter in either job, so `03_02` uses the F2F default from `00_settings`.

| Setting | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| **Existing writers** | | |
| Fixed top existing writers at 1 call (`TOP_FIXED_EXISTING_WRITERS`) | 5,000 | 5,000 |
| Optimizer calls per territory, on top of the fixed top (`EW_TERR_CALL_LIMIT`) | 40 | 40 |
| Optimizer total call budget (`CALL_BUDGET`, not set, F2F default) | 15,000 | 15,000 |
| Calls per HCP (optimizer scenarios) | 0, 1 or 2 | 0, 1 or 2 |
| **New writers** | | |
| Selection (`NW_SELECTION`) | top_pred (top predicted NBRx per territory) | top_pred (top predicted NBRx per territory) |
| Calls per territory (`NW_TERR_CALL_LIMIT`) | 11 | 11 |
| Total call budget (`NW_CALL_BUDGET`) | 5,000 | 5,000 |
| Calls per HCP | 1 | 1 |

Calls in the C27 plan (from the plan outputs `nbrx_results_after_optimization_w_pred_value_only_existing_writers` and `..._only_new_writers`):

| Calls in the plan (C27) | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| Existing writers: fixed top calls | 5,000 | 5,000 |
| Existing writers: optimizer calls | 18,502 | 16,932 |
| Existing writers: optimizer HCP-territory rows with 1 / 2 calls | 6,012 / 6,245 | 5,390 / 5,771 |
| Existing writers: total calls | 23,502 | 21,932 |
| Existing writers: max optimizer calls in a territory | 40 | 40 |
| New writers: total calls | 5,137 | 5,137 |
| New writers: max calls in a territory | 11 | 11 |

Notes:
* Existing writers: the 15,000 budget is applied inside each territory bucket of the optimizer, not across buckets (3.0 behaviour kept in `03_02`). The binding limit is therefore the 40 calls per territory, and the optimizer uses more than 15,000 calls in total.
* New writers: the 15,000 budget is not reached. The 11 per territory limit binds (467 territories). The plan has 5,137 HCP-territory rows. The funnel below counts 5,067 / 5,065 HCPs, because some HCPs are in 2 territories.

## 1. Existing writers

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe** | **26,953** | **4,650** | **7,576** | **26,953** | **4,650** | **7,571** |
| Group 1: Unrecommended HCPs | 10,115 | 616 | 714 | 11,174 | 1,239 | 1,529 |
| Group 2: Recommended HCPs (F2F Calls = 1,2) | 16,838 | 4,034 | 6,862 | 15,779 | 3,411 | 6,042 |

## 2. New writers

The new-writer candidate pools differ between the versions (NBA 3.0: 55,063 doctors; NBA 3.1: 37,122), so the Total HCP Universe and Group 1 rows are not like for like. Group 2 has about the same size in both (top 11 per territory).

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe (Predicted NBRX > 0.01)** | **55,063** | **1,070** | **1,234** | **37,122** | **1,223** | **1,438** |
| Group 1: Unrecommended HCPs | 49,996 | 766 | 884 | 32,057 | 776 | 883 |
| Group 2: Recommended HCPs (F2F Calls = 1,2) | 5,067 | 304 | 350 | 5,065 | 447 | 555 |
