# Démarrer les bases de données NoSQL avec Docker Compose

Ce document explique comment lancer **MongoDB** et **Neo4j** en local avec Docker Compose pour le projet **SmartCity Explorer (Édition 100% NoSQL)**.

## Démarrer les services

À la racine du projet :

```bash
docker compose up -d
```

Vérifiez que les deux conteneurs (`smartcity-mongo` et `smartcity-neo4j`) sont `healthy` :

```bash
docker compose ps
```

## Ports et accès

| Service | Port(s) | Usage |
| :--- | :--- | :--- |
| **MongoDB** | **27017** | Collections `cities` (villes + scores imbriqués) et `reviews` (avis) via Motor |
| **Neo4j** | **7474** (HTTP), **7687** (Bolt) | 7474 = Neo4j Browser UI, 7687 = Driver Python async |

## Arrêter les bases

```bash
docker compose down      # Arrête les conteneurs
docker compose down -v   # Arrête et réinitialise les volumes de données
```
