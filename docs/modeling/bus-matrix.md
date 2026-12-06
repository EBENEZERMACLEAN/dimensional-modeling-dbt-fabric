# Enterprise data warehouse bus matrix

> Résumé (FR) : processus d'affaires en lignes, dimensions en colonnes ; une dimension cochée dans plusieurs lignes
> doit être conforme (mêmes clés, mêmes libellés).

| Business process | Grain (one row = …) | Date | Time of day | Member | Bike | Station | Plan | Technician |
|---|---|---|---|---|---|---|---|---|
| Rentals | One rental for one bike | X (role) | X (role) | X | X | X (role) | | |
| Subscriptions (monthly snapshot) | One month for one member | X | | X | | | X | |
| Bike maintenance | One intervention on one bike | X | | | X | X | | X |

`X (role)`: the dimension plays several roles in the process (rentals: start and end date, time and station).
For bike maintenance, the source only provides a date (no time), and the place is either a station or the central workshop.

## Conformed dimensions

- **Date** - Ex: Maintenance interventions per 1,000 rentals, month over month
- **Member** - Ex: Average number of rides before cancellation
- **Bike** - Ex: MTBF expressed in rides
- **Station** - Ex: Interventions per 1,000 rentals per station

## Delivery order

1. Rentals
     - Process with the most business value
     - Process that generates the most conformed dimensions, which can then be reused by the other processes
2. Subscriptions
     - Quick win since it mostly reuses conformed dimensions generated for process 1
     - Business value is also high, as it adds the financial picture
3. Bike maintenance
     - Relies on Rentals to deliver its added business value (e.g. breakdowns per 1,000 rentals per bike model)
     - Lower priority for v1, and integrates a separate smaller source (15,000 interventions per year)
