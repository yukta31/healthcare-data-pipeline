-- One row per hospital + measure + reporting period
select
    facility_id,
    measure_id,
    measure_name,
    condition,
    score,
    score_raw,
    sample_size,
    start_date,
    end_date,
    load_date
from {{ source('healthcare', 'timely_care_partitioned') }}