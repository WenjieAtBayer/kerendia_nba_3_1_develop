# Improving the F2F call plan: plan and log of what we tried

*Started:* 16 Dec 2026. *Updated:* 16 Dec 2026. This is a living file: each time we try something, we add what we changed, the result and what we learned.

## In short: what we changed and what it means

We changed **how the plan picks doctors**, not the prediction model. Existing writers get the same number of visits as before; new writers get more visits, as the team asked.

**What we changed**

* **Existing writers** (doctors who already prescribe Kerendia):
  * *Before:* the 5,000 doctors the model expects to write most got 1 visit each. The optimizer then gave up to 40 more visits per territory, often 2 visits to doctors who rarely write.
  * *Now:* the top **10,000** doctors get 1 visit each, and the optimizer gives only **28** visits per territory. The total number of visits stays the same; we moved visits from weak picks to strong ones.
* **New writers** (doctors who do not prescribe Kerendia yet):
  * *Before:* the optimizer picked about 2,300 doctors (6 visits per territory).
  * *Now:* each territory gives 1 visit to its **11** new-writer doctors with the highest predicted prescriptions. That is about **5,000** doctors, the number the team asked for.

**Why we changed it.** The optimizer looks for doctors where a visit should change the most. But the model sees almost no effect from visits, so the optimizer was choosing on tiny, unreliable differences. Picking the doctors the model expects to write most works much better.

**What the new results mean** (September; October looks the same)

* **Our test now passes for both groups.** Doctors we recommend but reps did **not** visit write more often than doctors reps visited **without** our recommendation:

| | Before | Now |
| --- | --- | --- |
| Existing writers | 13.5% vs 16.2%: the reps' picks win | **15.6% vs 10.1%: our plan wins** |
| New writers | 5.0% vs 4.5%: our plan wins by a little | **7.6% vs 3.4%: our plan wins clearly** |

* **More prescribers on the plan.** 4,224 doctors on the plan wrote Kerendia, against 3,348 before (+26%), and they wrote 20% more prescriptions.
* **Same effort for existing writers.** The about 2,300 extra visits all go to new writers.
* **A bigger and better new-writer list:** more than twice as many new prescribers (419 vs 128) for about twice the visits.

**What it does not mean.** The results show that the doctors on our plan are the ones who write. They do not show that our visits add the most there. The goal of the optimization is to visit where the visit adds the most; today's optimizer cannot do that well because the model's estimate of the visit effect is not reliable. So the new plan is a better **interim** plan, and the next step is a new approach that estimates what a visit adds (section 6).

**In one sentence:** with the same model and the same visits for existing writers, the new rules point reps to doctors who write clearly more often than the doctors reps pick on their own, for both existing and new writers; it is a better interim plan while we build a way to measure where a visit adds the most.

## Recommended next steps

| # | Step | Why | When |
| --- | --- | --- | --- |
| 1 | **Internal review** (17 Dec): show the new plan, the test results and the caution above | This was the goal of the call | 17 Dec |
| 2 | **Team review of the changes**: the new settings in `00_settings`, `03_02` and `04_02`, then commit to git | All changes keep today's behaviour by default; the new plan is switched on only by settings | Before or right after the review |
| 3 | **Tell the team clearly what the new plan does and does not do.** The goal of the F2F optimization is to visit doctors **where the visit adds the most**. Today's optimizer tries to do that, but its estimate of what a visit adds is not reliable (section 4). The new plan does something simpler: it visits the doctors **who are most likely to write**. That is a clear improvement for now, but it is not yet the goal. | So the team knows the new plan is a better interim plan, not the final answer | At the review |
| 4 | **Start the new approach for the optimization** (section 6): first check how much the model uses the visit features, then build a separate model that estimates what a visit adds, test it on past months and feed it into the same optimizer | This is what makes the optimization do its real job | After the review |
| 5 | **Check that reps can do the visits.** Visits per territory (existing + new writers, September): today median 51, top 10% above 69, highest 102; new plan median 54, top 10% above 80, highest 132 (October: 51 / 68 / 105 today, 54 / 80 / 137 new). The fixed top doctors are not limited per territory, so busy territories get more | A plan must fit each territory's real capacity; if needed, add a per-territory cap that includes the fixed doctors | Next, with the team |
| 6 | **Make the new plan the default** for the monthly run, if the team agrees | So the live plan uses the better rules | After steps 2, 3 and 5 |

