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
        source_city = City(**city)
        similar_rows = await self.neo4j_repo.get_similar_cities(city_id, k=k)
        if not similar_rows:
            return RecommendationsResponse(source_city=source_city.name, recommendations=[])
        recommendations = []
        for row in similar_rows:
            sim_city_id = (row.get("city") or {}).get("city_id") or row.get("city_id")
            sim_city_data = await self.postgres_repo.get_city_by_id(sim_city_id)
            if sim_city_data:
                recommendations.append(
                    RecommendationItem(
                        city=City(**sim_city_data),
                        similarity_score=row.get("similarity_score", 0.0),
                        common_strengths=row.get("common_strengths", []),
                    )
                )
            return RecommendationsResponse(source_city=source_city.name, recommendations=recommendations)

