-- One row per hospital, cleaned names and types
select
    facility_id,
    initcap(facility_name)           as facility_name,
    initcap(city)                    as city,
    state,
    zip_code,
    hospital_type,
    hospital_ownership,
    emergency_services               as has_emergency_services,
    overall_rating
from {{ source('healthcare', 'hospitals') }}