## How we tested it and where we started

**What we want to show.** In the team call on 16 Dec 2026 we agreed on one simple test: the doctors our plan recommends but reps did **not** visit should write Kerendia more often than the doctors reps visited **without** a recommendation. If that is true, moving visits to our recommended doctors would bring more prescriptions. We also want a bigger new-writer list: about 5,000 doctors instead of about 2,300.

**How the plan works today.** The model predicts how many prescriptions each doctor will write. The top 5,000 doctors get 1 visit each automatically. For everyone else, the optimizer gives 0, 1 or 2 visits (at most 40 per territory), where it expects a visit to add the most.

**How we test it.** We build the plan for September and October 2026 as if we were at the end of the month before, then look at what the doctors really did.

**How we compare versions.** For every version we look at the share of doctors who wrote Kerendia and the NBRx per doctor, for recommended vs not recommended and visited vs not visited doctors. We pick the best version on September and confirm it on October.

**Where we started.** Today's plan uses the NBA 3.1 LightGBM Round B model (run on 15 Dec 2026; full numbers in `F2F_results_lgb_tweedie_round_B_c27_c28_existing_uncapped.md`).

**Existing writers** (September / October):

| Group | Doctors | Wrote Kerendia | NBRx per doctor |
| --- | --- | --- | --- |
| Recommended and visited | 5,610 / 5,907 | 32.9% / 37.9% | 0.61 / 0.81 |
| Recommended, not visited | 10,169 / 9,959 | 13.5% / 16.4% | 0.20 / 0.28 |
| Not recommended, visited | 2,800 / 3,208 | 16.3% / 20.4% | 0.21 / 0.27 |
| Not recommended, not visited | 8,374 / 8,621 | 8.0% / 11.4% | 0.09 / 0.14 |

**New writers** (doctors with at least 1 recommended visit, September / October): 2,295 / 2,299 doctors. Recommended and visited 6.5% / 9.3% started writing; recommended, not visited 5.0% / 6.5%; not recommended, visited 4.5% / 5.2%.

## 1. Step 1: does today's plan pick better doctors than the reps?

**What we did.** We took the recommended doctors that reps did not visit, ranked them by predicted NBRx (with 1 visit), and compared the top group with the doctors reps visited without a recommendation. We did it twice: with all recommended doctors, and with only the doctors the optimizer picked itself (leaving out the fixed top 5,000).

**What we found** (September / October):

| Group | Doctors | Wrote Kerendia | NBRx per doctor |
| --- | --- | --- | --- |
| Visited, not recommended (the comparison) | 2,800 / 3,208 | 16.3% / 20.4% | 0.21 / 0.27 |
| **Top recommended, not visited** (same size, ranked by predicted NBRx) | 2,800 / 3,208 | **36.3% / 40.6%** | **0.59 / 0.74** |
| Optimizer's own picks only (no fixed top 5,000), top 2,000 by predicted NBRx | 2,000 / 2,000 | 14.9% / 19.2% | 0.19 / 0.24 |
| Optimizer's own picks only, top 2,000 by "gain from a visit" (how the optimizer chooses) | 2,000 / 2,000 | 7.8% / 10.0% | 0.09 / 0.13 |

**What it means**

* **Overall, today's plan fails the test:** the recommended doctors reps did not visit wrote less often than the doctors reps visited off-plan (13.5% vs 16.3% in September, 16.4% vs 20.4% in October).
* **Our top recommended doctors win clearly.** Even without a visit, they write twice as often as the doctors reps visited off-plan, with about 3 times the NBRx per doctor. Moving those visits to our top doctors would very likely bring more prescriptions.
* **Most of that top group are the fixed top 5,000** (73% of the same-size group in September, 59% in October). They are picked straight from the model's prediction, so the model ranks doctors well.
* **The optimizer's own picks do not win yet.** Its best 2,000 write slightly less than the reps' off-plan picks (14.9% vs 16.3%, 19.2% vs 20.4%), within the noise (about plus or minus 1.6 points).
* **The reason is how the optimizer chooses.** It ranks doctors by how much a visit adds, which favours doctors who rarely write. Ranked that way, its top doctors write only 8-10%.
* **Be careful:** our top group was not visited and the comparison group was. That makes the test harder for us, so our advantage is, if anything, understated. It still does not prove that visits cause prescriptions.

