-- Staging: one model per source table. Rename, type, normalize; no join.
select
    subscription_id,
    upper(trim(member_id))                          as member_id,
    upper(trim(plan_code))                          as plan_code,
    cast(start_date as date)                        as start_date,
    cast(nullif(end_date, '') as date)              as end_date,
    cast(amount_paid as {{ dbt.type_numeric() }})   as amount_paid
from {{ source('bronze', 'subscriptions') }}
