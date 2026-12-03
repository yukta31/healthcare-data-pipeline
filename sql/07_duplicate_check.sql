-- Idempotency check: each record key should appear exactly once.
-- Expected result: no rows (0 duplicates), even after running incremental_load.py twice.
SELECT facility_id, measure_id, start_date, COUNT(*) AS copies
FROM `triple-circle-516618-c7.healthcare.timely_care_partitioned`
GROUP BY facility_id, measure_id, start_date
HAVING COUNT(*) > 1;