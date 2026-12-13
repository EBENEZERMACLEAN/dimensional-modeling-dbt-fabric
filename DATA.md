# Données du projet — fiche et classification

**Origine** : 100 % synthétique, générée par `scripts/generate_data.py` (module M3, graine fixe : `42`). Aucune donnée réelle.
**Client fictif** : `Client Démo Mobilité` — traité comme un vrai client (confidentialité, minimisation, accès).

| Jeu de données | Emplacement | Classification | Données personnelles (fictives) | Versionné ? |
|---|---|---|---|---|
| Échantillon de démonstration | `samples/` | Interne | Non (ou pseudonymisées) | Oui (petit volume) |
| Données brutes générées | `data/raw/` | Confidentiel | Oui | Non (régénérées) |

**Classification** : Public · Interne · Confidentiel · Restreint.
**Règles** : seules les données « Public » ou « Interne » sont versionnées ; les colonnes personnelles sont masquées ou
pseudonymisées hors de la couche brute ; durée de conservation : données régénérables, supprimées en fin d'exercice.

## Colonnes personnelles (fictives) de la couche gold

| Table | Colonne | Nature | Classification |
|---|---|---|---|
| `gold.dim_member` | `pseudonymized_id` | Identifiant pseudonymisé (hachage salé de l'identifiant source) : donnée personnelle, pas anonyme | Confidentiel |
| `gold.dim_member` | `home_district` | Quasi-identifiant (croisé avec les trajets, il peut réidentifier un membre) | Confidentiel |
