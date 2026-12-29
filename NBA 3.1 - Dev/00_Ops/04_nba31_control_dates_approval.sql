-- NBA 3.1 ops: approve the Pending control_dates row (Task 8; table names generated from 00_config).
-- How to use:
--   1. Review the run on the dashboard "NBA 3.1 Ops - Control Dates Approval" (dates per family and freshness).
--   2. Enter the run_id shown there (YYYYMMDD) in the run_id parameter and run ALL statements.
--   3. To change dates, do NOT edit them here: re-run the date approval job with RUN_DATE or PREDICTION_MONTH.
-- Statement 1 stops with an error (and nothing is updated) if the run is not the latest run, is not Pending,
-- has no freshness check, or has a FAIL freshness result. WARN results (known non-blocking sources) are allowed.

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
  ELSE 'OK: approving ' || trim(:run_id)
END AS approval_check;

UPDATE `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`control_dates`
SET status = 'Approved',
    updated_at = from_utc_timestamp(current_timestamp(), 'America/New_York')
WHERE run_id = trim(:run_id) AND status = 'Pending';

SELECT run_id, status, prediction_month, claims_lookback_start, claims_lookback_end,
       promotional_lookback_start, promotional_lookback_end, promotional_offset_days, updated_at
FROM `ph-com-ai-us-prod-catalog-2553213839599380`.`kerendia_nba_3_1_ops`.`control_dates`
WHERE run_id = trim(:run_id);