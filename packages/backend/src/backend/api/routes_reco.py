"""Routes API — Recommandations (Édition 100% NoSQL — Neo4j + MongoDB)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.db.mongo import get_mongo_db
from backend.db.neo4j import get_neo4j_driver
from backend.models import RecommendationsResponse
from backend.repositories.mongo_city_repo import MongoCityRepository
from backend.repositories.neo4j_repo import Neo4jRepository
from backend.services.recommendation_service import RecommendationService

router = APIRouter(tags=["recommendations"])


def _get_service() -> RecommendationService:
    return RecommendationService(
        neo4j_repo=Neo4jRepository(get_neo4j_driver()),
        city_repo=MongoCityRepository(get_mongo_db()),
    )


@router.get("/recommendations", response_model=RecommendationsResponse)
async def get_recommendations(
    city_id: int = Query(..., description="ID de la ville source"),
    k: int = Query(5, ge=1, le=20, description="Nombre de recommandations"),
    service: RecommendationService = Depends(_get_service),
):
    result = await service.get_recommendations(city_id, k=k)
    if result is None:
        raise HTTPException(status_code=404, detail="Ville non trouvée")
    return result