## 2. Steps 2 and 2b: more top doctors, with the same visits (existing writers)

**Step 2: more top doctors.** We fixed the top 7,000 and then the top 10,000 doctors at 1 visit, instead of 5,000. The plan caught more of the good doctors, but the fixed doctors come on top of the 40 optimizer visits per territory, so it asked for 1,506 / 3,699 more visits a month (September), and the NBRx per visit stayed the same (about 0.25). Not a fair comparison.

**Step 2b: same visits.** We lowered the optimizer's visits per territory so that the total number of recommended visits stays as today: 35 per territory with the fixed top 7,000, and 28 with the fixed top 10,000 (today: 40 with 5,000). The limits were worked out from the step 2 results so that the total lands within 0.4% of today's.

**What we found** (September / October):

| | Fixed top 5,000, 40 per territory (today) | Fixed top 7,000, 35 per territory | Fixed top 10,000, 28 per territory |
| --- | --- | --- | --- |
| Recommended visits | 21,932 / 22,046 | 21,861 / 22,002 | 21,967 / 22,048 |
| Doctors with at least 1 recommended visit | 15,779 / 15,866 | 16,358 / 16,486 | 17,449 / 17,518 |
| Doctors with 2 recommended visits | 5,707 / 5,719 | 5,009 / 4,995 | 3,950 / 3,933 |
| Recommended doctors who wrote Kerendia | 20.4% / 24.4% | 21.4% / 25.7% | 21.8% / 26.7% |
| **NBRx of recommended doctors** | **5,501 / 7,520** | **5,878 / 8,070** | **6,255 / 8,617** |
| **NBRx per recommended visit** | **0.251 / 0.341** | **0.269 / 0.367** | **0.285 / 0.391** |
| Recommended and visited (doctors, wrote) | 5,610 (32.9%) / 5,907 (37.9%) | 6,020 (32.8%) / 6,391 (38.2%) | 6,618 (32.0%) / 7,019 (37.5%) |
| Recommended, not visited (doctors, wrote) | 10,169 (13.5%) / 9,959 (16.4%) | 10,338 (14.8%) / 10,095 (17.9%) | 10,831 (15.6%) / 10,499 (19.5%) |
| Visited, not recommended (doctors, wrote) | 2,800 (16.2%) / 3,208 (20.4%) | 2,390 (13.6%) / 2,724 (16.6%) | 1,792 (10.1%) / 2,096 (12.5%) |
| Not recommended, not visited: wrote | 8.0% / 11.4% | 6.3% / 9.6% | 4.6% / 7.1% |
| Step 1 check: top recommended not visited vs visited not recommended (same size) | 36.3% vs 16.2% / 40.6% vs 20.4% | 40.3% vs 13.6% / 46.7% vs 16.6% | 45.1% vs 10.1% / 51.3% vs 12.5% |

**What it means**

* **For the same number of visits, the plan now points to doctors who write more.** With the fixed top 10,000, the recommended doctors write 754 more NBRx in September (+14%) and 1,097 more in October (+15%). With 7,000 the gain is 377 (+7%) and 550 (+7%). Both months agree, and the gains are well above our usual noise rule (2 x the square root of the count, about 150-175 NBRx).
* **How:** fewer doctors get 2 visits (3,950 instead of 5,707) and more doctors get 1 visit (17,449 instead of 15,779 with at least 1). The visits move from the optimizer's lower-writing picks to the model's top doctors.
* **The plan now catches most of the good doctors reps visit anyway.** The doctors reps visit off-plan fall from 2,800 to 1,792 (September), and those left write much less (10.1% instead of 16.2%). The doctors left out of the plan write only 4.6% (today 8.0%).

## 3. Steps 4 and 4b: a bigger and better new-writer list

**Step 4: a bigger list with today's rule.** We let the optimizer give 11 and then 13 new-writer visits per territory, instead of 6. With 13 the list reaches about 4,950 doctors, but the extra doctors are weaker: the recommended doctors reps did not visit now write less often than the reps' off-plan picks (4.0% vs 4.5% in September, 4.7% vs 5.3% in October), so the test is lost. Same cause as for existing writers: the optimizer adds doctors who rarely start writing.

**Step 4b: pick new writers by predicted prescriptions.** Each territory gives 1 visit to its 11 new-writer doctors with the highest predicted prescriptions, instead of letting the optimizer choose. The total visits are exactly the same as the optimizer version with 11 per territory, so the comparison is fair.

