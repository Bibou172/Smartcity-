"""Repository MongoDB Villes & Scores (Édition 100% NoSQL — Rouen BDTN).

Dans l'édition 100% NoSQL, les villes et leurs scores par catégorie sont stockés
dans la collection MongoDB ``cities`` selon le pattern d'imbrication (Embedding) :
chaque document ville contient directement sa liste ``scores: [{category, label, score}]``.

TODO (étudiants) : Implémenter chaque méthode avec Motor (async).
"""

from __future__ import annotations

from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

_ALLOWED_SORT = {"overall_score", "population", "name", "department", "region"}


class MongoCityRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db["cities"]

    async def get_cities(
        self,
        *,
        search: Optional[str] = None,
        region: Optional[str] = None,
        department: Optional[str] = None,
        min_population: Optional[int] = None,
        sort_by: str = "overall_score",
        sort_order: str = "desc",
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict], int]:
        """Recherche de villes dans MongoDB avec filtres, tri et pagination.

        TODO: Implémenter avec Motor :
        - Construire le filtre MongoDB :
          * search : {"name": {"$regex": search, "$options": "i"}}
          * region : {"region": region}
          * department : {"department": department}
          * min_population : {"population": {"$gte": min_population}}
        - Compter le total avec count_documents(query)
        - Trier avec .sort(sort_col, direction) (-1 pour desc, 1 pour asc)
        - Paginer avec .skip(offset).limit(page_size)
        - Retourner (liste_de_dicts_sans_id_mongo, total_count)
        """
        # TODO: Implémenter filtre MongoDB + count_documents + find/sort/skip/limit
        raise NotImplementedError

    async def get_city_by_id(self, city_id: int) -> Optional[dict]:
        """Récupère les détails d'une ville par son ID dans la collection cities.

        TODO: Implémenter avec find_one({"id": city_id}) et retirer "_id" et "scores".
        """
        # TODO: Implémenter find_one({"id": city_id})
        raise NotImplementedError

    async def get_city_scores(self, city_id: int) -> list[dict]:
        """Récupère les scores imbriqués (embedded array) d'une ville.

        TODO: Récupérer le document ville via find_one({"id": city_id})
        et retourner sa liste "scores" (ou [] si absente).
        """
        # TODO: Extraire le tableau imbriqué scores du document ville
        raise NotImplementedError
