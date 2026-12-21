-- Staging: one model per source table. Rename, type, normalize; no join.
select
    upper(trim(station_id))                        as station_id,
    station_name,
    district,
    cast(dock_count as {{ dbt.type_int() }})       as dock_count
from {{ source('bronze', 'stations') }}