**What we found** (September / October; doctors, share who started writing):

| | Today: optimizer, 6 per territory | Optimizer, 11 per territory | **Top 11 by predicted prescriptions** |
| --- | --- | --- | --- |
| Doctors on the list | 2,305 / 2,298 | 4,185 / 4,219 | **5,065 / 5,065** |
| Recommended visits | 2,802 / 2,801 | 5,137 / 5,135 | 5,137 / 5,137 |
| All doctors on the list: started writing | 5.6% / 7.4% | 4.6% / 5.8% | **8.3% / 9.7%** |
| New prescribers on the list | 128 / 171 | 192 / 244 | **419 / 493** |
| Recommended and visited | 755 (6.6%) / 763 (9.3%) | 1,246 (6.1%) / 1,280 (7.0%) | 1,810 (9.4%) / 1,808 (11.4%) |
| **Recommended, not visited** | 1,550 (5.0%) / 1,535 (6.5%) | 2,939 (4.0%) / 2,939 (5.2%) | **3,255 (7.6%) / 3,257 (8.8%)** |
| **Visited, not recommended** | 7,429 (4.5%) / 7,770 (5.2%) | 6,938 (4.4%) / 7,253 (5.3%) | **6,374 (3.4%) / 6,725 (4.0%)** |

**What it means**

* **The test is now won clearly.** With the top 11 per territory, the recommended doctors reps did not visit started writing 7.6% / 8.8% of the time, against 3.4% / 4.0% for the doctors reps visited off-plan.
* **For the same visits, more than twice as many new prescribers are on the list** (419 vs 192 in September, 493 vs 244 in October).
* **The list has the size the team asked for** (5,065 doctors), and every doctor gets 1 visit, so the visits are spread over more doctors.
* **The same caution as for existing writers:** we show that the doctors on our list start writing, not how much the visit itself caused.

## 4. Why the optimizer cannot do its job yet: the visit-effect check

**Why we checked.** The optimizer gives visits where the model expects the biggest jump in prescriptions from 0 to 1 visit (the "gain"). If that gain is real, doctors with a high predicted gain should respond more to visits than doctors with a low predicted gain.

**What we did.** Using today's plan, we split the doctors into three equal groups by predicted gain (low, medium, high): the optimizer's existing writers (without the fixed top 5,000) and all new-writer candidates. In each group we compared how often visited and not visited doctors wrote Kerendia.

**How big the model thinks the visit effect is:**

| | Expected NBRx with 0 visits (average) | Extra from 1 visit (average) | As share of expected NBRx | Doctors where a visit is expected to lower NBRx |
| --- | --- | --- | --- | --- |
| Existing writers (optimizer doctors), September / October | 0.120 / 0.125 | 0.0003 / 0.0003 | 0.3% / 0.3% | 23% / 23% |
| New-writer candidates, September / October | 0.035 / 0.035 | 0.0003 / 0.0003 | 0.8% / 0.8% | 25% / 24% |

**What happened in real life** (share who wrote, visited vs not visited; difference in points; September / October):

| Group by predicted gain | Existing writers: visited vs not | Difference | New writers: visited vs not | Difference |
| --- | --- | --- | --- | --- |
| Low gain | 15.1% vs 7.9% / 18.5% vs 11.2% | +7.2 / +7.3 | 4.8% vs 2.8% / 7.4% vs 3.3% | +2.0 / +4.1 |
| Medium gain | 16.7% vs 9.1% / 21.3% vs 12.7% | +7.6 / +8.7 | 5.3% vs 2.7% / 4.9% vs 2.9% | +2.6 / +2.0 |
| High gain | 10.2% vs 4.9% / 11.2% vs 5.9% | +5.3 / +5.3 | 3.9% vs 2.3% / 4.6% vs 2.9% | +1.7 / +1.7 |

**What it means**

* **The model expects visits to change almost nothing**, and for about 1 in 4 doctors it even expects a visit to lower prescriptions, which is not plausible.
* **In real life, visited doctors write about twice as often in every group.** Part of this is because reps choose doctors who were already more likely to write (their expected NBRx is higher), so this is not proof of a visit effect.
* **The difference is not bigger where the model expects the biggest gain.** It is the smallest in the "high gain" group, for both existing and new writers, in both months. The same holds after taking away each doctor's expected NBRx without a visit.
* **So the optimizer's choices rest on very small, unreliable differences.** Picking doctors by predicted prescriptions (steps 2b and 4b) is the better rule with today's model.
* **The optimizer idea is still right in principle.** It needs a model that captures the effect of visits better, for example with more visit history features or a model built only for the visit effect. That is the new approach in section 6, to start after the review.

