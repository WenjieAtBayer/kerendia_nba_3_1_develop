-- NBA 3.1 ops: approve the Pending control_dates row, optionally overriding its dates
-- (Task 8; table names and date rules generated from 00_config sections 3 and 9).
-- How to use:
--   1. Review the run on the dashboard "NBA 3.1 Ops - Control Dates Approval" (dates per family and freshness).
--   2. Enter the run_id shown there (YYYYMMDD).
--   3. Optional date override (leave blank to keep the dates on the dashboard):
--        prediction_month  = first day of the month to predict, YYYY-MM-01
--        promo_offset_days = promotional anchor day, 1-28
--      Every family's lookback start, lookback end and anchor date (and cohort_cutoff) is recomputed from them
--      with the same rules as 00_config family_dates(): claims, MMIT and Veeva Link end on the LAST day of the
--      month 2 months before the prediction month (offset 0) and their anchor date is the day after (first of the
--      next month); cohort_cutoff = that lookback end (CUTOFF_DATE_TS, last date of claims data). Promotional ends on day
--      promo_offset_days of the month before, and its anchor date is that end date.
--   4. Run ALL statements.
-- Statement 1 stops with an error (and nothing is updated) if the run is not the latest run, is not Pending,
-- has no freshness check, has a FAIL freshness result, or an override value is invalid. WARN results are allowed.
-- With an override, the freshness check is repeated on the approved dates by 05_approval_check before the run.

SELECT CASE
  WHEN trim(:run_id) NOT RLIKE '^[0-9]{8}$'
    THEN raise_error('run_id must be YYYYMMDD')
  WHEN trim(:run_id) <> (SELECT max(run_id) FROM `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`control_dates`)
    THEN raise_error(concat('run_id is not the latest run; latest is ', (SELECT max(run_id) FROM `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`control_dates`)))
  WHEN NOT EXISTS (SELECT 1 FROM `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`control_dates` WHERE run_id = trim(:run_id) AND status = 'Pending')
    THEN raise_error('run_id has no Pending row (already Approved, Done or Failed)')
  WHEN NOT EXISTS (SELECT 1 FROM `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`data_availability_check` WHERE run_id = trim(:run_id))
    THEN raise_error('run_id has no freshness check rows; re-run the date approval job')
  WHEN EXISTS (SELECT 1 FROM `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`data_availability_check` WHERE run_id = trim(:run_id) AND status = 'FAIL')
    THEN raise_error('run_id has FAIL freshness results; see the dashboard')
  WHEN nullif(trim(:prediction_month), '') IS NOT NULL AND (try_to_date(nullif(trim(:prediction_month), ''), 'yyyy-MM-dd') IS NULL OR day(try_to_date(nullif(trim(:prediction_month), ''), 'yyyy-MM-dd')) <> 1)
    THEN raise_error('prediction_month must be the first day of a month, YYYY-MM-01 (or blank)')
  WHEN nullif(trim(:promo_offset_days), '') IS NOT NULL AND coalesce(try_cast(nullif(trim(:promo_offset_days), '') AS INT) NOT BETWEEN 1 AND 28, true)
    THEN raise_error('promo_offset_days must be a whole number 1-28 (or blank)')
  WHEN nullif(trim(:prediction_month), '') IS NULL AND nullif(trim(:promo_offset_days), '') IS NULL
    THEN 'OK: approving ' || trim(:run_id) || ' with the dates on the dashboard'
  ELSE 'OK: approving ' || trim(:run_id) || ' with overridden dates (freshness re-checked by 05_approval_check)'
END AS approval_check;

MERGE INTO `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`control_dates` t
USING (
  SELECT run_id, pm AS prediction_month,
    add_months(add_months(pm, -2), -11) AS claims_lookback_start,
    last_day(add_months(pm, -2)) AS claims_lookback_end,
    date_add(last_day(add_months(pm, -2)), 1) AS claims_anchor_date,
    CAST(0 AS INT) AS claims_offset_days,
    add_months(make_date(year(add_months(pm, -1)), month(add_months(pm, -1)), off), -12) AS promotional_lookback_start,
    make_date(year(add_months(pm, -1)), month(add_months(pm, -1)), off) AS promotional_lookback_end,
    make_date(year(add_months(pm, -1)), month(add_months(pm, -1)), off) AS promotional_anchor_date,
    CAST(off AS INT) AS promotional_offset_days,
    add_months(add_months(pm, -2), -11) AS mmit_lookback_start,
    last_day(add_months(pm, -2)) AS mmit_lookback_end,
    date_add(last_day(add_months(pm, -2)), 1) AS mmit_anchor_date,
    CAST(0 AS INT) AS mmit_offset_days,
    add_months(add_months(pm, -2), -11) AS veeva_link_lookback_start,
    last_day(add_months(pm, -2)) AS veeva_link_lookback_end,
    date_add(last_day(add_months(pm, -2)), 1) AS veeva_link_anchor_date,
    CAST(0 AS INT) AS veeva_link_offset_days,
    last_day(add_months(pm, -2)) AS cohort_cutoff
  FROM (
    SELECT run_id,
      coalesce(try_to_date(nullif(trim(:prediction_month), ''), 'yyyy-MM-dd'), prediction_month) AS pm,
      coalesce(try_cast(nullif(trim(:promo_offset_days), '') AS INT), promotional_offset_days) AS off
    FROM `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`control_dates`
    WHERE run_id = trim(:run_id) AND status = 'Pending')
) s
ON t.run_id = s.run_id AND t.status = 'Pending'
WHEN MATCHED THEN UPDATE SET
    t.prediction_month = s.prediction_month,
    t.claims_lookback_start = s.claims_lookback_start,
    t.claims_lookback_end = s.claims_lookback_end,
    t.claims_anchor_date = s.claims_anchor_date,
    t.claims_offset_days = s.claims_offset_days,
    t.promotional_lookback_start = s.promotional_lookback_start,
    t.promotional_lookback_end = s.promotional_lookback_end,
    t.promotional_anchor_date = s.promotional_anchor_date,
    t.promotional_offset_days = s.promotional_offset_days,
    t.mmit_lookback_start = s.mmit_lookback_start,
    t.mmit_lookback_end = s.mmit_lookback_end,
    t.mmit_anchor_date = s.mmit_anchor_date,
    t.mmit_offset_days = s.mmit_offset_days,
    t.veeva_link_lookback_start = s.veeva_link_lookback_start,
    t.veeva_link_lookback_end = s.veeva_link_lookback_end,
    t.veeva_link_anchor_date = s.veeva_link_anchor_date,
    t.veeva_link_offset_days = s.veeva_link_offset_days,
    t.cohort_cutoff = s.cohort_cutoff,
    t.status = 'Approved',
    t.updated_at = from_utc_timestamp(current_timestamp(), 'America/New_York');

SELECT run_id, status, prediction_month, cohort_cutoff, family, lookback_start, lookback_end, anchor_date, offset_days, updated_at
FROM `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`control_dates`
LATERAL VIEW stack(4, 'claims', claims_lookback_start, claims_lookback_end, claims_anchor_date, claims_offset_days, 'promotional', promotional_lookback_start, promotional_lookback_end, promotional_anchor_date, promotional_offset_days, 'mmit', mmit_lookback_start, mmit_lookback_end, mmit_anchor_date, mmit_offset_days, 'veeva_link', veeva_link_lookback_start, veeva_link_lookback_end, veeva_link_anchor_date, veeva_link_offset_days) x AS family, lookback_start, lookback_end, anchor_date, offset_days
WHERE run_id = trim(:run_id);