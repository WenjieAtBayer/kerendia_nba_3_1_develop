# F2F call plan funnel: Group 1 vs Group 2, NBA 3.0 vs NBA 3.1, both with the existing-writer top-pred rule (C27, Sep 2026)

*Written:* 18 Dec 2026. Funnel view of the F2F plan backtest: total doctors, split into Group 1 (no recommended call) and Group 2 (1 or more recommended calls). Both versions use the same existing-writer **top-pred** rule (`EW_SELECTION` = top_pred), so the only differences are the model and the target variable. NBA 3.0 is on the left, NBA 3.1 on the right. Called / not called is not split out. The NBA 3.0 optimizer version is in `f2f_group_funnel_nba_3_0_vs_3_1_ew_top_pred.md`.

| Item | NBA 3.0 (EW top-pred) | NBA 3.1 (EW top-pred) |
| --- | --- | --- |
| Source | Outputs `f2f_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv_ewtop/c27/` (existing writers); new writers from `lgb_tweedie_f583_best_v1_tv/c27/` | `12_Optimization_Shared/f2f_optimization_results_ew_top_pred.md` (sections 1-2) |
| Job run | 460126262404998 (job 705649357121991), tasks 03_01-03_03 only; new writers from run 584604444776833 | 463266646740026 (job 76904572586914), tasks 03_01-03_03 only; new writers from run 1065961688305288 |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` | LightGBM Tweedie Round B (`iteration_5_2238`) |
| Actual NBRx and existing writers | NBA 3.0 target variable | NBA 3.1 target variable |
| Existing writers in the plan (C27) | 26,953 | 26,953 |

Definitions: HCPs = doctors (BH_ID); HCPs who wrote = Kerendia NBRx > 0 in the prediction month (C27 = Sep 2026); Actual NBRx = `KERENDIA_NBRX` from the target variable. Total HCP Universe = Group 1 + Group 2.

## 0. Call budget settings (job runs)

The settings come from the job run parameters (runs 460126262404998 and 463266646740026, both SUCCESS on 18 Dec 2026). The existing-writer total budget is not a job parameter in either job, so `03_02` uses the F2F default from `00_settings` (`CHANNEL_RULES`). No setting differs between the two versions.

| Setting | NBA 3.0 (EW top-pred) | NBA 3.1 (EW top-pred) | Changed? |
| --- | --- | --- | --- |
| **Existing writers** | | | |
| Fixed top existing writers at 1 call (`TOP_FIXED_EXISTING_WRITERS`) | 5,000 | 5,000 | same |
| Selection outside the fixed top (`EW_SELECTION`) | top_pred: the HCPs with the highest predicted NBRx with 1 call | top_pred: the HCPs with the highest predicted NBRx with 1 call | same |
| Meaning of `EW_TERR_CALL_LIMIT` (40) | at most 40 HCPs with 1 call per territory | at most 40 HCPs with 1 call per territory | same |
| Existing-writer budget (`CALL_BUDGET`, not set, F2F default 15,000) | applied nationally, binds (top 15,000 by predicted NBRx) | applied nationally, binds (top 15,000 by predicted NBRx) | same |
| Calls per HCP outside the fixed top | 0 or 1 | 0 or 1 | same |
| **New writers** | | | |
| Selection (`NW_SELECTION`) | top_pred (top predicted NBRx per territory) | top_pred (top predicted NBRx per territory) | same |
| Calls per territory (`NW_TERR_CALL_LIMIT`) | 11 | 11 | same |
| Total call budget (`NW_CALL_BUDGET`) | 15,000 | 15,000 | same |
| Calls per HCP | 0 or 1 (top_pred gives 1 call to each selected HCP) | 0 or 1 (top_pred gives 1 call to each selected HCP) | same |

Other differences: the model and the target variable (NBA 3.0 vs NBA 3.1), and therefore the predicted NBRx used for the ranking. Scenarios, the fixed top rule, territory alignment and the backtest are the same.

Calls in the C27 plan (from the plan outputs `nbrx_results_after_optimization_w_pred_value_only_existing_writers` and `..._only_new_writers`):

| Calls in the plan (C27) | NBA 3.0 (EW top-pred) | NBA 3.1 (EW top-pred) |
| --- | --- | --- |
| Existing writers: fixed top calls | 5,000 | 5,000 |
| Existing writers: top-pred calls | 15,000 | 15,000 |
| Existing writers: top-pred HCP-territory rows with 1 / 2 calls | 15,000 / 0 | 15,000 / 0 |
| Existing writers: total calls | 20,000 | 20,000 |
| Existing writers: max top-pred calls in a territory | 40 (186 of 467 territories at 40) | 40 (178 of 467 territories at 40) |
| New writers: total calls | 5,137 | 5,137 |
| New writers: max calls in a territory | 11 | 11 |

Notes:
* Existing writers: both plans have the same number of calls; they differ only in which HCPs get them, because each model ranks the HCPs by its own predicted NBRx.
* New writers: not rerun in the top-pred runs (the new-writer rule did not change); the numbers are those of runs 584604444776833 (NBA 3.0) and 1065961688305288 (NBA 3.1). The 11 per territory limit binds. The plan has 5,137 HCP-territory rows; the funnel below counts 5,067 / 5,065 HCPs, because some HCPs are in 2 territories.

## 1. Existing writers

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe** | **26,953** | **4,650** | **7,576** | **26,953** | **4,650** | **7,571** |
| Group 1: Unrecommended HCPs | 7,436 | 268 | 322 | 7,457 | 211 | 235 |
| Group 2: Recommended HCPs (F2F Calls = 1) | 19,517 | 4,382 | 7,254 | 19,496 | 4,439 | 7,336 |

With the same rule and the same number of calls, NBA 3.1 has 57 more writers and 82 more NBRx (+1.1%) in Group 2, and leaves 87 fewer NBRx in Group 1. Split of Group 2: fixed top 4,796 HCPs / 4,664 NBRx (NBA 3.0) vs 4,774 / 4,844 (NBA 3.1); top-pred picks 14,721 / 2,590 vs 14,722 / 2,492.

## 2. New writers

The new-writer candidate pools differ between the versions (NBA 3.0: 55,063 doctors; NBA 3.1: 37,122), so the Total HCP Universe and Group 1 rows are not like for like. Group 2 has about the same size in both (top 11 per territory). Same numbers as in `f2f_group_funnel_nba_3_0_vs_3_1_ew_top_pred.md`.

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe (Predicted NBRX > 0.01)** | **55,063** | **1,070** | **1,234** | **37,122** | **1,223** | **1,438** |
| Group 1: Unrecommended HCPs | 49,996 | 766 | 884 | 32,057 | 776 | 883 |
| Group 2: Recommended HCPs (F2F Calls = 1) | 5,067 | 304 | 350 | 5,065 | 447 | 555 |
