# Incremental Model: What Non-Claims Features Add on Top of Claims

_Written 2026-12-10. This explains a proposed iteration. It is not built or run yet. The numbers in the examples are made up to show how the method works; they are not results._

## 1. The problem it solves

In the current single model (`03d_fv`, run `_single_c20_c24_fv`), the three claims-based groups take about **80% of total SHAP**:

| Category | Share of SHAP |
| --- | --- |
| Claims | 51.5% |
| Rx market | 20.9% |
| Patient events | 7.9% |
| All other groups (promotional, static HCP, market access, Veeva Link, ...) | about 20% |

Two simpler options both give a misleading view of the non-claims features:

- **Full model:** claims features take most splits, so non-claims features look weak even when they add real signal.
- **Claims-free model:** non-claims features look strong, but part of that strength is borrowed from claims. Reps call high writers more often, so call counts partly stand in for prescribing volume.

For NBA the question is: **given what claims already tell us about an HCP, how much do promotion, access and engagement features change the expected NBRx?** These are the levers the business can pull. The incremental model answers exactly that question.

---

## 2. The idea in two steps

**Step 1: claims baseline.** Train a model on claims-based features only (Claims, Rx market, Patient events). Its prediction is the expected NBRx from prescribing and patient history alone.

**Step 2: non-claims model on top.** Train a second model on non-claims features only. It does not start from zero: it starts from the Step 1 prediction (LightGBM `init_score`) and can only learn what Step 1 missed.

Because the objective is Tweedie with a log link, the two steps add on the log scale, which means they multiply on the NBRx scale:

$$\text{final prediction} = \exp(\text{raw}_{\text{claims}} + \text{raw}_{\text{non-claims}}) = \text{baseline} \times e^{\text{raw}_{\text{non-claims}}}$$

- `init_score` = the Step 1 raw score = log(baseline prediction).
- The Step 2 raw score is the **adjustment**. Its SHAP values show how much each non-claims feature contributes to that adjustment.
- A SHAP value of +0.3 multiplies the expected NBRx by e^0.3 ≈ 1.35 (+35%). A value of -0.3 multiplies it by 0.74 (-26%).

---

## 3. Worked example: three HCPs in one month

### Step 1: claims baseline

| HCP | What claims show | Baseline expected NBRx | Actual NBRx |
| --- | --- | --- | --- |
| A | High-volume nephrologist, many CKD + T2D patients, already writes Kerendia | 2.0 | 2 |
| B | Moderate CKD panel, few SGLT2 starts, not yet a writer | 0.5 | 2 |
| C | Similar profile to B | 0.5 | 0 |

Claims get A right. They cannot tell B from C: on prescribing history alone they look the same.

### Step 2: non-claims adjustment

| HCP | Non-claims facts | Step 2 raw adjustment | Multiplier | Final expected NBRx |
| --- | --- | --- | --- | --- |
| A | 10 rep calls in 3 months, normal DTC exposure | 0.0 | ×1.00 | 2.0 × 1.00 = **2.0** |
| B | 4 Kerendia-primary calls in 3 months, high DTC search impressions in the area | +0.9 | ×2.46 | 0.5 × 2.46 = **1.23** |
| C | No calls in 6 months, low DTC exposure | -0.4 | ×0.67 | 0.5 × 0.67 = **0.34** |

The final model now separates B from C, using only the levers that differ between them.

### SHAP of the Step 2 model

| HCP | `FLD_INT_KER_PRIMARY_3M` (calls) | `DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M` | Sum = adjustment |
| --- | --- | --- | --- |
| A | 0.00 | 0.00 | 0.0 |
| B | +0.60 (×1.82) | +0.30 (×1.35) | +0.9 (×2.46) |
| C | -0.25 (×0.78) | -0.15 (×0.86) | -0.4 (×0.67) |

Reading it:
- **For B**, calls raise expected NBRx by about 82% and DTC by about 35% **beyond what claims predicted**.
- **For A**, the 10 calls add nothing. Claims already explain A's NBRx, so the calls are not extra information about A.

### The same HCPs in a claims-free model

Without claims, the model has to explain A's 2 NBRx from non-claims features only. A has the most calls, so calls take the credit:

| HCP | Calls SHAP, claims-free model | Calls SHAP, incremental model |
| --- | --- | --- |
| A | +1.0 (proxy for "high writer") | 0.0 |
| B | +0.6 | +0.6 |
| C | -0.3 | -0.25 |

Averaged over HCPs, calls look about twice as important in the claims-free model. **Most of that extra importance is borrowed from claims.**

### What the feature ranking might look like (illustrative)

