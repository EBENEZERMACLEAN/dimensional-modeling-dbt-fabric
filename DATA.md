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

## Colonnes des données brutes (`data/raw/`, générées par `scripts/generate_data.py`, graine `42`)

| Fichier | Colonnes | Données personnelles (fictives) | Classification |
|---|---|---|---|
| `rental_system/stations.csv` | `station_id`, `station_name`, `district`, `dock_count` | Non | Interne |
| `rental_system/bikes.csv` | `bike_id`, `bike_type`, `bike_model` | Non | Interne |
| `rental_system/rentals.csv` | `rental_id`, `bike_id`, `price_paid` | Non | Interne |
| `rental_system/rentals.csv` | `member_id` | Oui : identifie un membre | Confidentiel |
| `rental_system/rentals.csv` | `start_station_id`, `end_station_id`, `started_at`, `ended_at` | Oui avec `member_id` : trajets horodatés d'une personne (quasi-identifiants) | Confidentiel |
| `subscription_system/members.csv` | `member_id`, `first_name`, `last_name`, `email`, `phone`, `birth_date` | Oui : identifiants directs | Confidentiel |
| `subscription_system/members.csv` | `home_district`, `signup_date` | Oui avec `member_id` (quasi-identifiants) | Confidentiel |
| `subscription_system/plans.csv` | `plan_code`, `plan_label`, `plan_type`, `list_price` | Non | Interne |
| `subscription_system/subscriptions.csv` | `subscription_id`, `plan_code`, `start_date`, `end_date`, `amount_paid` | Oui avec `member_id` (historique d'abonnement d'une personne) | Confidentiel |
| `subscription_system/subscriptions.csv` | `member_id` | Oui : identifie un membre | Confidentiel |

**Base locale** : `data/warehouse.duckdb` (schéma `bronze` = copie des fichiers bruts, vues `main_staging`) : Confidentiel, non versionnée (`*.duckdb` dans `.gitignore`).
**Couche staging (argent)** : `stg_members` ne reprend ni nom, ni courriel, ni téléphone, ni date de naissance (minimisation).
