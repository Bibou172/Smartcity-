"""Service métier — Villes et scores.

TODO (étudiants) : Implémenter la logique d'orchestration.
Le service fait le lien entre les routes API et les repositories.
"""

from __future__ import annotations

from typing import Any, Optional

from backend.models import City, CityDetail, CityListResponse, CityScores, ScoreCategory


class CityService:
    def __init__(self, repo: Any):
        self.repo = repo

    async def search_cities(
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
    ) -> CityListResponse:
        """Recherche de villes avec filtres."""
        rows, total = await self.repo.get_cities(
        search = search,
        region=region,
        departement = departement,
        min_population = min_population,
        sort_by = sort_by,
        sort_order = sort_order,
        page = page,
        page_size = page_size)
        cities = [City(**row) for row in rows]
        return CityListResponse(cities=cities,total=total,page=page,page_size=page_size)

"""
        TODO:
        1. Appeler self.repo.get_cities(...) pour obtenir (rows, total)
        2. Convertir chaque dict de rows en instance de City
        3. Retourner un CityListResponse(cities=..., total=..., page=..., page_size=...)
        """
        # TODO: Appeler self.repo.get_cities(...) et convertir en CityListResponse.
        raise NotImplementedError

    async def get_city_detail(self, city_id: int) -> Optional[CityDetail]:
        """Détails complets d'une ville (infos + scores)."""
        row = await self.repo.get_city_by_id(city_id)
        if not row:
            return None
        scores = await self.repo.get_city_scores(city_id)
        return CityDetail(**row,scores=scores)

"""        TODO:
        1. Récupérer la ville via self.repo.get_city_by_id(city_id) ; retourner None si absente
        2. Récupérer les scores via self.repo.get_city_scores(city_id) et les convertir en ScoreCategory
        3. Retourner un CityDetail(**row, scores=scores)
        """
        # TODO: Récupérer la ville et ses scores depuis self.repo, retourner CityDetail (ou None)
        raise NotImplementedError

    async def get_city_scores(self, city_id: int) -> Optional[CityScores]:
        """Scores d'une ville."""
        row = await self.repo.get_city_by_id(city_id)
        if not row:
            return None
        scores = await self.repo.get_city_scores(city_id)
        return CityScores(city_id=city_id,scores=scores,overall_score=row.get("overall_score",0.0))
"""
        TODO:
        1. Vérifier que la ville existe via self.repo.get_city_by_id(city_id) ; retourner None si absente
        2. Récupérer les scores via self.repo.get_city_scores(city_id) et les convertir en ScoreCategory
        3. Retourner un CityScores(city_id=city_id, scores=scores, overall=row.get("overall_score", 0.0))
        """
        # TODO: Récupérer les scores de la ville depuis self.repo et retourner CityScores (ou None)
        raise NotImplementedError
