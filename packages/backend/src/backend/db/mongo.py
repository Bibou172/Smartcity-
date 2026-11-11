"""Connexion MongoDB via Motor (async)."""

from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from backend.core.config import get_settings

_client: AsyncIOMotorClient | None = None


def get_mongo_db() -> AsyncIOMotorDatabase:
    """Retourne la base MongoDB (singleton). À compléter : créer le client Motor avec settings.mongo_url, retourner client[settings.mongo_db]."""
    global _client
    if _client is None:
        # TODO: Créer le client Motor avec AsyncIOMotorClient(settings.mongo_url), puis retourner client[settings.mongo_db]
        _client = AsyncIOMotorClient(get_settings().mongo_url) #connection asynchronous to MongoDB using Motor for our case
        # _client = pymongo.MongoClient(get_settings().mongo_url) # connection synchronous to MongoDB using PyMongo
        #raise NotImplementedError qui permet de signaler que la fonctionnalité n'est pas encore implémentée. Il est utilisé ici pour indiquer que le code pour créer le client Motor et retourner la base de données MongoDB n'a pas encore été complété.
    return _client[get_settings().mongo_db]


def close_mongo() -> None:
    """Ferme le client Motor (à appeler à l'arrêt de l'application)."""
    global _client
    if _client is not None:
        _client.close()
        _client = None