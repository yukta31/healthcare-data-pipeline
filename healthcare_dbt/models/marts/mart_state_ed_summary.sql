-- State-level ER summary joining facts to the hospital dimension
select
    h.state,
    count(distinct f.facility_id)              as hospitals_reporting,
    round(avg(f.ed_minutes), 1)                as avg_ed_minutes,
    round(min(f.ed_minutes), 1)                as fastest_ed_minutes,
    round(max(f.ed_minutes), 1)                as slowest_ed_minutes,
    countif(h.rating_band = 'High (4-5 stars)') as high_rated_hospitals
from {{ ref('fct_ed_wait_times') }} f
join {{ ref('dim_hospitals') }} h
  on f.facility_id = h.facility_id
group by h.state