# SmartCity Explorer (Édition 100% NoSQL — MongoDB & Neo4j)

Application data-driven pour comparer les villes françaises selon des critères de qualité de vie (environnement, santé, sécurité, transports…) et recommander des villes similaires.

## Architecture NoSQL Polyglotte

| Couche | Techno | Rôle |
| :--- | :--- | :--- |
| **Frontend** | Streamlit | Interface d'exploration (fourni) |
| **Backend** | FastAPI | API REST asynchrone (à compléter) |
| **MongoDB (`db.cities`)** | Motor (async) | Villes + **Scores par catégorie imbriqués (Embedding)** |
| **MongoDB (`db.reviews`)** | Motor (async) | Avis utilisateurs liés par `city_id` (**Referencing**) + Agrégation |
| **Neo4j** | `neo4j` async driver | Graphe de similarité (`STRONG_IN` & `SIMILAR_TO`) & recommandations |

## Démarrage rapide

```bash
# 1. Installer les dépendances avec uv
cp .env.example .env
uv sync --all-packages

# 2. Démarrer MongoDB et Neo4j via Docker
docker compose up -d

# 3. Lancer les tests par Sprint (voir TP_SESSIONS.md)
uv run pytest -m sprint1 -v
uv run pytest -m sprint2 -v
uv run pytest -m sprint3 -v
uv run pytest -m sprint4 -v

# 4. Peupler les bases et lancer l'application
just seed
just dev-backend   # Terminal 1 → http://localhost:8000/docs
just dev-frontend  # Terminal 2 → http://localhost:8501
```

## Modèles de Données NoSQL

### 1. MongoDB — Modèle Documentaire (`cities` en Embedding & `reviews` en Referencing)

```mermaid
classDiagram
    class cities {
        int id
        string name
        string department
        string region
        int population
        string description
        float latitude
        float longitude
        float overall_score
        List~Score~ scores
    }

    class Score {
        <<embedded>>
        string category
        string label
        float score
    }

    class reviews {
        ObjectId _id
        int city_id
        string author
        int rating
        string comment
        List~string~ tags
        datetime created_at
    }

    cities *-- Score : "embeds (1:N borné)"
    cities <.. reviews : "references city_id (1:N non borné)"
```

### 2. Neo4j — Modèle de Graphe (`City` & `Criterion`)

```mermaid
graph LR
    C1(("City
(city_id, name)")) -- ":STRONG_IN
(score >= 7)" --> CR(("Criterion
(name)"))
    C2(("City
(city_id, name)")) -- ":STRONG_IN
(score >= 7)" --> CR
    C1 <-- ":SIMILAR_TO {score}" --> C2
```
