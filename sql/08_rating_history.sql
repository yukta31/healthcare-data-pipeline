-- =====================================================================
-- Rating history analysis on the SCD Type 2 dimension
-- Table: healthcare_dbt.dim_hospitals_history (built by dbt)
-- =====================================================================


-- Query A: How many hospitals changed rating at least once (2023 to 2026)?
-- Result: 5,693 hospitals; 2,807 (49.3%) changed; 258 dropped out of CMS data
WITH per_hospital AS (
  SELECT
    facility_id,
    COUNT(*) AS versions,
    LOGICAL_OR(is_current) AS still_open
  FROM `triple-circle-516618-c7.healthcare_dbt.dim_hospitals_history`
  GROUP BY facility_id
)
SELECT
  COUNT(*) AS total_hospitals,
  COUNTIF(versions > 1) AS changed_at_least_once,
  ROUND(100 * COUNTIF(versions > 1) / COUNT(*), 1) AS pct_changed,
  COUNTIF(NOT still_open) AS dropped_out_of_cms_data
FROM per_hospital;


-- Query B: Hospitals whose star rating fell the most (first vs current version)
-- Result: several hospitals fell from 5 stars to 1
WITH first_v AS (
  SELECT facility_id, overall_rating AS first_rating
  FROM `triple-circle-516618-c7.healthcare_dbt.dim_hospitals_history`
  WHERE overall_rating IS NOT NULL
  QUALIFY ROW_NUMBER() OVER (PARTITION BY facility_id ORDER BY valid_from) = 1
),
current_v AS (
  SELECT facility_id, facility_name, state, overall_rating AS current_rating
  FROM `triple-circle-516618-c7.healthcare_dbt.dim_hospitals_history`
  WHERE is_current AND overall_rating IS NOT NULL
)
SELECT
  c.facility_name, c.state,
  f.first_rating, c.current_rating,
  c.current_rating - f.first_rating AS change
FROM current_v c
JOIN first_v f USING (facility_id)
WHERE c.current_rating < f.first_rating
ORDER BY change, c.state
LIMIT 20;


-- Query C: Across hospitals rated at both ends, how many improved, declined, or stayed the same?
-- Result: 853 improved, 899 declined, 1,414 unchanged
WITH first_v AS (
  SELECT facility_id, overall_rating AS first_rating
  FROM `triple-circle-516618-c7.healthcare_dbt.dim_hospitals_history`
  WHERE overall_rating IS NOT NULL
  QUALIFY ROW_NUMBER() OVER (PARTITION BY facility_id ORDER BY valid_from) = 1
),
current_v AS (
  SELECT facility_id, overall_rating AS current_rating
  FROM `triple-circle-516618-c7.healthcare_dbt.dim_hospitals_history`
  WHERE is_current AND overall_rating IS NOT NULL
)
SELECT
  COUNTIF(c.current_rating > f.first_rating) AS improved,
  COUNTIF(c.current_rating < f.first_rating) AS declined,
  COUNTIF(c.current_rating = f.first_rating) AS same
FROM current_v c
JOIN first_v f USING (facility_id);