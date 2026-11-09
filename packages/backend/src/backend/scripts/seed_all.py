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
    # TODO: Lire scores.csv (regrouper par city_id), lire cities.csv, imbriquer scores dans chaque ville et insérer dans db["cities"]
    print(f"[seed] Chargement MongoDB cities depuis {DATASETS_DIR / 'cities.csv'}")
    raise NotImplementedError
    print("[seed] MongoDB Cities — OK")


async def seed_mongo():
    """Charge reviews.jsonl dans MongoDB."""
    # TODO: Utiliser get_mongo_db(), collection reviews : delete_many puis charger reviews.jsonl (insert_many)
    print(f"[seed] Chargement depuis {DATASETS_DIR / 'reviews.jsonl'}")
    raise NotImplementedError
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
