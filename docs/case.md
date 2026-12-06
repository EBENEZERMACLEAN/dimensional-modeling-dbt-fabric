# Case — Client Démo Mobilité (fictitious)

> Résumé (FR) : énoncé du cas fictif modélisé dans ce dépôt. Aucune donnée ni aucun nom réel.

## Organization

A fictitious bike-sharing network in a mid-sized city: 300 stations, 4,000 bikes (classic and electric),
60,000 members. Small data team (3 people), reports in Power BI.

## Source systems

| Source | Content | Volume (order of magnitude) |
|---|---|---|
| Rental system | One record per rental: member, bike, start station, end station, start and end date-time, price paid | 2.5 million rentals per year |
| Subscription system | Members (name, email, phone, home district, date of birth), plans (monthly or annual, price), subscriptions (member, plan, start date, end date, amount) | 60,000 members |
| Maintenance tool | Interventions: bike, technician, date, type (repair, inspection), duration, parts cost, place (station or central workshop) | 15,000 interventions per year |
| Mobile app (in 6 months) | Member profile: nickname, preferred language, notification consent | — |

## Business questions (v1)

1. Rentals, ride duration and rental revenue per station, day, hour, bike type and member segment.
2. Monthly subscription revenue, new subscribers and churn, per plan.
3. Breakdowns per 1,000 rentals, per bike model (requires the maintenance process).

## Constraints

- Personal data (name, email, phone, date of birth) is Confidential (Quebec Law 25): it never reaches the gold layer;
  members are identified there by a pseudonymized key only.
- Gold layer: Kimball star schemas, consumed by Power BI.
