# ADR 006 : Déployer MaintAI par image publiée sur ghcr.io

Date : 30/11/2026 · Auteurs : Wiam Souili, …

## Contexte
Jusqu'au TP6, l'image Docker n'existait que sur le PC qui l'avait construite, et les tests ne tournaient que si quelqu'un pensait à lancer `pytest`. Le chef de projet exige que la version en service soit une version testée, installable sur un autre PC sans Python ni code source, et remplaçable par la précédente en une minute.

## Options étudiées
1. **Copier le code et construire l'image sur le PC de déploiement** (`git clone` + `docker build`) : simple, mais il faut Git et le code sur chaque machine, la construction est longue, et rien ne garantit que l'image construite est celle qui a passé les tests.
2. **Publier l'image construite par la CI sur ghcr.io, et la télécharger** : l'image qui tourne est exactement celle qui a passé les tests ; le PC de déploiement n'a besoin que de Docker. Il faut rendre le paquet public (ou s'authentifier) et gérer les tags.
3. **Plateforme gérée (Kubeflow, Azure ML)** : mise à l'échelle, déploiements planifiés et surveillance intégrée, mais un cluster Kubernetes ou un abonnement cloud à administrer : disproportionné pour un modèle et une équipe.

## Décision
Option 2. À chaque tag `v*`, le workflow `.github/workflows/ci.yml` teste, construit puis publie `ghcr.io/<compte>/maintai:<tag>` ; le mot de passe est le `GITHUB_TOKEN` temporaire du run, jamais écrit dans le dépôt.

- **Arrivée de l'image** : sur le PC de déploiement, un dossier contenant `compose.yaml` (dossier `deploy/`) et un `.env` écrit à la main (`MAINTAI_IMAGE=ghcr.io/<compte>/maintai:v0.5.0`, la clé d'API). `docker compose up -d` télécharge l'image : pas de `build`.
- **Arrivée du modèle** : l'image ne contient ni modèle ni données. Ils viennent de l'artefact `maintai-modele` du **même run** que l'image (`models/` et `data/sensors.csv`), dézippé à côté de `compose.yaml` et monté en volumes (lecture seule). Modèle et image viennent donc du même commit testé.
- **Retour arrière** : la version qui tourne est une seule ligne du `.env`. On remet l'ancien tag dans `MAINTAI_IMAGE` (par exemple `v0.5.0`), puis `docker compose up -d` : Compose recrée uniquement le conteneur dont l'image change. Durée mesurée : de l'ordre de quelques secondes (à reporter dans le compte rendu).

## Conséquences
- **Facilite** : reproductibilité (même image partout), déploiement et retour arrière en une commande, aucune installation de Python sur le serveur, traçabilité (un tag = un commit = un run vert).
- **Coûte** : le modèle et l'image sont deux objets à garder synchronisés à la main (artefact du bon run avec le bon tag) ; les artefacts GitHub expirent (90 jours par défaut) ; le paquet ghcr.io doit être public ou le PC doit s'authentifier ; le `.env` (clé d'API) est géré à la main hors de Git ; pas de mise à jour automatique ni de répartition de charge.
- **À surveiller** : la dérive des données (`python -m maintai.drift`, `/stats`) ; un modèle réentraîné sur de nouvelles données impose un nouveau tag et un nouvel artefact. Si le nombre de modèles, de machines ou d'équipes augmente, reconsidérer l'option 3.