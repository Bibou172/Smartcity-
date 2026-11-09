"""Tests unitaires — Repository MongoDB Villes & Scores (Édition 100% NoSQL).

Commande :
    uv run pytest tests/unit/test_mongo_city_repo.py -v

Fichier à implémenter :
    packages/backend/src/backend/repositories/mongo_city_repo.py
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from backend.repositories.mongo_city_repo import MongoCityRepository

from .conftest import FakeCursor

pytestmark = pytest.mark.sprint3


@pytest.fixture
def cities_collection():
    coll = MagicMock()
    coll.count_documents = AsyncMock(return_value=0)
    coll.find_one = AsyncMock(return_value=None)
    coll.find = MagicMock(return_value=FakeCursor([]))
    return coll


@pytest.fixture
def mongo_db(cities_collection):
    db = MagicMock()
    db.__getitem__ = MagicMock(return_value=cities_collection)
    return db


@pytest.fixture
def repo(mongo_db):
    return MongoCityRepository(mongo_db)


class TestGetCityById:
    async def test_returns_dict_when_found(self, repo, cities_collection):
        cities_collection.find_one.return_value = {
            "_id": "mongo_id_1",
            "id": 1,
            "name": "Lyon",
            "department": "Rhône",
            "region": "Auvergne-Rhône-Alpes",
            "population": 516092,
            "description": "Capitale des Gaules",
            "latitude": 45.76,
            "longitude": 4.83,
            "overall_score": 7.5,
            "scores": [{"category": "sante", "label": "Santé", "score": 8.0}],
        }
        result = await repo.get_city_by_id(1)
        assert result is not None
        assert result["name"] == "Lyon"
        assert "_id" not in result
        assert "scores" not in result

    async def test_returns_none_when_not_found(self, repo, cities_collection):
        cities_collection.find_one.return_value = None
        result = await repo.get_city_by_id(99999)
        assert result is None


class TestGetCityScores:
    async def test_returns_embedded_scores_list(self, repo, cities_collection):
        scores = [
            {"category": "environnement", "score": 8.0, "label": "Environnement"},
            {"category": "sante", "score": 7.5, "label": "Santé"},
        ]
        cities_collection.find_one.return_value = {
            "id": 1,
            "name": "Lyon",
            "scores": scores,
        }
        result = await repo.get_city_scores(1)
        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0]["category"] == "environnement"

    async def test_returns_empty_list_when_city_not_found(self, repo, cities_collection):
        cities_collection.find_one.return_value = None
        result = await repo.get_city_scores(99999)
        assert result == []


class TestGetCities:
    async def test_returns_tuple_list_and_total(self, repo, cities_collection):
        cities_collection.count_documents.return_value = 1
        cities_collection.find.return_value = FakeCursor(
            [
                {
                    "_id": "m1",
                    "id": 1,
                    "name": "Lyon",
                    "department": "Rhône",
                    "region": "ARA",
                    "population": 500000,
                    "overall_score": 7.5,
                    "scores": [],
                }
            ]
        )
        rows, total = await repo.get_cities(search="Lyon", region="ARA", min_population=100000)
        assert total == 1
        assert len(rows) == 1
        assert rows[0]["name"] == "Lyon"
        assert "_id" not in rows[0]
