-- ER performance fact: median minutes in the ED before leaving (measure OP_18b)
select
    c.facility_id,
    c.start_date,
    c.end_date,
    c.score as ed_minutes,
    c.sample_size
from {{ ref('stg_timely_care') }} c
where c.measure_id = 'OP_18b'
  and c.score is not null