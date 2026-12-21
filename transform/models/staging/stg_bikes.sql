-- Staging: one model per source table. Rename, type, normalize; no join.
select
    upper(trim(bike_id))                           as bike_id,
    lower(trim(bike_type))                         as bike_type,
    bike_model
from {{ source('bronze', 'bikes') }}
