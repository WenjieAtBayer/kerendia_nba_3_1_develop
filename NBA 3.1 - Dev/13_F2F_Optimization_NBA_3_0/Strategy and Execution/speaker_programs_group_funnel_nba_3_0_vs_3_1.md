# Speaker program plan funnel: Group 1 vs Group 2, NBA 3.0 vs NBA 3.1 (C27, Sep 2026)

*Written:* 18 Dec 2026. Funnel view of the speaker program plan backtest: total doctors, split into Group 1 (no recommended invitation) and Group 2 (recommended invitation). NBA 3.0 is on the left, NBA 3.1 on the right. Attended / not attended is not split out.

| Item | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| Source file | `14_Speaker_Programs_Optimization_NBA_3_0/speaker_programs_optimization_results_nba_3_0.md` (sections 1-2, 18 Dec 2026 rerun) | `12_Optimization_Shared/speaker_programs_optimization_results.md` (sections 1-2, 18 Dec 2026 rerun) |
| Job run | 383901451022715 (job 576894356004848) | 1018381227174448 (job 995194408809754) |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` | LightGBM Tweedie Round B (`iteration_5_2238`) |
| Actual NBRx and existing writers | NBA 3.0 target variable | NBA 3.1 target variable |
| Existing writers in the plan (C27) | 26,953 | 26,953 |

Definitions: HCPs = doctors (BH_ID); HCPs who wrote = Kerendia NBRx > 0 in the prediction month (C27 = Sep 2026); Actual NBRx = `KERENDIA_NBRX` from the target variable. Total HCP Universe = Group 1 + Group 2.

## 0. Budget settings (job runs)

The settings come from the job run parameters (both runs SUCCESS on 18 Dec 2026). Territory limits and budgets are left empty in both jobs, so the speaker default from `00_settings` (`CHANNEL_RULES`) applies: one national budget of 20% of the optimizer doctors, no territory limit.

| Setting | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| **Existing writers** | | |
| Fixed top existing writers at 1 invitation (`TOP_FIXED_EXISTING_WRITERS`) | 10,000 | 10,000 |
| Optimizer budget for the other existing writers | national, 20% of the optimizer doctors | national, 20% of the optimizer doctors |
| Territory limit (`EW_TERR_CALL_LIMIT`) | none (empty) | none (not a job parameter) |
| Invitations per HCP | 0 or 1 | 0 or 1 (`SCENARIO_CALLS` 0,1) |
| **New writers** | | |
| Selection (`NW_SELECTION`) | optimizer | optimizer |
| Budget | national, 20% of the new-writer candidates | national, 20% of the new-writer candidates |
| Territory limit (`NW_TERR_CALL_LIMIT`) | none (empty) | none (not a job parameter) |
| Invitations per HCP | 0 or 1 | 0 or 1 (`SCENARIO_CALLS` 0,1) |

Invitations in the C27 plan (from the plan outputs `nbrx_results_after_optimization_w_pred_value_only_existing_writers` and `..._only_new_writers`):

| Invitations in the plan (C27) | NBA 3.0 | NBA 3.1 |
| --- | --- | --- |
| Existing writers: fixed top invitations | 10,000 | 10,000 |
| Existing writers: optimizer invitations | 3,466 (20% of 17,331) | 3,474 (20% of 17,374) |
| Existing writers: total invitations | 13,466 | 13,474 |
| Existing writers: max optimizer invitations in a territory | 26 | 22 |
| New writers: total invitations | 3,294 (20% of 16,474) | 13,252 (20% of 66,264) |
| New writers: max invitations in a territory | 34 | 82 |

The optimizer counts are HCP-territory rows; the funnel below counts doctors (BH_ID), and a doctor in several territories takes its highest recommendation.

## 1. Existing writers

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe** | **26,953** | **4,650** | **7,576** | **26,953** | **4,650** | **7,571** |
| Group 1: Unrecommended HCPs | 13,865 | 888 | 1,091 | 13,900 | 710 | 784 |
| Group 2: Recommended HCPs (Invitations = 1) | 13,088 | 3,762 | 6,485 | 13,053 | 3,940 | 6,787 |

## 2. New writers

New-writer candidates (`04_01`, the same notebook in both jobs): doctors with no Kerendia NBRx in the 12 lookback months for whom at least one speaker scenario predicts more than 0.01 NBRx (`NEW_WRITER_THRESHOLD`, default 0.01, not changed by either job), matched to a roster territory. The pool depends on each model's predictions, so it is much smaller in NBA 3.0 (16,474 doctors) than in NBA 3.1 (66,256). The Total HCP Universe and Group 1 rows are therefore not like for like, and with a 20% national budget NBA 3.1 also invites about 4 times as many new writers.

### C27 (Sep 2026)

| Funnel row | NBA 3.0 HCPs | NBA 3.0 HCPs who wrote | NBA 3.0 Actual NBRx | NBA 3.1 HCPs | NBA 3.1 HCPs who wrote | NBA 3.1 Actual NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| **Total HCP Universe** | **16,474** | **651** | **755** | **66,256** | **1,470** | **1,700** |
| Group 1: Unrecommended HCPs | 13,180 | 461 | 530 | 53,004 | 716 | 784 |
| Group 2: Recommended HCPs (Invitations = 1) | 3,294 | 190 | 225 | 13,252 | 754 | 916 |
