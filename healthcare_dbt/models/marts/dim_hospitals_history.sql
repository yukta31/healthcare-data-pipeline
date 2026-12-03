-- SCD Type 2: one row per version of each hospital's star rating
with snaps as (
    select
        facility_id,
        initcap(facility_name) as facility_name,
        state,
        hospital_type,
        overall_rating,
        snapshot_date
    from {{ source('healthcare', 'hospital_snapshots') }}
),

flagged as (
    select
        *,
        lag(overall_rating) over (partition by facility_id order by snapshot_date) as prev_rating,
        lag(snapshot_date)  over (partition by facility_id order by snapshot_date) as prev_snapshot,
        max(snapshot_date)  over (partition by facility_id)                         as last_seen,
        max(snapshot_date)  over ()                                                 as latest_snapshot
    from snaps
),

versions as (
    -- keep the first appearance, and every snapshot where the rating changed
    select *
    from flagged
    where prev_snapshot is null
       or coalesce(cast(overall_rating as string), 'Not rated')
          != coalesce(cast(prev_rating as string), 'Not rated')
)

select
    facility_id,
    facility_name,
    state,
    hospital_type,
    overall_rating,
    snapshot_date as valid_from,
    coalesce(
        date_sub(lead(snapshot_date) over (partition by facility_id order by snapshot_date), interval 1 day),
        case when last_seen < latest_snapshot then last_seen end
    ) as valid_to,
    (lead(snapshot_date) over (partition by facility_id order by snapshot_date) is null
        and last_seen = latest_snapshot) as is_current
from versions