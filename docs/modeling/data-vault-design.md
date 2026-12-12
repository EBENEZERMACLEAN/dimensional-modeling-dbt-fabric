# Data Vault 2.0 design (silver layer)

> Résumé (FR) : la couche argent (silver) du cas, modélisée en Data Vault 2.0 : hubs (clés métier), links (relations),
> satellites (attributs historisés). Les étoiles Kimball de la couche or (gold) en sont dérivées.

![Data Vault 2.0 (logical model)](data-vault.png)

## Hubs and business keys

| Hub | Business key | Source system |
|---|---|---|
| hub_member | member_id | Subscription system, rental system |
| hub_bike | bike_id | Rental system (fleet registry: assumption) |
| hub_station | station_id | Rental system |
| hub_plan | plan_id | Subscription system |

| Link | Hubs | Dependent child key | Hash key input (in this order) |
|---|---|---|---|
| link_rental | member, bike, station (start), station (end) | rental_id | member_id, bike_id, start station_id, end station_id, rental_id |
| link_subscription | member, plan | subscription_id | member_id, plan_id, subscription_id |

Only completed rentals are loaded: a rental enters `link_rental` once the bike is returned, so the end station and
the end date-time are always known.

## Hash key rule (written once, applied by every load)

- **Normalization**: each business key part is cast to text, trimmed, then upper-cased (`upper(trim(x))`). A part
  that is NULL or empty after trimming is replaced by `-1`
- **Composite keys**: the normalized parts are joined with the separator `||`, in the order given in the link table
  above. The order never changes once data is loaded
- **Algorithm and format**: SHA-256 over the UTF-8 bytes, stored as 64 lowercase hex characters (`varchar(64)`).
  DuckDB: `sha256(x)`. Fabric Warehouse: `lower(convert(varchar(64), hashbytes('SHA2_256', x), 2))`, with `x` in
  `varchar` (UTF-8), never `nvarchar` (UTF-16 gives a different hash)
- **Hashdiff**: same algorithm and separator over the satellite's descriptive columns, in the order of the table.
  Values are trimmed but keep their case, so a corrected spelling creates a new version. Dates are written
  `YYYY-MM-DD`, date-times `YYYY-MM-DD HH:MI:SS`, amounts with 2 decimals, so both engines hash the same text

## Satellite split

| Satellite | Parent | Source | Why separate |
|---|---|---|---|
| sat_member_pii | hub_member | Subscription system | **Confidential** (name, email, phone, date of birth): restricted access and its own purge |
| sat_member_profile | hub_member | Subscription system | Analytical attribute (home district), tracked as SCD type 2 in gold |
| sat_bike | hub_bike | Fleet registry (assumption) | Separate source, changes rarely |
| sat_station | hub_station | Rental system | Station reference data, changes rarely |
| sat_plan | hub_plan | Subscription system | Plan catalog (name, type, list price), changes rarely |
| sat_rental | link_rental | Rental system | Transaction details: one row per rental, a new one only if the source corrects it |
| sat_subscription | link_subscription | Subscription system | Subscription dates and amount paid |

- **Confidential satellite**: `sat_member_pii`. Only the data engineering role that runs the loads and the purge can
  read it. Analysts, the gold layer and Power BI never read it: `dim_member` is built from `hub_member` and
  `sat_member_profile` only
- **Pseudonymization**: the gold member key is a salted hash of `member_id`. The salt lives in Azure Key Vault, never
  in the repository
- **End of purpose (Law 25)**: when a member closes their account and the retention period ends (to be confirmed with
  the client), every row of `sat_member_pii` for that `hk_member` is deleted. This is the only exception to the
  insert-only rule. The hub and the other satellites stay, so past rentals and subscriptions remain countable without
  identifying anyone

## From vault to stars

| Gold table | Fed by |
|---|---|
| dim_date | Generated calendar (no vault table) |
| dim_time_of_day | Generated, 24 hours (no vault table) |
| dim_station | hub_station + sat_station (current version) |
| dim_bike | hub_bike + sat_bike (current version) |
| dim_plan | hub_plan + sat_plan (current version, `list_price` → `plan_price`) |
| dim_member | hub_member + sat_member_profile (home district) + link_subscription, sat_subscription and sat_plan (plan type), as SCD type 2. Never sat_member_pii |
| fact_rental | link_rental (member, bike, start and end station) + sat_rental (date and time keys and `ride_duration_min` from `start_dts` and `end_dts`, `price_paid` → `rental_revenue`) |
| fact_subscription_month | link_subscription + sat_subscription (active months from `start_date` and `end_date`, `amount_paid` spread over the months) + sat_plan (plan type, to spread annual plans over 12 months) |

Source of the diagram: [data-model/data-vault/vault.dbml](../../data-model/data-vault/vault.dbml).
