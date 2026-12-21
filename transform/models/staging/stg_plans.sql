-- Staging: one model per source table. Rename, type, normalize; no join.
select
    upper(trim(plan_code))                         as plan_code,
    plan_label,
    lower(trim(plan_type))                         as plan_type,
    cast(list_price as {{ dbt.type_numeric() }})   as list_price
from {{ source('bronze', 'plans') }}
