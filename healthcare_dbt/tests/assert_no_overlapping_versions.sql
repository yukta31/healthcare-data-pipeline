-- Fails if one hospital's versions overlap in time
select a.facility_id
from {{ ref('dim_hospitals_history') }} a
join {{ ref('dim_hospitals_history') }} b
  on a.facility_id = b.facility_id
 and a.valid_from < b.valid_from
 and (a.valid_to is null or a.valid_to >= b.valid_from)