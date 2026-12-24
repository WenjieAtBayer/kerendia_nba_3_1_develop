# HQ email plan funnel: Group 1 vs Group 2, NBA 3.0 vs NBA 3.1 (C27, Sep 2026)

*Written:* 18 Dec 2026. Funnel view of the HQ email plan backtest: total doctors, split into Group 1 (no recommended email) and Group 2 (1 or more recommended emails). NBA 3.0 is on the left, NBA 3.1 on the right. Emailed / not emailed is not split out.

| Item | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| Source file | `15_HQ_Email_Optimization_NBA_3_0/hq_email_optimization_results_nba_3_0.md` (sections 1-2, 18 Dec 2026 rerun) | `12_Optimization_Shared/hq_email_optimization_results.md` (sections 1-2, 18 Dec 2026 rerun) |
| Job run | 601262821253265 (job 880161805935260) | 873230397126555 (job 484870218088653) |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` | LightGBM Tweedie Round B (`iteration_5_2238`) |
| Actual NBRx and existing writers | NBA 3.0 target variable | NBA 3.1 target variable |
| Existing writers in the plan (C27) | 26,953 | 26,953 |

Definitions: HCPs = doctors (BH_ID); HCPs who wrote = Kerendia NBRx > 0 in the prediction month (C27 = Sep 2026); Actual NBRx = `KERENDIA_NBRX` from the target variable. Total HCP Universe = Group 1 + Group 2.

## 0. Email budget settings (job runs)

The settings come from the job run parameters (both runs SUCCESS on 18 Dec 2026). The existing-writer total budget is not a job parameter in either job, so `03_02` uses the HQ email default from `00_settings` (`CHANNEL_RULES`).

| Setting | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| **Existing writers** | | |
| Fixed top existing writers at 1 email (`TOP_FIXED_EXISTING_WRITERS`) | 10,000 | 10,000 |
| Optimizer emails per territory, on top of the fixed top (`EW_TERR_CALL_LIMIT`) | 28 | 28 |
| Optimizer total email budget (`CALL_BUDGET`, not set, HQ email default) | 20,000 | 20,000 |
| Emails per HCP (optimizer scenarios) | 0, 1, 3 or 6 | 0, 1, 3 or 6 (`SCENARIO_CALLS` 0,1,3,6) |
| **New writers** | | |
| Selection (`NW_SELECTION`) | top_pred (top predicted NBRx per territory) | top_pred (top predicted NBRx per territory) |
| Emails per territory (`NW_TERR_CALL_LIMIT`) | 11 | 11 |
| Total email budget (`NW_CALL_BUDGET`) | 10,000 | 10,000 |
| Emails per HCP | 0 or 1 (top_pred gives 1 email to each selected HCP) | 0 or 1 (top_pred gives 1 email to each selected HCP) |

Emails in the C27 plan (from the plan outputs `nbrx_results_after_optimization_w_pred_value_only_existing_writers` and `..._only_new_writers`):

| Emails in the plan (C27) | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| Existing writers: fixed top emails | 10,000 | 10,000 |
| Existing writers: optimizer emails | 12,553 | 12,728 |
| Existing writers: optimizer HCP-territory rows with 1 / 3 / 6 emails | 4,672 / 1,929 / 349 | 8,258 / 1,094 / 198 |
| Existing writers: total emails | 22,553 | 22,728 |
| Existing writers: max optimizer emails in a territory | 28 | 28 |
| New writers: total emails | 5,060 | 5,137 |
| New writers: max emails in a territory | 11 | 11 |

Notes:
* Existing writers: the 20,000 budget is applied inside each territory bucket of the optimizer, not across buckets (3.0 behaviour kept in `03_02`). The binding limit is the 28 emails per territory.
* New writers: the 10,000 budget is not reached; the 11 per territory limit binds (467 territories). NBA 3.0 has fewer than 11 candidates in some territories, so it plans 5,060 emails vs 5,137. The counts are HCP-territory rows; the funnel below counts doctors (4,988 / 5,065), because some doctors are in 2 territories.

## 1. Existing writers

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe** | **26,953** | **4,650** | **7,576** | **26,953** | **4,650** | **7,571** |
| Group 1: Unrecommended HCPs | 10,423 | 743 | 892 | 7,966 | 476 | 547 |
| Group 2: Recommended HCPs (HQ Emails = 1,3,6) | 16,530 | 3,907 | 6,684 | 18,987 | 4,174 | 7,024 |

## 2. New writers

New-writer candidates (`04_01`, the same notebook in both jobs): doctors with no Kerendia NBRx in the 12 lookback months for whom at least one HQ email scenario predicts more than 0.01 NBRx (`NEW_WRITER_THRESHOLD`, default 0.01, not changed by either job), matched to a roster territory. The pool depends on each model's predictions, so it is smaller in NBA 3.0 (12,212 doctors) than in NBA 3.1 (36,659). The Total HCP Universe and Group 1 rows are therefore not like for like; Group 2 has about the same size in both (top 11 per territory). Recommended new writers get 1 email each.

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe** | **12,212** | **571** | **669** | **36,659** | **1,216** | **1,430** |
| Group 1: Unrecommended HCPs | 7,224 | 248 | 289 | 31,594 | 768 | 874 |
| Group 2: Recommended HCPs (HQ Emails = 1) | 4,988 | 323 | 380 | 5,065 | 448 | 556 |
