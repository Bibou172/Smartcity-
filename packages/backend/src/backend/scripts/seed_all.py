"""Script de seed — charge les datasets dans les bases de données.

Usage: python -m backend.scripts.seed_all

TODO (à compléter après les connexions DB) :
1. seed_postgres : charger cities.csv et scores.csv dans PostgreSQL (tables, INSERT)
2. seed_mongo : charger reviews.jsonl dans la collection MongoDB reviews
3. seed_neo4j : créer le graphe (nœuds City, Criterion, relations STRONG_IN, SIMILAR_TO)
"""

from __future__ import annotations

import asyncio
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

from backend.db.mongo import get_mongo_db
from backend.db.neo4j import get_neo4j_driver

DATASETS_DIR = Path(__file__).resolve().parents[5] / "datasets"


async def seed_postgres():
    """Charge cities.csv et scores.csv dans PostgreSQL."""
    # TODO: Utiliser get_session_factory(), créer tables cities/scores, charger cities.csv et scores.csv
    print(f"[seed] Chargement depuis {DATASETS_DIR / 'cities.csv'}")
    raise NotImplementedError
    print("[seed] PostgreSQL — OK")


async def seed_mongo_cities():
    """Charge cities.csv et scores.csv (imbriqués) dans la collection MongoDB 'cities' (Édition 100% NoSQL)."""
    # TODO: Lire scores.csv (regrouper par city_id), lire cities.csv, imbriquer scores dans chaque ville et insérer dans db["cities"]
    print(f"[seed] Chargement MongoDB cities depuis {DATASETS_DIR / 'cities.csv'}")

    # 1. Lire scores.csv et regrouper les scores par city_id
    scores_by_city: dict[int, list[dict]] = defaultdict(list)
    with open(DATASETS_DIR / "scores.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            scores_by_city[int(row["city_id"])].append({
                "category": row["category"],
                "label": row["label"],
                "score": float(row["score"]),
            })

    # 2. Lire cities.csv et construire les documents en imbriquant les scores
    cities_docs: list[dict] = []
    with open(DATASETS_DIR / "cities.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            city_id = int(row["id"])
            cities_docs.append({
                "city_id": city_id,
                "name": row["name"],
                "department": row["department"],
                "region": row["region"],
                "population": int(row["population"]),
                "description": row["description"],
                "latitude": float(row["latitude"]),
                "longitude": float(row["longitude"]),
                "overall_score": float(row["overall_score"]),
                "scores": scores_by_city.get(city_id, []),
            })

    # 3. Insérer dans MongoDB (vider d'abord la collection)
    db = get_mongo_db()
    await db["cities"].delete_many({})
    if cities_docs:
        await db["cities"].insert_many(cities_docs)

    print("[seed] MongoDB Cities — OK")


async def seed_mongo():
    """Charge reviews.jsonl dans MongoDB."""
    # TODO: Utiliser get_mongo_db(), collection reviews : delete_many puis charger reviews.jsonl (insert_many)
    print(f"[seed] Chargement depuis {DATASETS_DIR / 'reviews.jsonl'}")

    # 1. Lire toutes les lignes du fichier JSONL (une review JSON par ligne)
    reviews: list[dict] = []
    with open(DATASETS_DIR / "reviews.jsonl", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                doc = json.loads(line)
                # Convertir la date string en objet datetime Python
                doc["created_at"] = datetime.fromisoformat(doc["created_at"]).replace(tzinfo=timezone.utc)
                reviews.append(doc)

    # 2. Vider la collection puis insérer en masse
    db = get_mongo_db()
    await db["reviews"].delete_many({})
    if reviews:
        await db["reviews"].insert_many(reviews)

    print("[seed] MongoDB — OK")


async def seed_neo4j():
    """Crée le graphe de villes, critères et relations dans Neo4j."""
    # TODO: Utiliser get_neo4j_driver(), créer nœuds Criterion/City, relations STRONG_IN et SIMILAR_TO
    driver = get_neo4j_driver()

    # 1. Lire cities.csv
    cities: list[dict] = []
    with open(DATASETS_DIR / "cities.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cities.append({
                "city_id": int(row["id"]),
                "name": row["name"],
                "overall_score": float(row["overall_score"]),
            })

    # 2. Lire scores.csv
    scores: list[dict] = []
    with open(DATASETS_DIR / "scores.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            scores.append({
                "city_id": int(row["city_id"]),
                "category": row["category"],
                "label": row["label"],
                "score": float(row["score"]),
            })

    async with driver.session() as session:
        # 3. Nettoyer le graphe existant
        await session.run("MATCH (n) DETACH DELETE n")

        # 4. Créer les nœuds Criterion (un par catégorie unique)
        categories = {s["category"]: s["label"] for s in scores}
        for category, label in categories.items():
            await session.run(
                "MERGE (c:Criterion {category: $category}) SET c.label = $label",
                category=category, label=label,
            )

        # 5. Créer les nœuds City
        for city in cities:
            await session.run(
                "MERGE (c:City {city_id: $city_id}) SET c.name = $name, c.overall_score = $overall_score",
                city_id=city["city_id"], name=city["name"], overall_score=city["overall_score"],
            )

        # 6. Créer les relations STRONG_IN (ville -> critère) quand le score >= 7.0
        for s in scores:
            if s["score"] >= 7.0:
                await session.run(
                    """
                    MATCH (city:City {city_id: $city_id})
                    MATCH (crit:Criterion {category: $category})
                    MERGE (city)-[r:STRONG_IN]->(crit)
                    SET r.score = $score
                    """,
                    city_id=s["city_id"], category=s["category"], score=s["score"],
                )

        # 7. Créer les relations SIMILAR_TO entre villes partageant >= 2 critères forts
        strong: dict[int, set[str]] = defaultdict(set)
        for s in scores:
            if s["score"] >= 7.0:
                strong[s["city_id"]].add(s["category"])

        city_ids = [c["city_id"] for c in cities]
        for i in range(len(city_ids)):
            for j in range(i + 1, len(city_ids)):
                a, b = city_ids[i], city_ids[j]
                shared = strong[a] & strong[b]
                if len(shared) >= 2:
                    await session.run(
                        """
                        MATCH (ca:City {city_id: $id_a})
                        MATCH (cb:City {city_id: $id_b})
                        MERGE (ca)-[r:SIMILAR_TO]->(cb)
                        SET r.shared_criteria = $shared_count
                        """,
                        id_a=a, id_b=b, shared_count=len(shared),
                    )

    print("[seed] Neo4j — OK")


async def main():
    print("=" * 50)
    print("SmartCity Explorer — Seed")
    print("=" * 50)
    await seed_mongo_cities()
    await seed_mongo()
    await seed_neo4j()
    print("[seed] Terminé.")


if __name__ == "__main__":
    asyncio.run(main())
