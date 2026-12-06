# Kimball four-step design

> Résumé (FR) : les deux premières étoiles du cas, conçues avec le processus en 4 étapes de Kimball
> (processus d'affaires, grain, dimensions, faits).

![Kimball star schemas (logical model)](kimball-star.png)
## Star 1 — Rentals

1. **Business process**: Rentals
2. **Grain** (one sentence): One rental for one bike
3. **Dimensions** (with roles):
     - `dim_date` (start date/end date): roles `start_date_key`, `end_date_key`
     - `dim_time_of_day` (start time/end time): roles `start_time_key`, `end_time_key`
     - `dim_member`: pseudonymized member, plan type (SCD type 2), home district (SCD type 2)
     - `dim_bike`: bike_type, bike_model
     - `dim_station` (start station/end station): roles `start_station_key`, `end_station_key`
     - Degenerate dimension: `rental_id` (the source rental number)
4. **Facts** (with additivity: additive, semi-additive or non-additive):
     - `rental_count`: additive
     - `ride_duration_min`: additive<br>Each started minute counts in full (12 min 05 s = 13 min)
     - `rental_revenue`: additive

## Star 2 — Subscriptions (monthly snapshot)

1. **Business process**: Subscriptions
2. **Grain** (one sentence): One row per member per month, for every month in which the member holds an active
   subscription, plus the month in which they churn
3. **Dimensions**:
     - `dim_date`: `snapshot_month_key` (pointing to the last day of the month)
     - `dim_member`: pseudonymized member
     - `dim_plan`: monthly, annual<br>The plan is the one active on the last day of the month, or the last plan held for a member who churns that month
4. **Facts** (with additivity):
     - `monthly_subscription_revenue`: additive<br>Annual plans are spread evenly over 12 months
     - `active_subscribers`: semi-additive<br>1 if active on the last day of the month, not summable across months
     - `active_at_start_of_month`: semi-additive<br>1 if active on the last day of the previous month
     - `new_subscribers`: additive<br>1 in the month of the first subscription ever
     - `reactivated_subscribers`: additive<br>1 in the month a former member returns after the grace period
     - `churned_subscribers`: additive<br>1 in the month the member churns
     - `churn_rate`: non-additive (ratio)<br>Calculated in Power BI, not stored :
       `DIVIDE([churned_subscribers], [active_at_start_of_month])`

### Subscriber status rules

The grace period is 30 days (to be confirmed with the business)

| Status | Rule |
|---|---|
| New | The member takes out their first subscription ever |
| Reactivated | The member had a subscription before, and the new one starts 30 days or more after the previous one ended |
| Renewal | The new subscription starts less than 30 days after the previous one ended. Plan changes fall here too. This counts as neither new nor churn |
| Churned | The member was active at the start of the month, is not active at the end of it, and does not renew within the grace period |

*A member who cancels and subscribes again a few months later is therefore reactivated, not new. Because churn depends
on the grace period, a month's snapshot is only final once the 30 days after its end have passed.*

## Design decisions

- The rental number stays in the rental fact as the degenerate dimension `rental_id`. The subscription number is left
  out of the snapshot because a member can hold two subscriptions in the same month
- `dim_member` tracks plan type and home district as SCD type 2, so each rental is reported with the member's segment
  at the time of the rental
- Annual plan revenue is spread over 12 months to keep monthly revenue comparable and additive
- The churn rate is not stored. The fact keeps its numerator and denominator as additive counts, and Power BI
  calculates the ratio
- Personal data never reaches the gold layer. Members are identified there only by a pseudonymized key
- Assumption: business question 3 requires a bike model, which no source provides. We assume a fleet registry
  (bike ID, model, type, commissioning date), to be confirmed with the client. Without it, question 3 is out of
  scope for v1

Source of the diagram: [data-model/kimball/star.dbml](../../data-model/kimball/star.dbml).
