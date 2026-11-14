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

        """
        query = (
            "MATCH (a:City {city_id: $city_id})-[r:SIMILAR_TO]-(b:City) "
            "OPTIONAL MATCH (a)-[:STRONG_IN]->(cr:Criterion)<-[:STRONG_IN]-(b) "
            "RETURN properties(b) AS city, "
            "r.common_strengths AS similarity_score, "
            "collect(cr.name) AS common_strengths "
            "ORDER BY similarity_score DESC "
            "LIMIT $k"
        )
        async with self.driver.session() as session:
            result = await session.run(query, city_id=city_id, k=k)
            records = await result.data()
        return records
       

    async def get_city_strengths(self, city_id: int) -> list[str]:
        """Récupère les points forts d'une ville (relations STRONG_IN).

        """
        query = (
            "MATCH (c:City {city_id: $city_id})-[:STRONG_IN]->(cr:Criterion) "
            "RETURN cr.name AS name"
        )
        async with self.driver.session() as session:
            result = await session.run(query, city_id=city_id)
            records = await result.data()
        return [record["name"] for record in records]