## 5. The full new plan: both best versions together

**What we did.** One run with both best settings: existing writers with the top 10,000 fixed at 1 visit and 28 optimizer visits per territory; new writers with 1 visit for the top 11 per territory by predicted prescriptions.

**What we found** (September / October):

| | Existing writers today | Existing writers, new plan | New writers today | New writers, new plan |
| --- | --- | --- | --- | --- |
| Doctors on the plan | 15,779 / 15,866 | 17,449 / 17,518 | 2,305 / 2,298 | 5,064 / 5,065 |
| Visits | 21,932 / 22,046 | 21,967 / 22,048 | 2,802 / 2,801 | 5,136 / 5,137 |
| Doctors on the plan who wrote | 3,220 / 3,871 | 3,805 / 4,676 | 128 / 171 | 419 / 493 |
| NBRx of doctors on the plan | 5,501 / 7,520 | 6,255 / 8,617 | 139 / 212 | 507 / 611 |
| Recommended, not visited (doctors, wrote, NBRx per doctor) | 10,169, 13.5%, 0.20 / 9,959, 16.4%, 0.28 | 10,831, 15.6%, 0.23 / 10,499, 19.5%, 0.31 | 1,550, 5.0%, 0.05 / 1,535, 6.5%, 0.08 | 3,255, 7.6%, 0.09 / 3,257, 8.8%, 0.10 |
| Visited, not recommended (doctors, wrote, NBRx per doctor) | 2,800, 16.2%, 0.21 / 3,208, 20.4%, 0.27 | 1,792, 10.1%, 0.12 / 2,096, 12.5%, 0.16 | 7,429, 4.5%, 0.06 / 7,770, 5.2%, 0.07 | 6,375, 3.4%, 0.04 / 6,725, 4.0%, 0.05 |

**What it means**

* **Both parts pass the test in both months**, and the full plan has about 22,500 doctors instead of about 18,100.
* **Existing writers use the same visits as today**; the 2,334 / 2,336 extra visits all go to new writers, as the team asked (about 5,000 new-writer doctors).
* **The doctors on the plan write more:** 26-28% more doctors who wrote and 19-20% more NBRx.

## 6. The new approach for the optimization: estimate what a visit adds

**The goal of the optimization** is to send visits where they add the most prescriptions. The optimizer's maths can do that (it respects the territory limits and chooses 0, 1 or 2 visits). The weak part is its input: the main model was built to predict prescriptions, not the effect of a visit, so it sees almost no visit effect (section 4). The new plan (section 5) works around this by visiting the doctors most likely to write; the new approach should fix the input instead.

**Proposed new approach, step by step**

1. **Estimate what a visit adds with a separate model (an "uplift" model).** It learns from past months how prescriptions differ between visited and not visited doctors who are otherwise alike, and corrects for the fact that reps choose whom to visit. Options: two models (with and without a visit) and their difference; or methods built for this, such as causal forests or "double machine learning". The same doctor is visited in some months and not in others, which helps.
2. **Check it on past months with the right test.** Our current test shows whether the doctors on the plan write. For the visit effect we need a different test: rank doctors by the estimated effect and check that the visited-vs-not-visited gap really grows from the low to the high group (an "uplift" or Qini curve), after taking away what each doctor was already expected to write. Today's model fails this test (section 4).
3. **Feed the estimated effect into the same optimizer**, with the same territory limits.
4. **Compare with the new plan (section 5)** on the extra prescriptions we expect from the visits, and on the current test.

**A quick first check before building the new model:** how much the main model uses the visit features (`FLD_INT_F2F_*`), and whether a richer visit history (recent visits, counts over 3-6 months) already gives a more believable visit effect.

Until this works, the new plan (section 5) is the recommended interim plan.

## 7. Log of tries

