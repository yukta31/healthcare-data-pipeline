-- Fails if any hospital has more than one current version
select facility_id, count(*) as current_versions
from {{ ref('dim_hospitals_history') }}
where is_current
group by facility_id
having count(*) > 1