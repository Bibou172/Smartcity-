"""Service métier — Recommandations (Neo4j).

TODO (étudiants) : Implémenter la logique d'orchestration.
"""

from __future__ import annotations

from typing import Any, Optional

from backend.models import City, RecommendationItem, RecommendationsResponse
from backend.repositories.neo4j_repo import Neo4jRepository


class RecommendationService:
    def __init__(self, neo4j_repo: Neo4jRepository, postgres_repo: Any = None, *, city_repo: Any = None):
        self.neo4j_repo = neo4j_repo
        self.postgres_repo = postgres_repo or city_repo

    async def get_recommendations(
        self,
        city_id: int,
        k: int = 5,
    ) -> Optional[RecommendationsResponse]:
        """Recommandations de villes similaires."""
        city = await self.postgres_repo.get_city_by_id(city_id)
        if not city:
            return None
        similar_rows = await self.neo4j_repo.get_similar_cities(city_id, k=k)
        if not similar_rows:
            return RecommendationsResponse(city_id=city_id, recommendations=[])
        recommendations = []
        for row in similar_rows:
            sim_city_id = row.get("city_id")
            sim_city_data = await self.postgres_repo.get_city_by_id(sim_city_id)
            if sim_city_data:
                recommendations.append(RecommendationItem(city=City(**sim_city_data),score = row.get("score",0.0),common_criteria=row.get("common_criteria",[])))
            return RecommendationsResponse(city_id=city_id, recommendations=recommendations)
        """TODO:
        1. Vérifier que la ville source existe via self.postgres_repo.get_city_by_id(city_id) (retourner None sinon)
        2. Appeler self.neo4j_repo.get_similar_cities(city_id, k=k)
        3. Pour chaque résultat Neo4j, enrichir avec les infos complètes de la ville via self.postgres_repo.get_city_by_id(target_id)
        4. Construire la liste de RecommendationItem et retourner RecommendationsResponse(source_city=source["name"], recommendations=items)
        """
        # TODO: Vérifier la ville source, appeler neo4j_repo.get_similar_cities, enrichir chaque ville recommandée et retourner RecommendationsResponse
        raise NotImplementedError
