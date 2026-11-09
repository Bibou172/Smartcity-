"""Repository Neo4j — graphe de similarité et recommandations.

TODO (étudiants) : Implémenter chaque méthode avec des requêtes Cypher
via le driver Neo4j async.
"""

from __future__ import annotations

from neo4j import AsyncDriver


class Neo4jRepository:
    def __init__(self, driver: AsyncDriver):
        self.driver = driver

    async def get_similar_cities(
        self,
        city_id: int,
        k: int = 5,
    ) -> list[dict]:
        """Trouve les K villes les plus similaires via le graphe.

        TODO: Implémenter la requête Cypher :
        - MATCH sur le nœud City avec city_id
        - Traverser les relations SIMILAR_TO (pondérées)
          OU exploiter les relations STRONG_IN vers des critères communs
        - Retourner les K villes les plus proches avec :
          * city (dict des propriétés)
          * similarity_score
          * common_strengths (liste de critères communs via STRONG_IN)
        """
        # TODO: Implémenter requête Cypher MATCH SIMILAR_TO, retourner city + similarity_score + common_strengths
        raise NotImplementedError

    async def get_city_strengths(self, city_id: int) -> list[str]:
        """Récupère les points forts d'une ville (relations STRONG_IN).

        TODO: Implémenter :
        - MATCH (c:City {city_id: $city_id})-[:STRONG_IN]->(cr:Criterion)
        - RETURN cr.name
        """
        # TODO: Implémenter requête Cypher MATCH STRONG_IN -> Criterion, RETURN name
        raise NotImplementedError
