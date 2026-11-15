"""Service métier — Avis utilisateurs (MongoDB).

TODO (étudiants) : Implémenter la logique d'orchestration.
"""

from __future__ import annotations

from backend.models import Review, ReviewCreate, ReviewsResponse
from backend.repositories.mongo_repo import MongoRepository


class ReviewService:
    def __init__(self, repo: MongoRepository):
        self.repo = repo

    async def get_reviews(
        self,
        city_id: int,
        *,
        page: int = 1,
        page_size: int = 10,
    ) -> ReviewsResponse:
        """Récupère les avis d'une ville."""
        rows, total = await self.repo.get_reviews(city_id,page=page,page_size=page_size)
        reviews = [Review(**{**row, "city_id": city_id}) for row in rows]
        return ReviewsResponse(reviews=reviews,total=total, page=page, page_size=page_size)

        """TODO:
        1. Appeler self.repo.get_reviews(city_id, page=page, page_size=page_size)
        2. Convertir chaque document en modèle Review
        3. Retourner ReviewsResponse(reviews=reviews, total=total)
        """
        # TODO: Appeler self.repo.get_reviews(...) et convertir en ReviewsResponse.
        raise NotImplementedError

    async def create_review(self, city_id: int, review: ReviewCreate) -> Review:
        """Crée un nouvel avis. """
        data = review.model_dump()
        doc = await self.repo.create_review(city_id, data)
        return Review(**{**doc, "city_id": city_id})

        """TODO:
        1. Extraire le dict des données via review.model_dump()
        2. Appeler self.repo.create_review(city_id, data)
        3. Retourner une instance de Review construite à partir du document créé
        """
        # TODO: Appeler self.repo.create_review(...) et retourner un objet Review
        #raise NotImplementedError
