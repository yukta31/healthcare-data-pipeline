-- The 3 hospitals with the shortest ER time in each state
SELECT
  h.state,
  h.facility_name,
  h.overall_rating,
  c.score AS ed_minutes,
  ROW_NUMBER() OVER (PARTITION BY h.state ORDER BY c.score ASC) AS rank_in_state
FROM `triple-circle-516618-c7.healthcare.timely_care` c
JOIN `triple-circle-516618-c7.healthcare.hospitals` h
  ON c.facility_id = h.facility_id
WHERE c.measure_id = 'OP_18b'
  AND c.score IS NOT NULL
QUALIFY rank_in_state <= 3
ORDER BY h.state, rank_in_state;