# ADR 006 : Stratégie de déploiement, livraison du modèle et retour arrière (Rollback)

**Date :** 30/11/2026 · **Fait par :** Hajar Belhachmi

## Contexte

Le système MaintAI de prédiction de panne doit être déployé sur une machine cliente de manière fiable, reproductible et sécurisée. Deux contraintes principales doivent être respectées : la machine de déploiement ne doit nécessiter ni installation locale de Python ni présence du code source, et le système doit permettre un retour rapide à une version précédente en cas de problème.

## Options étudiées

1. **Option A : Déploiement à partir du code source (`git pull` et exécution locale)**
   - *Avantages :* méthode simple à mettre en place, sans nécessiter de registre d'images Docker.
   - *Inconvénients :* nécessite Python et les dépendances sur la machine cible ; risque de différences entre les environnements ; retour arrière nécessitant des manipulations manuelles du code et de ses dépendances.

2. **Option B : Déploiement avec une image Docker publiée sur GHCR, un modèle livré séparément et Docker Compose**
   - *Avantages :*
     - Image Docker construite et testée automatiquement par GitHub Actions.
     - Publication des versions sur GitHub Container Registry (GHCR), avec des tags tels que `v0.5.0`.
     - Environnement Python et dépendances intégrés dans le conteneur.
     - Séparation entre l'image applicative et les fichiers du modèle et des données, transférés séparément sur la machine de déploiement.
     - Possibilité de revenir à une version précédente en modifiant la variable `MAINTAI_IMAGE` dans le fichier `.env`.
   - *Inconvénients :*
     - Nécessite une connexion au registre GHCR pour récupérer les images.
     - Nécessite Docker et Docker Compose sur la machine cible.
     - Nécessite de transférer et de maintenir les fichiers du modèle et des données dans les dossiers prévus.

## Décision

Nous retenons l'**Option B**. L'application est conteneurisée et publiée sur GitHub Container Registry sous la forme de l'image `ghcr.io/hajar0314/maintai:v0.5.0`. Le déploiement est réalisé avec Docker Compose à partir du fichier `compose.yaml`, tandis que les variables de configuration et les informations sensibles sont définies dans le fichier `.env`.

Le modèle entraîné et les données nécessaires sont conservés séparément dans les dossiers `models/` et `data/` de la machine de déploiement. Cette organisation permet d'exécuter l'application sans installer Python ni récupérer le code source sur la machine cliente.

## Conséquences

- Déploiement plus portable et reproductible grâce à la conteneurisation.
- Absence de dépendance à une installation locale de Python sur la machine cible.
- Séparation entre l'application conteneurisée, le modèle entraîné et les données.
- Gestion des versions facilitée grâce aux tags Docker publiés sur GHCR.
- Possibilité de réaliser un rollback en modifiant `MAINTAI_IMAGE` dans le fichier `.env`, puis en exécutant :

```bash
docker compose pull
docker compose up -d
```

- Surveillance de l'application à travers les logs des conteneurs avec `docker compose logs api` et vérification de la dérive avec `docker compose exec api python -m maintai.drift`.
- Le transfert et la mise à jour des artefacts du modèle et des données doivent rester synchronisés avec la version de l'application déployée.