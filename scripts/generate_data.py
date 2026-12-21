"""Generate the raw files of Client Démo Mobilité (fictitious bike-sharing network).

100% synthetic data, fixed seed: the same seed always gives the same files.
Output (never versioned, Confidential): data/raw/<source system>/<table>.csv
Usage: python scripts/generate_data.py --seed 42 --out data/raw
"""

import argparse
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

FIRST_NAMES = [
    "Alix",
    "Basile",
    "Capucine",
    "Dorian",
    "Elsa",
    "Fabien",
    "Gaia",
    "Hugo",
    "Ines",
    "Jules",
    "Karim",
    "Lea",
    "Malik",
    "Nora",
    "Olivier",
    "Paloma",
    "Quentin",
    "Rosalie",
    "Samir",
    "Tania",
]
LAST_NAMES = [
    "Arsenault",
    "Bellemare",
    "Caron",
    "Dufresne",
    "Emond",
    "Fortier",
    "Gagnon",
    "Hebert",
    "Imbeault",
    "Jolicoeur",
    "Lacasse",
    "Morin",
    "Nadeau",
    "Ouellet",
    "Pelletier",
    "Roy",
]
DISTRICTS = ["Centre", "Nord", "Sud", "Est", "Ouest", "Riviere", "Plateau", "Gare"]
PLANS = [
    ("MENSUEL", "Monthly pass", "monthly", "19.00"),
    ("ANNUEL", "Annual pass", "annual", "149.00"),
]
BIKE_MODELS = {"classic": ["C-100", "C-200"], "electric": ["E-300", "E-400"]}


def write_csv(path, header, rows):
    """Write one CSV file with LF line endings, so the file is identical on every OS."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(f"{path.as_posix()} : {len(rows)} rows")


def dirty_id(rng, value, rate):
    """Sometimes send a business key in lower case with a leading space, as a badly typed source would."""
    return f" {value.lower()}" if rng.random() < rate else value


def generate(seed, out, n_stations=40, n_bikes=400, n_members=1500, n_rentals=15000):
    rng = random.Random(seed)

    # ===== Rental system: stations, bikes (fleet registry: assumption), rentals =====
    stations = [
        (
            f"S-{i:03d}",
            f"Station {i:03d}",
            rng.choice(DISTRICTS),
            str(rng.choice([15, 20, 25, 30])),
        )
        for i in range(1, n_stations + 1)
    ]
    bikes = []
    for i in range(1, n_bikes + 1):
        bike_type = "electric" if rng.random() < 0.35 else "classic"
        bikes.append((f"B-{i:04d}", bike_type, rng.choice(BIKE_MODELS[bike_type])))

    # ===== Subscription system: members (personal data, fictitious), plans, subscriptions =====
    members = []
    for i in range(1, n_members + 1):
        first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        birth = date(1960, 1, 1) + timedelta(days=rng.randrange(0, 365 * 45))
        signup = date(2025, 1, 1) + timedelta(days=rng.randrange(0, 365))
        members.append(
            (
                f"M-{i:05d}",
                first,
                last,
                f"{first.lower()}.{last.lower()}{i}@exemple.test",
                f"514-555-{rng.randrange(0, 10000):04d}",
                rng.choice(DISTRICTS),
                birth.isoformat(),
                signup.isoformat(),
            )
        )

    subscriptions = []
    for member_id, *_, signup_date in members:
        code, _, plan_type, price = rng.choice(PLANS)
        start = date.fromisoformat(signup_date)
        months = 12 if plan_type == "annual" else rng.choice([1, 3, 6, 12, 18])
        end = start + timedelta(days=30 * months)
        # Empty end date = subscription still running at the end of the period
        end_value = "" if end > date(2026, 3, 31) else end.isoformat()
        # Some files send the plan code in lower case ('mensuel')
        plan_value = code.lower() if rng.random() < 0.05 else code
        amount = price if plan_type == "annual" else f"{19 * months:.2f}"
        subscriptions.append(
            (
                f"SUB-{len(subscriptions) + 1:06d}",
                member_id,
                plan_value,
                start.isoformat(),
                end_value,
                amount,
            )
        )

    rentals = []
    period_start = datetime(2026, 1, 1)  # noqa: DTZ001 - source timestamps are local time, without time zone
    for i in range(1, n_rentals + 1):
        started = period_start + timedelta(minutes=rng.randrange(0, 90 * 24 * 60))
        duration = rng.randint(3, 75)
        bike = rng.choice(bikes)
        price = (
            1.25 + 0.15 * duration if bike[1] == "electric" else 1.00 + 0.10 * duration
        )
        rentals.append(
            (
                f"R-{i:07d}",
                dirty_id(rng, rng.choice(members)[0], 0.02),
                bike[0],
                rng.choice(stations)[0],
                rng.choice(stations)[0],
                started.strftime("%Y-%m-%d %H:%M:%S"),
                (started + timedelta(minutes=duration)).strftime("%Y-%m-%d %H:%M:%S"),
                f"{price:.2f}",
            )
        )

    root = Path(out)
    write_csv(
        root / "rental_system" / "stations.csv",
        ["station_id", "station_name", "district", "dock_count"],
        stations,
    )
    write_csv(
        root / "rental_system" / "bikes.csv",
        ["bike_id", "bike_type", "bike_model"],
        bikes,
    )
    write_csv(
        root / "rental_system" / "rentals.csv",
        [
            "rental_id",
            "member_id",
            "bike_id",
            "start_station_id",
            "end_station_id",
            "started_at",
            "ended_at",
            "price_paid",
        ],
        rentals,
    )
    write_csv(
        root / "subscription_system" / "members.csv",
        [
            "member_id",
            "first_name",
            "last_name",
            "email",
            "phone",
            "home_district",
            "birth_date",
            "signup_date",
        ],
        members,
    )
    write_csv(
        root / "subscription_system" / "plans.csv",
        ["plan_code", "plan_label", "plan_type", "list_price"],
        PLANS,
    )
    write_csv(
        root / "subscription_system" / "subscriptions.csv",
        [
            "subscription_id",
            "member_id",
            "plan_code",
            "start_date",
            "end_date",
            "amount_paid",
        ],
        subscriptions,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate the synthetic raw files (fixed seed)."
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="data/raw")
    args = parser.parse_args()
    generate(args.seed, args.out)
