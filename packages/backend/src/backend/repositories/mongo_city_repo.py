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
        query: dict = {}
        if search:
            query["name"] = {"$regex": search, "$options": "i"}
        if region:
            query["region"] = region
        if department:
            query["department"] = department
        if min_population is not None:
            query["population"] = {"$gte": min_population}

        total = await self.collection.count_documents(query)

        sort_col = sort_by if sort_by in _ALLOWED_SORT else "overall_score"
        direction = -1 if sort_order == "desc" else 1
        offset = (max(page, 1) - 1) * page_size

        cursor = (
            self.collection.find(query)
            .sort(sort_col, direction)
            .skip(offset)
            .limit(page_size)
        )
        rows = []
        async for doc in cursor:
            doc.pop("_id", None)
            rows.append(doc)
        return rows, total

    async def get_city_by_id(self, city_id: int) -> Optional[dict]:
        """Récupère les détails d'une ville par son ID dans la collection cities.

        TODO: Implémenter avec find_one({"id": city_id}) et retirer "_id" et "scores".
        """
        doc = await self.collection.find_one({"id": city_id})
        if doc is None:
            return None
        doc.pop("_id", None)
        doc.pop("scores", None)
        return doc

    async def get_city_scores(self, city_id: int) -> list[dict]:
        """Récupère les scores imbriqués (embedded array) d'une ville.

        TODO: Récupérer le document ville via find_one({"id": city_id})
        et retourner sa liste "scores" (ou [] si absente).
        """
        doc = await self.collection.find_one({"id": city_id})
        if doc is None:
            return []
        return doc.get("scores", [])