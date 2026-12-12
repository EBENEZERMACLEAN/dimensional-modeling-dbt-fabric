-- Physical model — Kimball star schemas (gold layer) for DuckDB, Client Démo Mobilité (fictitious).
-- Derived from the logical model data-model/kimball/star.dbml. Engine: DuckDB (local, module M3).
-- DuckDB enforces PRIMARY KEY, UNIQUE, NOT NULL and FOREIGN KEY: dimensions are created before facts.

CREATE SCHEMA IF NOT EXISTS gold;

CREATE TABLE gold.dim_date (
  date_key             INTEGER     PRIMARY KEY,          -- YYYYMMDD
  full_date            DATE        NOT NULL UNIQUE,
  year                 SMALLINT    NOT NULL,
  quarter              SMALLINT    NOT NULL,
  month                SMALLINT    NOT NULL,
  month_name           VARCHAR(12) NOT NULL,
  day_of_week          SMALLINT    NOT NULL,             -- 1 = Monday
  is_weekend           BOOLEAN     NOT NULL,
  is_last_day_of_month BOOLEAN     NOT NULL
);

CREATE TABLE gold.dim_time_of_day (
  time_key SMALLINT    PRIMARY KEY,                      -- 0 to 23
  hour     SMALLINT    NOT NULL,
  day_part VARCHAR(10) NOT NULL
);

CREATE TABLE gold.dim_station (
  station_key  INTEGER     PRIMARY KEY,                  -- surrogate key
  station_id   VARCHAR(10) NOT NULL UNIQUE,              -- business key
  station_name VARCHAR(80) NOT NULL,
  district     VARCHAR(40) NOT NULL,
  dock_count   SMALLINT    NOT NULL
);

CREATE TABLE gold.dim_bike (
  bike_key   INTEGER     PRIMARY KEY,                    -- surrogate key
  bike_id    VARCHAR(10) NOT NULL UNIQUE,                -- business key
  bike_type  VARCHAR(20) NOT NULL,
  bike_model VARCHAR(20) NOT NULL
);

CREATE TABLE gold.dim_plan (
  plan_key   SMALLINT      PRIMARY KEY,                  -- surrogate key
  plan_id    VARCHAR(10)   NOT NULL UNIQUE,              -- business key
  plan_type  VARCHAR(10)   NOT NULL,
  plan_price DECIMAL(8, 2) NOT NULL
);

-- SCD type 2 on home_district and plan_type: one row per member version.
-- Pseudonymized member key only: no name, email, phone or date of birth.
CREATE TABLE gold.dim_member (
  member_key       INTEGER     PRIMARY KEY,              -- surrogate key, one per version
  pseudonymized_id VARCHAR(64) NOT NULL,                 -- durable business key (salted hash), repeated across versions
  home_district    VARCHAR(40) NOT NULL,
  plan_type        VARCHAR(10) NOT NULL,                 -- monthly, annual
  valid_from       TIMESTAMP   NOT NULL,
  valid_to         TIMESTAMP   NOT NULL,                 -- 9999-12-31 for the current version
  is_current       BOOLEAN     NOT NULL,                 -- true when valid_to = 9999-12-31
  UNIQUE (pseudonymized_id, valid_from)                  -- one version per member and start date
);

-- Star 1. Grain: one rental for one bike.
CREATE TABLE gold.fact_rental (
  rental_id         VARCHAR(20)   PRIMARY KEY,           -- degenerate dimension (source rental number)
  start_date_key    INTEGER       NOT NULL REFERENCES gold.dim_date (date_key),
  end_date_key      INTEGER       NOT NULL REFERENCES gold.dim_date (date_key),
  start_time_key    SMALLINT      NOT NULL REFERENCES gold.dim_time_of_day (time_key),
  end_time_key      SMALLINT      NOT NULL REFERENCES gold.dim_time_of_day (time_key),
  start_station_key INTEGER       NOT NULL REFERENCES gold.dim_station (station_key),
  end_station_key   INTEGER       NOT NULL REFERENCES gold.dim_station (station_key),
  member_key        INTEGER       NOT NULL REFERENCES gold.dim_member (member_key),  -- version valid at rental start
  bike_key          INTEGER       NOT NULL REFERENCES gold.dim_bike (bike_key),
  rental_count      SMALLINT      NOT NULL,              -- additive, always 1
  ride_duration_min INTEGER       NOT NULL,              -- additive, each started minute counts in full
  rental_revenue    DECIMAL(8, 2) NOT NULL               -- additive, price paid
);

-- Star 2, monthly periodic snapshot. Grain: one row per member per month.
-- churn_rate is calculated in Power BI, not stored.
CREATE TABLE gold.fact_subscription_month (
  snapshot_month_key           INTEGER        NOT NULL REFERENCES gold.dim_date (date_key),    -- last day of the month
  member_key                   INTEGER        NOT NULL REFERENCES gold.dim_member (member_key), -- version valid on the last day of the month, or the last one if the member churns that month
  plan_key                     SMALLINT       NOT NULL REFERENCES gold.dim_plan (plan_key),     -- plan active on the last day of the month, or the last plan held if the member churns that month
  monthly_subscription_revenue DECIMAL(10, 2) NOT NULL,  -- additive, annual plans spread evenly over 12 months
  active_subscribers           SMALLINT       NOT NULL,  -- semi-additive, 1 if active on the last day of the month
  active_at_start_of_month     SMALLINT       NOT NULL,  -- semi-additive, 1 if active on the last day of the previous month
  new_subscribers              SMALLINT       NOT NULL,  -- additive, 1 in the month of the first subscription ever
  reactivated_subscribers      SMALLINT       NOT NULL,  -- additive, 1 in the month a former member returns after the grace period
  churned_subscribers          SMALLINT       NOT NULL,  -- additive, 1 in the month the member churns
  PRIMARY KEY (snapshot_month_key, member_key)
);
