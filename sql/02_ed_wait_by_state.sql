-- Average ER time by state, one row per hospital
WITH ed_times AS (
  SELECT facility_id, AVG(score) AS ed_minutes
  FROM `triple-circle-516618-c7.healthcare.timely_care`
  WHERE measure_id = 'OP_18b'
    AND score IS NOT NULL
  GROUP BY facility_id
)
SELECT
  h.state,
  COUNT(DISTINCT e.facility_id) AS hospitals_reporting,
  ROUND(AVG(e.ed_minutes), 1) AS avg_ed_minutes
FROM ed_times e
JOIN `triple-circle-516618-c7.healthcare.hospitals` h
  ON e.facility_id = h.facility_id
GROUP BY h.state
HAVING COUNT(DISTINCT e.facility_id) >= 10
ORDER BY avg_ed_minutes DESC;