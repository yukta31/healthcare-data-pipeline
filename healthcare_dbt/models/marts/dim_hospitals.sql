-- Hospital dimension: one row per hospital with a rating band for reporting
select
    facility_id,
    facility_name,
    city,
    state,
    hospital_type,
    hospital_ownership,
    has_emergency_services,
    overall_rating,
    case
        when overall_rating is null then 'Not rated'
        when overall_rating >= 4 then 'High (4-5 stars)'
        when overall_rating = 3 then 'Average (3 stars)'
        else 'Low (1-2 stars)'
    end as rating_band
from {{ ref('stg_hospitals') }}