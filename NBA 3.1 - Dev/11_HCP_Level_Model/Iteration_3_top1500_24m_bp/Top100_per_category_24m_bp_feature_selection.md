# Top 100 features per category – 24-month business-protected feature selection (Iteration 3)

*Written:* 8 Dec 2026.
*Data file:* `.../combined_2026_11_26_full/modelling/all_hcps_top1500_from_all_hcps_24_train_months/features_top100_per_category.csv` (749 rows). It was made by the model data step of the Iteration 3 job (523043400854644) on 7 Dec 2026.
*Source ranking:* feature selection run of 26 Nov data, single model, 24 training months, business-protected, ranked by average importance (mean absolute SHAP) on the test months. 11,179 real features ranked; shadow (random) features left out.

## What the file is
* For each feature category, the 100 most important features (fewer when a category has fewer features).
* For each feature: its rank inside the category and overall, its importance overall and separately for writers and non-writers, its tier (strong / moderate / weak / noise), whether it is business-protected, whether it made the **top 1,500 used by the Iteration 3 model**, its definition and the notebook that builds it.
* The model itself uses the overall top 1,500 (file `top1500_features_shap.csv` in the same folder), not a fixed number per category. The per-category file shows how each data source is represented.

## Summary by category

| Category | Features listed | In the top 1,500 | Best overall rank | Most important feature (plain language) |
| --- | --- | --- | --- | --- |
| Promotional – personal (rep calls) | 100 | 39 | 1 | Days since the doctor's last rep interaction |
| Claims | 100 | 100 | 2 | Running total of patients the doctor started on Kerendia |
| Rx market | 100 | 100 | 4 | Kerendia new prescriptions in the last 12 months |
| Veeva Link | 84 | 12 | 7 | How recent the doctor's Veeva Link score is |
| Promotional – non-personal (digital, DTC) | 100 | 36 | 8 | Kerendia branded search impressions in the doctor's state (last 3 months, per 1,000 adults) |
| Static HCP (doctor profile, territory, practice) | 100 | 71 | 12 | Share of Hispanic population in the territory |
| Patient events | 100 | 100 | 41 | Patients the doctor prescribed lisinopril / hydrochlorothiazide in the last year |
| Derived in combine (calendar) | 3 | 3 | 89 | Months since the Kerendia launch |
| Market access (copay / free trial) | 62 | 0 | 2,331 | Copay-card fills in the last 3 months |
| **Total** | **749** | **461** | | |

## What it means
* **Claims, Rx market and patient events are fully in the model:** all 100 listed features of each are in the top 1,500. These sources carry most of the signal (current and past Kerendia use, market prescribing, patient mix).
* **Rep activity matters most at the top:** the single most important feature is days since the last rep interaction, and recent call totals rank 25 and 29 overall. Only 39 of the top 100 rep features make the top 1,500; 65 of the 100 are in the noise tier.
* **Digital / DTC and Veeva Link add a few strong features each** (search impressions rank 8, Veeva score age rank 7) but most of their listed features are in the noise tier (72 of 100 and 76 of 84).
* **Doctor profile and territory features are well represented** (71 of 100), led by territory demographics, days since Entresto's loss of exclusivity, and co-located peers.
* **Market access is not in the model:** its best feature ranks 2,331, far below the top 1,500, and all 62 of its features are in the noise tier. Worth sharing with the market access owners; we have not checked whether this comes from the data itself or from how the features are built.
* **Business-protected features:** 2 of the 749 listed features are business-protected, both about spironolactone (share of patients started on spironolactone in the last 12 months, claims, rank 198; spironolactone new prescriptions in the last 12 months, Rx market, rank 384). Both are in the top 1,500.
* **Tiers in the list:** 342 strong, 95 moderate, 1 weak, 311 noise. Noise means the feature did not beat the random shadow features. All noise rows are in five categories: Veeva Link 76, digital / DTC 72, rep calls 65, market access 62, doctor profile 36. Claims, Rx market, patient events and calendar have no noise features in their top 100.

## How to use it
* To explain the model to the business by data source, use the summary table above.
* To check one feature, filter the CSV by FEATURE and read its rank, tier, definition and source notebook.
* To see which features the model really uses, filter `IN_TOP_1500 = true` or use `top1500_features_shap.csv`.
