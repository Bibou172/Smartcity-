"""Repository MongoDB — accès aux avis utilisateurs.

TODO (étudiants) : Implémenter chaque méthode avec des requêtes MongoDB
via Motor (async).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db["reviews"]

    async def get_reviews(
        self,
        city_id: int,
        *,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[list[dict], int]:
        """Récupère les avis pour une ville avec pagination.

        TODO: Implémenter avec Motor :
        - Filtrer par city_id
        - Trier par created_at décroissant
        - Paginer avec skip/limit
        - Retourner (liste_de_docs, total_count)
        - Convertir ObjectId en str pour le champ "id"
        """
        filtre = {"city_id" : city_id}
        #Combien d'avis au total pour cette ville ?
        total_avis = await self.collection.count_documents(filtre)
        """
        Les avis sont rangés du plus récent au plus ancien, on a donc besoin de savoir combien d'avis
        sauter pour arriver à la bonne page 
        """ 
        skip = (page-1)*page_size
        #Cherher, trier du plus récent au plus ancien, découper la page
        cursor=(
            self.collection.find(filtre)
            .sort("created_at", -1)
            .skip(skip)
            .limit(page_size)
        )
        #Convertir ObjectId en str pour le champ "id"
        docs = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            docs.append(doc)
        return docs, total_avis
        
        

    async def create_review(self, city_id: int, review_data: dict) -> dict:
        """Crée un nouvel avis pour une ville.

        TODO: Implémenter :
        - Ajouter city_id et created_at au document
        - Insérer dans la collection reviews
        - Retourner le document créé (avec id converti en str)
        """
        #Ajouter city_id et created_at au document
        doc = {
            **review_data, #Copie tous ce qu'il y a dans review data
            "city_id": city_id,
            "created_at": datetime.now(timezone.utc),
        }
        result = await self.collection.insert_one(doc) #Insertion de la collection

        doc.pop("_id", None)
        doc["id"] = str(result.inserted_id)
        return doc #retour du document créer

    async def get_average_rating(self, city_id: int) -> Optional[float]:
        """Calcule la note moyenne pour une ville.

        TODO: Implémenter un pipeline d'agrégation MongoDB :
        - $match par city_id
        - $group avec $avg sur rating
        """
        """
        on met tous les avis ensuite dans un seul paquet, et on calcul la moyenne du champ
        rating dans ce paquet
        """
        pipeline = [
            {"$match": {"city_id": city_id}},
            {"$group": {"_id": None, "avg_rating": {"$avg": "$rating"}}},
        ]

        resultats = await self.collection.aggregate(pipeline).to_list(length=1)

        if not resultats:
            return None

        moyenne = resultats[0].get("avg_rating")
        if moyenne is None:
            return None
        return round(moyenne, 1)
