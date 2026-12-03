-- Hospitals whose ER time is unusually slow compared with their own state
WITH ed AS (
  SELECT
    h.state,
    h.facility_name,
    h.hospital_type,
    c.score AS ed_minutes
  FROM `triple-circle-516618-c7.healthcare.timely_care` c
  JOIN `triple-circle-516618-c7.healthcare.hospitals` h
    ON c.facility_id = h.facility_id
  WHERE c.measure_id = 'OP_18b'
    AND c.score IS NOT NULL
)
SELECT
  state,
  facility_name,
  hospital_type,
  ed_minutes,
  ROUND(AVG(ed_minutes) OVER (PARTITION BY state), 1) AS state_avg_minutes,
  ROUND(
    (ed_minutes - AVG(ed_minutes) OVER (PARTITION BY state))
    / NULLIF(STDDEV(ed_minutes) OVER (PARTITION BY state), 0)
  , 2) AS z_score
FROM ed
QUALIFY z_score >= 2
ORDER BY z_score DESC;