| Feature | Mean abs SHAP, claims-free model | Mean abs SHAP, incremental model | Interpretation |
| --- | --- | --- | --- |
| `FLD_INT_KER_PRIMARY_3M` | 0.45 | 0.12 | Mostly a stand-in for prescribing volume, with a smaller real incremental effect |
| `DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M` | 0.10 | 0.09 | Almost all of its signal is new information beyond claims |
| `COLOC_BLDG_PEER_WRITERS_3M` | 0.30 | 0.05 | Peer writers mostly describe the same practices claims already capture |

A feature that **keeps its importance** in the incremental model adds information claims do not have. A feature that **loses most of it** was mainly repeating what claims already say.

---

## 4. How it fits into the current notebook

| Item | Step 1 (claims baseline) | Step 2 (non-claims on top) |
| --- | --- | --- |
| Features | Claims, Rx market, Patient events candidates (statistical + business-protected HF / SGLT2 / T1D) | All other candidates: promotional, static HCP, market access (incl. MMIT), Veeva Link, step 2 non-claims features. Race block still applied. |
| Starting point | Normal (average of the target) | `init_score` = Step 1 raw score |
| Rows | Training c20-c24, test c25-c26, the same rows and weights as now | Same |
| Shadows | Not needed | Drawn from the Step 2 candidates, same 500-shadow bar and bootstrap tiers |
| SHAP | Optional (claims ranking) | **Main output:** incremental importance of each non-claims feature |

### Key rule: out-of-fold baseline for training rows

If Step 1 is trained on the same rows it then scores, its predictions on those rows are too good: they fit the training noise. Step 2 then finds almost nothing left to learn, and every non-claims feature looks unimportant.

To avoid this:
- **Training rows (c20-c24):** use **out-of-fold** Step 1 predictions. Split HCPs into 5 groups (the notebook already builds doctor groups), train Step 1 on 4 groups and predict the 5th, and repeat for each group.
- **Test rows (c25-c26):** use a Step 1 model trained on all training rows.
- Step 2 is trained with those out-of-fold scores as `init_score`. Its SHAP on c25-c26 uses the test-row baseline.

### Outline (pseudo code, not yet in the notebook)

```python
# Step 1: claims baseline, out-of-fold for training rows
oof_raw = zeros(n_train)
for train_idx, val_idx in GroupKFold(5).split(X_claims_train, y, groups=hcp_id):
    m1 = lgb.train(PARAMS, Dataset(X_claims_train[train_idx], y[train_idx], weight=w[train_idx]))
    oof_raw[val_idx] = m1.predict(X_claims_train[val_idx], raw_score=True)
m1_full = lgb.train(PARAMS, Dataset(X_claims_train, y, weight=w))
test_raw = m1_full.predict(X_claims_test, raw_score=True)

# Step 2: non-claims + shadows, starting from the claims baseline
m2 = lgb.train(PARAMS, Dataset(X_nonclaims_train, y, weight=w, init_score=oof_raw))
shap = m2.predict(X_nonclaims_test, pred_contrib=True)  # adjustment on top of test_raw
final_pred = exp(test_raw + m2.predict(X_nonclaims_test, raw_score=True))
```

---

## 5. What to report from the run

1. **Incremental importance table:** mean abs SHAP of the Step 2 model per non-claims feature, with Strong / Moderate / Weak / Noise tiers against the shadow bar.
2. **Comparison with the claims-free model:** for each non-claims feature, incremental SHAP ÷ claims-free SHAP. A low ratio means the feature mostly repeats claims.
3. **Value of non-claims as a group:** baseline only vs baseline + Step 2 on c25-c26:
   - Poisson deviance
   - NBRx capture in the top 5% / 10% / 20%
   - new-writer capture in the top 5% / 10% / 20%
4. **Split by writers vs non-writers:** promotion levers usually matter more for non-writers (new-writer targeting).

---

## 6. Limits to keep in mind

- **Not causal.** Incremental SHAP shows association beyond claims, not the effect of an extra call. Reps choose whom to call, so targeting bias remains. Causal effects need uplift or experiment designs.
- **Order matters.** "Non-claims on top of claims" gives the claims-based features the shared signal. This is deliberate: it is the conservative view of the levers.
- **Interaction effects.** Step 2 sees non-claims features only, so interactions such as "calls matter more for HCPs with many CKD patients" are only partly captured. A follow-up could add a few key claims features to Step 2 as fixed context.
- **Same rows and settings as the main run** (c20-c24 train, c25-c26 test, Tweedie 1.3), so results can be compared directly with `_single_c20_c24_fv_step2`.
