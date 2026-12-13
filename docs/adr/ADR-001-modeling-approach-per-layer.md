# ADR-001 — Modeling approach per layer: Data Vault 2.0 in silver, Kimball stars in gold

> Résumé (FR) : la couche argent (silver) est modélisée en Data Vault 2.0 pour absorber les sources et l'historique,
> la couche or (gold) en étoiles Kimball pour Power BI. Les étoiles sont dérivées du vault et reconstructibles.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-12 |
| Decision makers | Data architect (author), data team lead (reviewer) |
| Related | Constraints and sources: [case](../case.md#constraints) · Personal data: [DATA.md](../../DATA.md) · Silver: [Data Vault design](../modeling/data-vault-design.md), [vault.dbml](../../data-model/data-vault/vault.dbml) · Gold: [bus matrix](../modeling/bus-matrix.md), [Kimball design](../modeling/kimball-design.md), [star.dbml](../../data-model/kimball/star.dbml), [DuckDB DDL](../../data-model/kimball/ddl/gold_star_duckdb.sql) |
| Supersedes / Superseded by | — |

## Context and problem

The fictitious bike-sharing network has three source systems today (rentals, subscriptions, maintenance), a fourth
one in six months (mobile app) and an assumed fleet registry that is not confirmed yet. We need one modeling approach
per layer of the medallion architecture (bronze holds raw source copies and is not modeled): silver must integrate the
sources and keep their history, gold must serve Power BI.

Forces at play:

- **Consumption**: Power BI expects star schemas (fewer joins, clear filter direction, additive facts)
- **Source change**: a new source and an unconfirmed one are coming, and adding them should not force a rebuild of gold
- **History and audit**: SCD type 2 on `dim_member` and late source corrections require a complete, insert-only history
- **Personal data (Law 25)**: personal data never reaches gold, and must be purged at end of purpose without losing
  past rentals and subscriptions
- **Team and cost**: 3 people, dbt on DuckDB locally, then Fabric. Every extra table is code to test and maintain
- **Portability**: the same keys must be computed identically on DuckDB and Fabric Warehouse

## Options considered

### Option A — Kimball stars only (silver = cleaned staging, gold = stars)

- **Pros**:
  - Fewest tables and dbt models
  - One approach for a small team to learn
  - Fastest path to the first report
- **Cons**:
  - History lives only in SCD type 2 dimensions, so a redesign of a dimension or a missed change cannot be replayed
  - Each new source (mobile app, fleet registry) changes conformed dimensions directly
  - Personal data and analytical attributes share the same tables, so the Law 25 purge touches gold

### Option B — Data Vault 2.0 end to end (Power BI reads the raw or business vault)

- **Pros**:
  - One model
  - Full history and audit trail everywhere
  - New sources only add satellites
- **Cons**:
  - Power BI would have to join hubs, links and satellites and pick the current version itself
  - No additive facts or conformed dimensions for analysts
  - Poor model performance and DAX complexity
  - Personal data sits one join away from reports

### Option C — Data Vault 2.0 in silver, Kimball stars in gold (derived from the vault)

- **Pros**:
  - Each layer does what it is good at: the vault absorbs sources and history, the stars serve reporting
  - Gold can be rebuilt from silver at any time
  - A new source is a new satellite on an existing hub
  - Personal data is isolated in `sat_member_pii` and never read by gold
- **Cons**:
  - Two approaches to master
  - More tables (4 hubs, 2 links, 7 satellites, then 8 gold tables)
  - A strict hash key rule to keep identical across engines
  - Data is stored twice

## Decision

**Option C**: silver is modeled in Data Vault 2.0 and gold in Kimball star schemas, each gold table being derived
from hubs, links and satellites (mapping in [From vault to stars](../modeling/data-vault-design.md#from-vault-to-stars)).

It is the only option that meets the three hard forces at once: stars for Power BI, an insert-only history that
supports SCD type 2 and source corrections, and a separate confidential satellite that lets the Law 25 purge happen in
silver without touching gold. The extra cost of option C is accepted because sources will change (mobile app, fleet
registry), which is exactly the case where Data Vault pays off.

Rule of thumb kept for future processes (e.g. bike maintenance):

| Situation | Approach |
|---|---|
| Integrating sources, keeping history, handling sources that change or arrive late | Data Vault 2.0 (silver) |
| Answering business questions in Power BI, with additive facts and conformed dimensions | Kimball star (gold) |
| A single stable source, no history need, short-lived report | Kimball only can be enough, recorded in a new ADR |

## Consequences and trade-offs

- **Easier**:
  - Adding the mobile app source (new satellite on `hub_member`)
  - Confirming or dropping the fleet registry (`sat_bike` only)
  - Rebuilding or redesigning a star without reloading sources
  - Proving where a gold figure comes from
  - Purging personal data (`sat_member_pii` rows only, the only exception to insert-only)
- **Harder or more expensive**:
  - Roughly twice as many dbt models and tests
  - The hash key rule (normalization, separator, SHA-256 in lowercase hex, `varchar` not `nvarchar` on Fabric) must
    be applied by every load and tested on both engines
  - The team must learn Data Vault loading patterns
- **Accepted**:
  - Duplicated storage between silver and gold
  - Gold is a derived layer, so a vault load error reaches reports at the next build
  - The monthly subscription snapshot is only final 30 days after month end (grace period)

## Confidence level

**Medium-high.** The approach is standard for medallion architectures and fits the forces above, but it has not been
built and run yet (module M3, dbt on DuckDB).

We would revisit this decision if:

- the mobile app source is cancelled and the sources stay stable, so the vault no longer pays for its cost
- the team cannot maintain the vault loads alongside the gold models
- hash keys cannot be made identical on DuckDB and Fabric, or vault joins are too slow on Fabric

Append-only: this ADR is never edited once accepted. A new ADR supersedes it.
