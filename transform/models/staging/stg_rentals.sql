-- Staging: one model per source table. Rename, type, normalize; no join.
-- Business keys: same rule as the vault (upper(trim(...))), applied once, here.
select
    rental_id,
    upper(trim(member_id))                         as member_id,
    upper(trim(bike_id))                           as bike_id,
    upper(trim(start_station_id))                  as start_station_id,
    upper(trim(end_station_id))                    as end_station_id,
    cast(started_at as {{ dbt.type_timestamp() }}) as started_at,
    cast(ended_at as {{ dbt.type_timestamp() }})   as ended_at,
    cast(price_paid as {{ dbt.type_numeric() }})   as price_paid
from {{ source('bronze', 'rentals') }}
