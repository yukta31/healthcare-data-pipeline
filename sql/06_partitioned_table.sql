-- Partition by the date the data was loaded; cluster by common filters.
-- Note: partitioning on historical start_date failed because the BigQuery
-- sandbox expires partitions older than 60 days, so we use load_date instead.
CREATE OR REPLACE TABLE `triple-circle-516618-c7.healthcare.timely_care_partitioned`
PARTITION BY load_date
CLUSTER BY measure_id, facility_id
AS
SELECT
  *,
  CURRENT_DATE() AS load_date
FROM `triple-circle-516618-c7.healthcare.timely_care`;