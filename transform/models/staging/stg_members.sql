-- Staging: one model per source table. Rename, type, normalize; no join.
-- Names, email, phone and birth date stay in bronze: nothing downstream needs them
-- (minimization, Quebec Law 25, DATA.md). Only the business key and analytical attributes go on.
select
    upper(trim(member_id))                         as member_id,
    home_district,
    cast(signup_date as date)                      as signup_date
from {{ source('bronze', 'members') }}
