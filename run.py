import csv
import re
import sqlite3
from itertools import combinations
from math import sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
DB = ROOT / "agriculture.sqlite"

QUERIES = [
    ("Q0", '"irrigation scheduling"', "Original phrase"),
    ("Q1", '"irrigation scheduling" OR "irrigation management"', "Near-synonym"),
    ("Q2", '"irrigation scheduling" OR "soil moisture"', "Related field measurement"),
    ("Q3", '"irrigation scheduling" OR evapotranspiration', "Related weather-derived variable"),
    ("Q4", '"irrigation scheduling" OR "water balance"', "Related scheduling method"),
    ("Q5", '("irrigation scheduling" OR "irrigation management") AND (sensor OR "soil moisture" OR weather)', "Expanded and focused on monitoring"),
]

TEXTS = [
    "A soil moisture sensor measures water content near crop roots.",
    "Soil moisture readings from a sensor guide root-zone monitoring.",
    "The sensor detected low soil moisture after several dry days.",
    "Soil moisture and soil texture affect water available to roots.",
    "Weather observations track temperature, precipitation and wind.",
    "Weather data combine temperature and precipitation from the station.",
    "Temperature and precipitation forecasts support daily weather monitoring.",
    "The irrigation plan sets a water application schedule for vegetables.",
    "The irrigation schedule specifies timing and application for each zone.",
    "Irrigation managers adjust the application schedule as crop demand changes.",
]
TERMS = "soil moisture sensor weather temperature precipitation irrigation application schedule".split()


def build_database(path):
    with sqlite3.connect(path) as db:
        db.executescript((ROOT / "schema.sql").read_text())
        with (ROOT / "resources.csv").open(newline="", encoding="utf-8") as source:
            db.executemany(
                "INSERT INTO resource VALUES (:id, :title, :publisher, :category, :keywords, :url)",
                csv.DictReader(source),
            )
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert db.execute("SELECT COUNT(*) FROM resource").fetchone() == (20,)


def search(db, query):
    return [f"R{row[0]:02}" for row in db.execute(
        "SELECT rowid FROM resource_search WHERE resource_search MATCH ? ORDER BY rowid", (query,)
    )]


def vectorize():
    tokens = [set(re.findall(r"[a-z]+", line.lower())) for line in TEXTS]
    return [[int(term in words) for term in TERMS] for words in tokens]


def single_link(vectors):
    def similarity(a, b):
        numerator = sum(x * y for x, y in zip(a, b))
        return numerator / sqrt(sum(a) * sum(b))

    groups = [(number,) for number in range(len(vectors))]
    steps = []
    while len(groups) > 3:
        def linkage(pair):
            left, right = pair
            return max(similarity(vectors[i], vectors[j]) for i in left for j in right)

        pair = max(combinations(groups, 2), key=linkage)
        merged = tuple(sorted(pair[0] + pair[1]))
        steps.append((*pair, linkage(pair)))
        groups = sorted([group for group in groups if group not in pair] + [merged])
    return groups, steps


def names(group):
    return ", ".join(f"T{number + 1:02}" for number in group)


def show(section):
    with sqlite3.connect(DB) as db:
        if section == "database":
            print(f"SQLite {sqlite3.sqlite_version}   |   agriculture.sqlite")
            print("PRAGMA integrity_check:", db.execute("PRAGMA integrity_check").fetchone()[0])
            print("SELECT COUNT(*) FROM resource:", db.execute("SELECT COUNT(*) FROM resource").fetchone()[0])
            print()
            print("Table resource")
            for _, field, kind, required, _, primary in db.execute("PRAGMA table_info(resource)"):
                print(f"  {field:11} {kind:8} {'PRIMARY KEY' if primary else 'NOT NULL' if required else ''}")
        elif section == "search":
            for label, query, _ in QUERIES:
                hits = search(db, query)
                print(f"{label}  {len(hits):2} matches  {' '.join(hits)}")
        elif section == "categories":
            for label, count in db.execute("SELECT category, COUNT(*) FROM resource GROUP BY category ORDER BY category"):
                print(f"{label:12} {count:2}")
        elif section == "cluster":
            groups, steps = single_link(vectorize())
            for left, right, score in steps:
                print(f"{names(left):20} + {names(right):5} cosine {score:.3f}")
            print()
            for number, group in enumerate(groups, 1):
                print(f"Cluster {number}: {names(group)}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("section", choices=["build", "database", "search", "categories", "cluster"])
    args = parser.parse_args()
    if args.section == "build":
        with TemporaryDirectory(dir=ROOT) as scratch:
            staging = Path(scratch) / DB.name
            build_database(staging)
            staging.replace(DB)
        print(f"Created {DB.name}")
    else:
        show(args.section)
