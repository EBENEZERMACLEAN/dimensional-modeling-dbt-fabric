# dimensional-modeling-dbt-fabric

> Résumé (FR) : un même cas fictif (réseau de vélos en libre-service, Client Démo Mobilité) modélisé en étoile Kimball
> puis en Data Vault 2.0, transformé avec dbt (DuckDB en local, puis Fabric). Données 100 % synthétiques.

Documentation in English; French summaries where useful.

## Context and problem

Fictitious bike-sharing network (Client Démo Mobilité): sources, business questions and constraints in [docs/case.md](docs/case.md).

## Architecture diagram

To be completed.

## Design choices and ADRs

Kimball star schemas for the gold layer: [bus matrix](docs/modeling/bus-matrix.md), [four-step design](docs/modeling/kimball-design.md), [logical model in DBML](data-model/kimball/star.dbml), [physical model for DuckDB](data-model/kimball/ddl/gold_star_duckdb.sql). Data Vault 2.0 for the silver layer: [design rules](docs/modeling/data-vault-design.md), [logical model in DBML](data-model/data-vault/vault.dbml). Approach per layer: [ADR-001](docs/adr/ADR-001-modeling-approach-per-layer.md).

## Step-by-step deployment

To be completed (module M3: dbt on DuckDB, local only).

## Data

100% synthetic data, fictitious client. Classification and rules: [DATA.md](DATA.md).

## Results and screenshots

To be completed.

## What I would do in production

To be completed.

## AI assistance

To be completed: tools used and scope (declared in each pull request).

## License

MIT — see [LICENSE](LICENSE).
