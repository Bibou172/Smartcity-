# SmartCity Explorer (Édition 100% NoSQL) — Sessions TP (Rouen BDTN — Salle D1264)

## 📅 Planning & échéance

> 📌 **Le planning officiel (dates, salles, échéances) est tenu à jour à un seul endroit :
> le [planning du site du cours](https://nosql-esigelec.github.io/course/planning/).**

- **Échéance SmartCity** : les 4 Sprints (200/200 sur GitHub Actions) doivent être poussés sur `main` **avant la date limite indiquée dans le [planning](https://nosql-esigelec.github.io/course/planning/)**.
- **Ensuite** : vous réutiliserez cette architecture comme modèle pour votre **[Projet Final : Portfolio d'Ingénieur Polyglotte](https://nosql-esigelec.github.io/course/portfolio/)**.

---

## Objectifs pédagogiques par Sprint

1. **Sprint 1 — Connexions DB (25 pts)** : Créer en Python les connexions à **MongoDB** (Motor) et **Neo4j** (driver officiel) dans `packages/backend/src/backend/db/`.
2. **Sprint 2 — Seed NoSQL (50 pts)** : Compléter `packages/backend/src/backend/scripts/seed_all.py` pour charger :
   - `cities.csv` + `scores.csv` dans la collection MongoDB **`cities`** (pattern **Embedding** : les scores sont imbriqués dans chaque document ville),
   - `reviews.jsonl` dans la collection MongoDB **`reviews`** (pattern **Referencing** : liés par `city_id`),
   - Le graphe de villes et critères (`STRONG_IN` et `SIMILAR_TO`) dans **Neo4j**.
3. **Sprint 3 — Repositories NoSQL (100 pts)** :
   - `repositories/mongo_city_repo.py` (`MongoCityRepository` sur `db.cities` : recherche filtrée/paginée, détail ville, extraction des scores imbriqués),
   - `repositories/mongo_repo.py` (`MongoRepository` sur `db.reviews` : lecture paginée, création d'avis, pipeline d'agrégation `$match` + `$group` `$avg`),
   - `repositories/neo4j_repo.py` (`Neo4jRepository` en Cypher : `get_similar_cities` et `get_city_strengths`).
4. **Sprint 4 — Services Métier (25 pts)** : Implémenter `CityService` (`search_cities`, `get_city_detail`, `get_city_scores`), `ReviewService` (`get_reviews`, `create_review`) et `RecommendationService` (`get_recommendations`) dans `packages/backend/src/backend/services/`.
5. **Sprint 5 — Intégration & UI Streamlit** : Les routes FastAPI et le frontend Streamlit sont fournis.

---

## Commandes de test par Sprint

```bash
# Sprint 1 — Connexions MongoDB & Neo4j
uv run pytest -m sprint1 -v

# Sprint 2 — Seed (Villes+Scores imbriqués, Avis, Graphe Neo4j)
uv run pytest -m sprint2 -v

# Sprint 3 — Repositories (MongoCityRepository, MongoRepository, Neo4jRepository)
uv run pytest -m sprint3 -v

# Sprint 4 — Services métier
uv run pytest -m sprint4 -v

# Lancer tous les tests unitaires (Sprints 1 à 4)
uv run pytest -m "sprint1 or sprint2 or sprint3 or sprint4" -v
```