| Date | Version | What changed | Result | Decision |
| --- | --- | --- | --- | --- |
| 15 Dec 2026 | Baseline | Round B model, fixed top 5,000, 40 visits per territory (existing), 6 per territory (new writers) | Section 2 | Starting point |
| 16 Dec 2026 | Step 1 check | Analysis only | Top recommended doctors beat off-plan visits 2x; optimizer's own picks do not yet | Test steps 2-4 |
| 16 Dec 2026 | Step 2: fixed top 7,000 | `TOP_FIXED_EXISTING_WRITERS` = 7,000 | +1,506 / +1,584 visits, NBRx per visit 0.254 / 0.345 (today 0.251 / 0.341) | Same effect per visit; test with the same total visits (2b) |
| 16 Dec 2026 | Step 2: fixed top 10,000 | `TOP_FIXED_EXISTING_WRITERS` = 10,000 | +3,699 / +3,800 visits, NBRx per visit 0.249 / 0.338 | Same as above |
| 16 Dec 2026 | Step 2b: fixed top 7,000, same visits | `TOP_FIXED_EXISTING_WRITERS` = 7,000, `EW_TERR_CALL_LIMIT` = 35 | Same visits; NBRx of recommended doctors +7% / +7%; per visit 0.269 / 0.367 | Better than today |
| 16 Dec 2026 | Step 2b: fixed top 10,000, same visits | `TOP_FIXED_EXISTING_WRITERS` = 10,000, `EW_TERR_CALL_LIMIT` = 28 | Same visits; NBRx of recommended doctors +14% / +15%; per visit 0.285 / 0.391 | Best so far; discuss "writers vs added effect" with the team |
| 16 Dec 2026 | Step 4: new writers, 11 per territory | `NW_TERR_CALL_LIMIT` = 11, `NW_CALL_BUDGET` = 10,000 | 4,185 / 4,219 doctors; not visited 4.0% / 5.2% vs off-plan 4.4% / 5.3% | Loses the test |
| 16 Dec 2026 | Step 4: new writers, 13 per territory | `NW_TERR_CALL_LIMIT` = 13, `NW_CALL_BUDGET` = 10,000 | 4,947 / 4,952 doctors; not visited 4.0% / 4.7% vs off-plan 4.5% / 5.3% | Right size, loses the test; try ranking by predicted prescriptions (4b) |
| 16 Dec 2026 | Step 4b: new writers, top 11 per territory by predicted prescriptions | `NW_SELECTION` = top_pred, `NW_TERR_CALL_LIMIT` = 11 | 5,065 / 5,065 doctors; not visited 7.6% / 8.8% vs off-plan 3.4% / 4.0%; 419 / 493 new prescribers | **Best for new writers** |
| 16 Dec 2026 | Step 4b: new writers, top 13 per territory by predicted prescriptions | `NW_SELECTION` = top_pred, `NW_TERR_CALL_LIMIT` = 13 | 5,985 / 5,987 doctors; not visited 6.9% / 8.2% vs off-plan 3.4% / 3.8%; 451 / 550 new prescribers | Wins too, but above the 5,000 target |
| 16 Dec 2026 | Visit-effect check | Analysis only (today's plan) | Model's visit gain is 0.3% / 0.8% of expected NBRx; real visited vs not visited gap is not bigger for high-gain doctors | Pick by predicted prescriptions for now (interim); start the new approach that estimates what a visit adds (section 6) |
| 16 Dec 2026 | Full new plan (best_v1) | `TOP_FIXED_EXISTING_WRITERS` = 10000, `EW_TERR_CALL_LIMIT` = 28, `NW_SELECTION` = top_pred, `NW_TERR_CALL_LIMIT` = 11 | Both parts pass the test; 4,224 / 5,169 doctors on the plan wrote (today 3,348 / 4,042) | **Proposed interim plan for the review** |

## Details for the team

**Baseline run.** Job 76904572586914, run 888022452853836 (15 Dec 2026), with repairs 975818317417606 (03_03) and 33508846954485 (04_04). Outputs: `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B/<c27/c28>/` ("OUT").

**Baseline copy.** Today's results (all tables except the 4.6 GB `f2f_counterfactual_scenarios`, which no later step changes) were copied on 16 Dec 2026 to `.../iteration_5_2238/lgb_tweedie_round_B_baseline_2026_12_15/<c27/c28>/` (20 tables per month; file counts and sizes match the original). The original folder was not changed (last write 15 Dec 2026).

**Step 2 runs.** New optional setting `OPT_SUFFIX` in `00_settings` (and as a job setting, empty by default): outputs go to `.../lgb_tweedie_round_B_<suffix>/` instead of `.../lgb_tweedie_round_B/`. For each version, `counterfactuals_w_hcp_value` (the 02 output) was copied into the new folder, and only tasks 03_01-03_03 ran for both months.

| Version | Run | Settings | Output folder |
| --- | --- | --- | --- |
| Fixed top 7,000 | 42542084018614 (SUCCESS) | `TOP_FIXED_EXISTING_WRITERS` = 7000, `OPT_SUFFIX` = top7k | `.../lgb_tweedie_round_B_top7k/` |
| Fixed top 10,000 | 951126594806401 (SUCCESS) | `TOP_FIXED_EXISTING_WRITERS` = 10000, `OPT_SUFFIX` = top10k | `.../lgb_tweedie_round_B_top10k/` |
| Fixed top 7,000, 35 per territory (2b) | 516706370895373 (SUCCESS) | `TOP_FIXED_EXISTING_WRITERS` = 7000, `EW_TERR_CALL_LIMIT` = 35, `OPT_SUFFIX` = top7k_eq | `.../lgb_tweedie_round_B_top7k_eq/` |
| Fixed top 10,000, 28 per territory (2b) | 547411431622076 (SUCCESS) | `TOP_FIXED_EXISTING_WRITERS` = 10000, `EW_TERR_CALL_LIMIT` = 28, `OPT_SUFFIX` = top10k_eq | `.../lgb_tweedie_round_B_top10k_eq/` |

For step 2b, `03_02` now reads its visits-per-territory limit from a new job setting `EW_TERR_CALL_LIMIT` (default 40, as before), with its own name so that it does not change `04_02` (new writers). Checked: the optimizer's visits per territory never exceed 35 / 28 in the 2b runs. The limits were chosen from the step 2 runs: for each territory, the optimizer's visits capped at the new limit, plus the fixed doctors, should add up to today's total.

| Version | Run | Settings | Output folder |
| --- | --- | --- | --- |
| New writers, 11 per territory (4) | 1033400996287029 (SUCCESS) | `NW_TERR_CALL_LIMIT` = 11, `NW_CALL_BUDGET` = 10000, `OPT_SUFFIX` = nw11; tasks 04_01-04_04 only | `.../lgb_tweedie_round_B_nw11/` |
| New writers, 13 per territory (4) | 229935098942346 (SUCCESS) | `NW_TERR_CALL_LIMIT` = 13, `NW_CALL_BUDGET` = 10000, `OPT_SUFFIX` = nw13; tasks 04_01-04_04 only | `.../lgb_tweedie_round_B_nw13/` |
| New writers, top 11 by predicted NBRx (4b) | 479496541752897 (SUCCESS) | `NW_SELECTION` = top_pred, `NW_TERR_CALL_LIMIT` = 11, `NW_CALL_BUDGET` = 10000, `OPT_SUFFIX` = nwtop11; tasks 04_01-04_04 only | `.../lgb_tweedie_round_B_nwtop11/` |
| New writers, top 13 by predicted NBRx (4b) | 987623810202997 (SUCCESS) | `NW_SELECTION` = top_pred, `NW_TERR_CALL_LIMIT` = 13, `NW_CALL_BUDGET` = 10000, `OPT_SUFFIX` = nwtop13; tasks 04_01-04_04 only | `.../lgb_tweedie_round_B_nwtop13/` |

For step 4b, `04_02` has a new option `NW_SELECTION` (job setting; default `optimizer`, the 3.0 behaviour). With `top_pred`, function `select_top_pred` gives 1 call to the top `NW_TERR_CALL_LIMIT` HCP x territory rows per territory by `PRED_VALUE` of the 1-call scenario (ties by PROVIDER_ID), capped at `NW_CALL_BUDGET` in total, and 0 calls to all other rows; the output has the same layout as the optimizer's (one scenario per PROVIDER_ID x TERR_ID). Tested before the run on a small hand-made case and on the C27 input (5,137 calls, at most 11 per territory, no HCP x territory lost).

For step 4, `04_02` reads its limits from new job settings `NW_TERR_CALL_LIMIT` (default 6) and `NW_CALL_BUDGET` (default 3,000), with their own names so they do not change `03_02`. Checked: at most 11 / 13 new-writer visits per territory in the step 4 runs. New-writer numbers use all doctors in `nbrx_results_after_optimization_w_pred_value_only_new_writers` (one row per BH_ID; 37,122 in September), with the same Rx and call data as for existing writers.

Other job settings as in the baseline run 888022452853836. Each version has its own `call_metric_backtest_existing_writers` grid (sum of HCPs = 26,953 / 27,695, as in the baseline). Step 2 numbers use the same method as step 1; the baseline column matches the existing uncapped results file. Visits per territory including fixed doctors: median 45 / 48 / 52 (5,000 / 7,000 / 10,000), maximum 96-138; optimizer visits alone never exceed 40.

**Full new plan run.** Run 128041265908407 (SUCCESS), tasks 03_01-03_03 and 04_01-04_04 for both months, settings `OPT_SUFFIX` = best_v1, `TOP_FIXED_EXISTING_WRITERS` = 10000, `EW_TERR_CALL_LIMIT` = 28, `NW_SELECTION` = top_pred, `NW_TERR_CALL_LIMIT` = 11, `NW_CALL_BUDGET` = 10000; output `.../lgb_tweedie_round_B_best_v1/`. Checked against the separate runs row by row (BH_ID x territory): existing writers identical in both months (27,744 / 28,497 rows); new writers identical in October and 1 of 37,843 rows different in September.

**Visit-effect check method.** Doctors: existing writers in `counterfactuals_w_hcp_value_w_geo_only_existing_writers` minus the fixed top 5,000 (`top_5k_hcp_df_only_existing_writers`), and all new-writer candidates in `counterfactuals_w_hcp_value_w_geo_only_new_writers`, baseline folder, one row per BH_ID. Predicted gain = `PRED_VALUE` with 1 call minus with 0 calls; three equal groups by gain. Same Rx and call data as above. "After taking away expected NBRx": average (actual NBRx minus predicted NBRx with 0 calls), visited minus not visited; existing writers +0.033 / +0.058 / +0.031 (low / medium / high, September), +0.036 / +0.064 / +0.024 (October).

**Step 1 method.**

* Doctors: all existing writers in `OUT/<cohort>/nbrx_results_after_optimization_w_pred_value_only_existing_writers` (26,953 in C27, 27,695 in C28), one row per BH_ID; recommended visits = highest over the doctor's territories; fixed top 5,000 = `PRESCRIBER_CATEGORY` "High Prescriber".
* Actual NBRx: Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month (Sep / Oct 2026). Visited: submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`). Same rules as `03_03` cell 4.
* Check: the four recommended / visited groups match `OUT/<cohort>/call_metric_backtest_existing_writers` (the existing uncapped results file) exactly in both months (for example C27: 2,800 doctors, 455 wrote, 595 NBRx).
* Ranking: predicted NBRx with 1 visit (`PRED_VALUE` of scenario 2 in `OUT/<cohort>/counterfactuals_w_hcp_value_w_geo_only_existing_writers`), and predicted gain of 1 visit (scenario 2 minus scenario 1).
* Noise: plus or minus 2 standard errors of the conversion rate (about 1.4 points for the comparison group, 1.6 points for a 2,000-doctor group).

**Settings we can change** (current values):

| Setting | Where | Now |
| --- | --- | --- |
| Fixed top doctors at 1 visit | Job setting `TOP_FIXED_EXISTING_WRITERS` | 5,000 |
| Visits per territory, existing writers (optimizer only; fixed doctors come on top) | Job setting `EW_TERR_CALL_LIMIT` (read by `03_02`; was the `TERR_CALL_LIMIT` widget) | 40 |
| Call budget, existing writers | `03_02` `CALL_BUDGET` | 15,000 (in practice only the territory limit binds) |
| Visits per territory, new writers | Job setting `NW_TERR_CALL_LIMIT` (read by `04_02`) | 6 (467 territories x 6 = 2,802 visits, which is why the list stops at about 2,300 doctors) |
| Call budget, new writers | Job setting `NW_CALL_BUDGET` (read by `04_02`) | 3,000 |
| Minimum predicted NBRx for new-writer candidates | `04_01` `NEW_WRITER_THRESHOLD` | 0.01 |
| How new writers are picked | Job setting `NW_SELECTION` (read by `04_02`) | `optimizer` (3.0); `top_pred` = top per territory by predicted NBRx |
| What the optimizer ranks on | `00_optimizer_library` | Gain in predicted NBRx from visits |

`03_02` keeps its `CALL_BUDGET` widget (15,000); the new-writer limits now have their own job settings, so the two parts can be changed separately.
