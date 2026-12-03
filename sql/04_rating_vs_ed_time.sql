WITH ed_times AS (
  SELECT facility_id, AVG(score) AS ed_minutes
  FROM `triple-circle-516618-c7.healthcare.timely_care`
  WHERE measure_id = 'OP_18b' AND score IS NOT NULL
  GROUP BY facility_id
),
rated AS (
  SELECT facility_id, overall_rating
  FROM `triple-circle-516618-c7.healthcare.hospitals`
  WHERE overall_rating IS NOT NULL
)
SELECT
  r.overall_rating AS star_rating,
  COUNT(*) AS hospitals,
  ROUND(AVG(e.ed_minutes), 1) AS avg_ed_minutes
FROM rated r
JOIN ed_times e ON r.facility_id = e.facility_id
GROUP BY star_rating
ORDER BY star_rating;