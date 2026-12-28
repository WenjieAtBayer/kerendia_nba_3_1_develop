# F2F call plan funnel: Group 1 vs Group 2, NBA 3.0 vs NBA 3.1 with the existing-writer top-pred rule (C27, Sep 2026)

*Written:* 18 Dec 2026. Funnel view of the F2F plan backtest: total doctors, split into Group 1 (no recommended call) and Group 2 (1 or more recommended calls). NBA 3.0 (optimizer) is on the left; NBA 3.1 with the new existing-writer **top-pred** rule (`EW_SELECTION` = top_pred) is on the right. Called / not called is not split out.

| Item | NBA 3.0 | NBA 3.1 (EW top-pred) |
| --- | --- | --- |
| Source file | `13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md` (sections 1-2, 18 Dec 2026 rerun) | `12_Optimization_Shared/f2f_optimization_results_ew_top_pred.md` (sections 1-2) |
| Job run | 584604444776833 (job 705649357121991) | 463266646740026 (job 76904572586914), tasks 03_01-03_03 only; new writers from run 1065961688305288 |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` | LightGBM Tweedie Round B (`iteration_5_2238`) |
| Actual NBRx and existing writers | NBA 3.0 target variable | NBA 3.1 target variable |
| Existing writers in the plan (C27) | 26,953 | 26,953 |

Definitions: HCPs = doctors (BH_ID); HCPs who wrote = Kerendia NBRx > 0 in the prediction month (C27 = Sep 2026); Actual NBRx = `KERENDIA_NBRX` from the target variable. Total HCP Universe = Group 1 + Group 2.

## 0. Call budget settings (job runs)

The settings come from the job run parameters (runs 584604444776833 and 463266646740026, both SUCCESS on 18 Dec 2026). The existing-writer total budget is not a job parameter in either job, so `03_02` uses the F2F default from `00_settings` (`CHANNEL_RULES`). Rows marked **Changed** differ between NBA 3.0 and NBA 3.1.

| Setting | NBA 3.0 | NBA 3.1 (EW top-pred) | Changed? |
| --- | --- | --- | --- |
| **Existing writers** | | | |
| Fixed top existing writers at 1 call (`TOP_FIXED_EXISTING_WRITERS`) | 5,000 | 5,000 | same |
| **Selection outside the fixed top (`EW_SELECTION`)** | **optimizer: maximise predicted NBRx over 0 / 1 / 2 calls** | **top_pred: the HCPs with the highest predicted NBRx with 1 call** | **Changed** |
| **Meaning of `EW_TERR_CALL_LIMIT` (40)** | **at most 40 optimizer calls per territory** | **at most 40 HCPs with 1 call per territory** | **Changed** |
| **Existing-writer budget (`CALL_BUDGET`, not set, F2F default 15,000)** | **applied inside each territory bucket, does not bind** | **applied nationally, binds (top 15,000 by predicted NBRx)** | **Changed** |
| **Calls per HCP outside the fixed top** | **0, 1 or 2** | **0 or 1** | **Changed** |
| **New writers** | | | |
| Selection (`NW_SELECTION`) | top_pred (top predicted NBRx per territory) | top_pred (top predicted NBRx per territory) | same |
| Calls per territory (`NW_TERR_CALL_LIMIT`) | 11 | 11 | same |
| Total call budget (`NW_CALL_BUDGET`) | 15,000 | 15,000 | same |
| Calls per HCP | 0 or 1 (top_pred gives 1 call to each selected HCP) | 0 or 1 (top_pred gives 1 call to each selected HCP) | same |

Other differences: the model and the target variable (NBA 3.0 vs NBA 3.1). Scenarios, the fixed top rule, territory alignment and the backtest are the same.

Calls in the C27 plan (from the plan outputs `nbrx_results_after_optimization_w_pred_value_only_existing_writers` and `..._only_new_writers`):

| Calls in the plan (C27) | NBA 3.0 | NBA 3.1 (EW top-pred) |
| --- | --- | --- |
| Existing writers: fixed top calls | 5,000 | 5,000 |
| **Existing writers: optimizer / top-pred calls** | **18,502** | **15,000** |
| **Existing writers: optimizer / top-pred HCP-territory rows with 1 / 2 calls** | **6,012 / 6,245** | **15,000 / 0** |
| **Existing writers: total calls** | **23,502** | **20,000** |
| Existing writers: max optimizer / top-pred calls in a territory | 40 (448 of 467 territories at 40) | 40 (178 of 467 territories at 40) |
| New writers: total calls | 5,137 | 5,137 |
| New writers: max calls in a territory | 11 | 11 |

Notes:
* Existing writers: in NBA 3.0 the 15,000 budget is applied inside each territory bucket, so the 40 per territory limit binds and the optimizer uses 18,502 calls. In NBA 3.1 top-pred the 15,000 budget is applied nationally and binds: 40 per territory would give about 16,500 calls, so the HCPs with the lowest predicted NBRx are dropped. NBA 3.1 uses 3,502 fewer calls but reaches 2,658 more doctors (1 call each instead of 2 calls for some).
* New writers: not rerun in the top-pred run (the new-writer rule did not change); the numbers are those of run 1065961688305288. The 15,000 budget is not reached; the 11 per territory limit binds (467 territories). The plan has 5,137 HCP-territory rows; the funnel below counts 5,067 / 5,065 HCPs, because some HCPs are in 2 territories.

## 1. Existing writers

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe** | **26,953** | **4,650** | **7,576** | **26,953** | **4,650** | **7,571** |
| Group 1: Unrecommended HCPs | 10,115 | 616 | 714 | 7,457 | 211 | 235 |
| Group 2: Recommended HCPs (F2F Calls = 1,2 in NBA 3.0; 1 in NBA 3.1) | 16,838 | 4,034 | 6,862 | 19,496 | 4,439 | 7,336 |

## 2. New writers

The new-writer candidate pools differ between the versions (NBA 3.0: 55,063 doctors; NBA 3.1: 37,122), so the Total HCP Universe and Group 1 rows are not like for like. Group 2 has about the same size in both (top 11 per territory).

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe (Predicted NBRX > 0.01)** | **55,063** | **1,070** | **1,234** | **37,122** | **1,223** | **1,438** |
| Group 1: Unrecommended HCPs | 49,996 | 766 | 884 | 32,057 | 776 | 883 |
| Group 2: Recommended HCPs (F2F Calls = 1) | 5,067 | 304 | 350 | 5,065 | 447 | 555 |
