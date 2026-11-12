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
    #Connexion a la base de données MongoDB
    db = get_mongo_db()
    print(f"[seed] Chargement MongoDB cities depuis {DATASETS_DIR / 'cities.csv'}")
    scores_par_ville = defaultdict(list)
    with open(DATASETS_DIR / "scores.csv", newline="", encoding="utf-8") as f:
            for ligne in csv.DictReader(f):
                scores_par_ville[ligne["city_id"]].append({
                    "category": ligne["category"],
                    "label": ligne["label"],
                    "score": float(ligne["score"]),
                })
    villes = []
    with open(DATASETS_DIR / "cities.csv", newline="", encoding="utf-8") as f:
            for ligne in csv.DictReader(f):
                villes.append({
                    "id": int(ligne["id"]),
                    "name": ligne["name"],
                    "department": ligne["department"],
                    "region": ligne["region"],
                    "population": int(ligne["population"]),
                    "description": ligne["description"],
                    "latitude": float(ligne["latitude"]),
                    "longitude": float(ligne["longitude"]),
                    "overall_score": float(ligne["overall_score"]),
                    "scores": scores_par_ville[ligne["id"]],
                })
    await db["cities"].delete_many({})
    await db["cities"].insert_many(villes)
    print("[seed] MongoDB Cities — OK")


async def seed_mongo():
    """Charge reviews.jsonl dans MongoDB."""
    db = get_mongo_db()
    print(f"[seed] Chargement depuis {DATASETS_DIR / 'reviews.jsonl'}")
    avis = []
    with open(DATASETS_DIR / "reviews.jsonl", encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.strip()
            if ligne:
                avis.append(json.loads(ligne))
    await db["reviews"].delete_many({})
    await db["reviews"].insert_many(avis)       
    print("[seed] MongoDB — OK")


async def seed_neo4j():
    """Crée le graphe de villes, critères et relations dans Neo4j."""
    # TODO: Utiliser get_neo4j_driver(), créer nœuds Criterion/City, relations STRONG_IN et SIMILAR_TO
    driver = get_neo4j_driver()
    raise NotImplementedError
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
