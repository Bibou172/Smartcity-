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
    for doc in avis:
        doc["created_at"] = datetime.fromisoformat(doc["created_at"]).replace(tzinfo=timezone.utc)
    await db["reviews"].insert_many(avis)       
    print("[seed] MongoDB — OK")


async def seed_neo4j():
    """Crée le graphe de villes, critères et relations dans Neo4j."""
    # TODO: Utiliser get_neo4j_driver(), créer nœuds Criterion/City, relations STRONG_IN et SIMILAR_TO
    ## une ville est "forte" dans un critère si sa note >= 7
    SEUIL_FORT = 7.0 
    #Lire les fichiers csv (chaque ligne devient un dictionnaire)
    with open(DATASETS_DIR/"cities.csv", encoding="utf-8") as f:
        cities = list(csv.DictReader(f))
    with open(DATASETS_DIR/"scores.csv", encoding="utf-8") as f:
        scores = list(csv.DictReader(f))
    driver = get_neo4j_driver()
    async with driver.session() as session:
        #Vider le graphe pour repartie de zero (le but est d'empècher de créer des doublons)
        await session.run("Match (n) DETACH DELETE n")
         # ÉTAPE 3a : une punaise par critère
        criteres = {s["category"]: s["label"] for s in scores}
        for category, label in criteres.items():
            await session.run(
                "MERGE (c:Criterion {category: $category}) SET c.name = $label",
                category=category,
                label=label,
            )

        # ÉTAPE 3b : une punaise par ville
        for c in cities:
            await session.run(
                "MERGE (v:City {city_id: $city_id}) SET v.name = $name, v.region = $region",
                city_id=int(c["id"]),
                name=c["name"],
                region=c.get("region"),
            )

        # ÉTAPE 4 : fils "forte en" quand la note est bonne
        for s in scores:
            note = float(s["score"])
            if note >= SEUIL_FORT:
                await session.run(
                    "MATCH (v:City {city_id: $city_id}), (c:Criterion {category: $category}) "
                    "MERGE (v)-[r:STRONG_IN]->(c) SET r.score = $note",
                    city_id=int(s["city_id"]),
                    category=s["category"],
                    note=note,
                )

        # ÉTAPE 5 : fils "ressemble à" entre villes ayant au moins 2 points forts communs
        await session.run(
            "MATCH (a:City)-[:STRONG_IN]->(c:Criterion)<-[:STRONG_IN]-(b:City) "
            "WHERE a.city_id < b.city_id "
            "WITH a, b, count(c) AS communs "
            "WHERE communs >= 2 "
            "MERGE (a)-[r:SIMILAR_TO]->(b) SET r.common_strengths = communs"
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