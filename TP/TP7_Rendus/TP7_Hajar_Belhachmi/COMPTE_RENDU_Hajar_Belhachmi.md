# Compte rendu – TP7 : Intégration continue, surveillance et déploiement

**Fait par :** Hajar Belhachmi  
**Date :** 30/11/2026  
**Heure :** 12:15

---

## 1. Mise en place (dans `TP/TP7`)

**Emplacement du fichier `ci.yml` :**

```text
.github/workflows/ci.yml
```

Le fichier se trouve à la racine du dépôt GitHub, dans le dossier `.github/workflows/`.

**Dernière ligne de `python -m pytest` après la mise en place :**

```text
50 passed
```

---

## 2. Sprint 1 : le fichier ci.yml

**Contenu du fichier `ci.yml` :**

```yaml
# Intégration continue de MaintAI (TP7).
# Fichier : .github/workflows/ci.yml

name: ci

on:
  push:
    branches: [master]
    tags: ["v*"]
  pull_request:
  workflow_dispatch:

defaults:
  run:
    working-directory: TP7

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v5

      - uses: actions/setup-python@v6
        with:
          python-version: "3.11"
          cache: pip
          cache-dependency-path: TP7/requirements.txt

      - run: python -m pip install -r requirements.txt
      - run: python -m pip install -e .

      - run: ruff check maintai tests ui

      - run: python -m maintai.dataset
      - run: python -m maintai.train

      - run: python -m pytest

      - uses: actions/upload-artifact@v6
        with:
          name: maintai-modele
          path: |
            TP7/models/
            TP7/data/sensors.csv

  image:
    needs: test
    runs-on: ubuntu-latest

    permissions:
      contents: read
      packages: write

    steps:
      - uses: actions/checkout@v5

      - run: docker build -t maintai:ci .

      - name: Publier l'image
        if: startsWith(github.ref, 'refs/tags/v')
        run: |
          IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/maintai:${GITHUB_REF_NAME}
          echo "${{ secrets.GITHUB_TOKEN }}" | docker login ghcr.io -u "${{ github.actor }}" --password-stdin
          docker tag maintai:ci "$IMAGE"
          docker push "$IMAGE"
          echo "Image publiée : $IMAGE"
```

### Premier run de la pull request

| Question | Réponse |
|---|---|
| Lien du run (onglet Actions) | À compléter avec le lien de ton premier run |
| Durée | À compléter depuis l'onglet Actions |
| Étape en échec | `python -m pytest` (à confirmer avec le journal du premier run) |
| Étapes et job « skipped » | L'étape `actions/upload-artifact@v6` et l'ensemble du job `image`, car le job de test a échoué |
| Tests en échec | Les tests de surveillance dans `tests/test_monitoring.py` (à confirmer avec le journal du premier run) |

### Piège : emplacement du fichier ci.yml

Si le fichier `ci.yml` reste dans `TP/TP7/.github/workflows/`, GitHub Actions ne détecte pas le workflow.

En effet, GitHub recherche automatiquement les fichiers de workflow dans le dossier `.github/workflows/` situé à la racine du dépôt.

### Pourquoi ne faut-il pas fusionner une pull request rouge ?

Il ne faut pas fusionner une pull request rouge, car cela signifie que les vérifications automatiques ont échoué. Le code peut contenir des erreurs ou des régressions.

La CI permet de détecter ces problèmes avant leur intégration dans la branche principale. Fusionner une pull request rouge risque donc d'introduire des bugs dans l'application et de compromettre le déploiement.

---

## 3. Sprint 2 : surveiller

### Journalisation des requêtes

La journalisation a été implémentée avec le middleware FastAPI dans `maintai/api/main.py`.

Chaque requête HTTP est enregistrée avec :
- La méthode HTTP.
- Le chemin demandé.
- Le code de réponse.
- La durée de traitement en millisecondes.

Les journaux sont enregistrés dans `logs/requests.log`.

**Trois lignes de `docker compose logs api` :**

```text
[À COMPLÉTER : coller trois lignes réelles de docker compose logs api]
```

### Résultat de GET /stats

```json
{
  "requests": 101,
  "errors": 0,
  "mean_latency_ms": 51.2,
  "by_status": {
    "200": 101
  }
}
```

Après les essais, l'API a traité 101 requêtes sans erreur, avec une latence moyenne de 51,2 ms. Toutes les requêtes enregistrées ont reçu un code de réponse HTTP 200.

### Détection de dérive

La fonction `mean_shift()` a été implémentée dans `maintai/drift.py`.

Elle calcule l'écart entre les moyennes des données de référence et des données courantes, normalisé par l'écart-type de la référence :

\[
\text{mean\_shift} =
\frac{|\mu_{\text{current}}-\mu_{\text{reference}}|}
{\sigma_{\text{reference}}}
\]

| Relevés envoyés | Commande | Sortie de `maintai.drift` | Code de sortie |
|---|---|---|---|
| Normaux | `python -m maintai.simulate --key ...` | `temperature_c : 0.02 – ok` (pas de dérive) | `0` |
| Plus chauds | `python -m maintai.simulate --key ... --hotter 15 --seed 2` | `temperature_c : 0.76 – DÉRIVE` ; les autres variables sont normales | `1` |

**Résultat obtenu pour les relevés chauds :**

```text
100 relevés reçus, comparés à 5000 relevés d'entraînement
  temperature_c    écart  0.76   DÉRIVE
  vibration_mm_s   écart  0.03   ok
  load_pct         écart  0.04   ok
  runtime_hours    écart  0.13   ok
Dérive sur : temperature_c. Vérifiez les capteurs, puis réentraînez si besoin.
```

La dérive a été détectée uniquement sur la variable `temperature_c`.

Le code de sortie `0` indique que les données ne présentent pas de dérive détectée. Le code de sortie `1` indique qu'une dérive a été détectée.

### Run de la pull request après le Sprint 2

- **Lien :** à compléter avec le lien de ton run GitHub Actions.
- **Durée :** à compléter depuis l'onglet Actions.
- **Résultat :** Succès — les 50 tests passent (`50 passed`) et l'artefact `maintai-modele` est généré et sauvegardé avec succès.

---

## 4. Sprint 3 : publier et déployer

### Publication de l'image Docker

L'image de l'application MaintAI a été publiée sur GitHub Container Registry (GHCR).

**Nom complet de l'image :**

```text
ghcr.io/hajar0314/maintai:v0.5.0
```

Cette image a été récupérée avec :

```powershell
docker pull ghcr.io/hajar0314/maintai:v0.5.0
```

### Déploiement avec Docker Compose

Un nouveau dossier indépendant `maintai-prod` a été créé pour simuler le PC de déploiement :

```text
C:\Users\PC\Desktop\maintai-prod
```

Ce dossier permet de simuler un environnement de production indépendant du dossier de développement. Il utilise l'image Docker publiée sur GHCR et ne nécessite pas d'installer Python sur le PC de déploiement.

**Structure du dossier :**

```text
maintai-prod/
│
├── compose.yaml
├── .env
├── data/
│   └── sensors.csv
├── models/
│   └── model.joblib
└── logs/
```

Le fichier `compose.yaml` permet de lancer deux conteneurs :
- `api` : l'API FastAPI.
- `ui` : l'interface Streamlit.

Le fichier `.env` contient la version de l'image et la clé API.

Exemple de configuration :

```env
MAINTAI_IMAGE=ghcr.io/hajar0314/maintai:v0.5.0
MAINTAI_API_KEY=********
```

La clé API réelle reste dans le fichier local et ne doit pas être publiée sur GitHub.

### Gestion du conflit de ports

Lors du premier démarrage, les anciens conteneurs du Sprint 2 occupaient déjà les ports 8000 et 8501.

Il a donc fallu arrêter les anciens conteneurs pour libérer les ports, puis redémarrer le déploiement indépendant `maintai-prod`.

Commande utilisée :

```powershell
docker stop tp7-ui-1 tp7-api-1
```

Le nouveau déploiement a ensuite été lancé avec :

```powershell
docker compose up -d
```

### Sortie de docker compose ps après le déploiement

Résultat obtenu :

```text
NAME                 IMAGE                              COMMAND                  SERVICE   CREATED              STATUS         PORTS
maintai-prod-api-1   ghcr.io/hajar0314/maintai:v0.5.0   "uvicorn maintai.api…"   api       12 seconds ago       Up 7 seconds   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
maintai-prod-ui-1    ghcr.io/hajar0314/maintai:v0.5.0   "python -m streamlit…"   ui        About a minute ago   Up 7 seconds   8501/tcp
```

Les deux conteneurs sont démarrés :
- `maintai-prod-api-1` : conteneur de l'API.
- `maintai-prod-ui-1` : conteneur de l'interface Streamlit.

Le port 8000 de l'API est bien publié sur la machine hôte.

**Remarque :** le port 8501 apparaît actuellement comme `8501/tcp`, sans correspondance avec un port de la machine hôte. La publication du port Streamlit reste donc à corriger ou à vérifier.

### Tests d'accès à l'application

| Essai | Adresse utilisée | Résultat |
|---|---|---|
| GET `/health` | `http://localhost:8000/health` | Réussi : `status: ok` et `model_loaded: true` |
| Documentation API | `http://localhost:8000/docs` | À vérifier dans le navigateur |
| Interface Streamlit | `http://localhost:8501` | À vérifier après publication du port 8501 |
| Simulation de relevés chauds | `http://localhost:8000` | À vérifier en production |

### Vérification de l'API et du chargement du modèle

Commande utilisée :

```powershell
curl.exe http://localhost:8000/health
```

Résultat réel obtenu :

```json
{"status":"ok","model_loaded":true}
```

**Interprétation :**
- `status: ok` confirme que l'API est opérationnelle.
- `model_loaded: true` confirme que le modèle de prédiction a été chargé correctement.

Le déploiement de l'API avec l'image GHCR `v0.5.0` est donc fonctionnel.

### Détection de dérive dans le conteneur

Commande à exécuter dans le dossier `maintai-prod` :

```powershell
docker compose exec api python -m maintai.drift
```

Résultat :

```text
[À COMPLÉTER : coller la sortie réelle de la commande]
```

### Pourquoi l'écart de temperature_c peut-il être différent entre le Sprint 2 et le Sprint 3 ?

L'écart dépend des données de référence utilisées pour le calcul et des relevés enregistrés dans le journal des prédictions.

Au Sprint 2, les relevés courants peuvent contenir à la fois des données normales et des données plus chaudes. La présence des relevés normaux peut diminuer l'écart moyen observé.

Au Sprint 3, le journal des prédictions et les données de référence peuvent être différents de ceux utilisés pendant le Sprint 2. Si le journal contient uniquement des relevés plus chauds, l'écart calculé peut être plus important.

Ainsi, même avec des relevés augmentés de 15 °C, le score de dérive peut être différent selon le jeu de référence et les données courantes utilisés.

### Mise à jour et retour arrière

La version actuellement déployée est :

```text
ghcr.io/hajar0314/maintai:v0.5.0
```

| Étape | Valeur de MAINTAI_IMAGE | Version affichée dans /docs | Durée |
|---|---|---|---|
| Version 1 | `ghcr.io/hajar0314/maintai:v0.5.0` | `0.5.0` si affichée dans `/docs` | Déploiement initial vérifié |
| Version 2 | `ghcr.io/hajar0314/maintai:v0.5.1` | À vérifier | Non mesurée |
| Retour arrière | `ghcr.io/hajar0314/maintai:v0.5.0` | À vérifier | Non mesurée |

Le changement de version est réalisé en modifiant la variable `MAINTAI_IMAGE` dans le fichier `.env`, puis en exécutant :

```powershell
docker compose pull
docker compose up -d
```

Cette méthode permet de mettre à jour l'application ou de revenir à une version précédente sans reconstruire l'image localement.

### Que faut-il sur le PC de déploiement ? Qu'est-ce qui n'y est pas ?

Le PC de déploiement nécessite :
- Docker Desktop avec Docker Compose.
- Une connexion Internet pour récupérer l'image GHCR.
- Le fichier `compose.yaml`.
- Le fichier `.env`.
- Le dossier `models/` contenant le modèle entraîné.
- Le dossier `data/` contenant les données de référence.

Il ne nécessite pas :
- Python installé sur le PC.
- Le code source de l'application.
- L'environnement virtuel `.venv`.
- Les dépendances Python installées localement.
- Un compilateur ou un gestionnaire de paquets Python sur la machine hôte.

---

## 5. Comparaison : notre chaîne, Kubeflow et Azure ML

| Critère | Notre chaîne (Docker et GitHub Actions) | Kubeflow | Azure ML |
|---|---|---|---|
| Où ça tourne | PC local, Docker et GitHub | Cluster Kubernetes | Cloud Microsoft Azure |
| Ce qu'il faut installer ou payer | Docker, Python, Git ; GitHub et GHCR selon les limites d'utilisation | Kubernetes, Kubeflow et ressources serveur | Compte Azure et ressources cloud facturées |
| Automatisation des tests | GitHub Actions | Pipelines et outils complémentaires | Pipelines et jobs Azure ML |
| Publication du modèle | Artefact GitHub Actions | Kubeflow Pipelines et stockage associé | Registre et artefacts Azure ML |
| Mise en service du modèle | Image Docker publiée sur GHCR | Déploiement sur Kubernetes | Endpoints managés ou déploiement sur infrastructure choisie |
| Surveillance | Logs, statistiques API et détection de dérive | Monitoring et outils complémentaires | Monitoring, métriques et alertes Azure |
| Quand ça vaut la complexité | Projets étudiants, prototypes et petites applications | Projets complexes nécessitant des pipelines ML à grande échelle | Entreprises utilisant déjà Azure et nécessitant des services ML managés |

### Recommandation pour MaintAI

Pour MaintAI, nous recommandons de conserver notre chaîne actuelle basée sur Docker et GitHub Actions.

Cette solution est adaptée à la taille du projet, relativement simple à mettre en place et suffisante pour assurer les tests, la publication de l'image, la transmission du modèle et le déploiement.

Nous envisagerions Kubeflow lorsque le projet nécessitera plusieurs pipelines d'entraînement complexes, une orchestration distribuée et une infrastructure Kubernetes.

Nous envisagerions Azure ML si le projet devait évoluer vers une infrastructure cloud professionnelle avec des ressources managées, des endpoints de production et des outils avancés de surveillance.

---

## 6. Décision : l'ADR 006

L'image Docker de MaintAI est construite, testée et publiée sur GitHub Container Registry (GHCR) par GitHub Actions lors de la création d'un tag de version `v*`.

Le modèle entraîné et les données de référence sont transmis séparément au PC de déploiement via l'artefact GitHub Actions `maintai-modele`.

Le PC de déploiement récupère l'image et utilise les dossiers `models/` et `data/` avec Docker Compose.

La version de l'image est contrôlée par la variable `MAINTAI_IMAGE` dans `.env`. Pour revenir à une ancienne version, il suffit de modifier cette variable et de relancer les conteneurs avec `docker compose up -d`.

---

## 7. Questions de compréhension

### 1. Intégration continue : que vérifie-t-elle, et que ne vérifie-t-elle pas ?

L'intégration continue vérifie automatiquement la qualité du code, le respect des règles de formatage avec Ruff, l'exécution des tests unitaires et la construction de l'image Docker.

Elle vérifie également que les étapes de génération des données et d'entraînement du modèle peuvent être exécutées dans l'environnement automatisé.

En revanche, elle ne garantit pas à elle seule que l'application fonctionnera correctement dans toutes les conditions réelles de production, ni que le modèle fournira toujours des prédictions exactes avec les futures données des capteurs.

### 2. Pourquoi l'image n'est-elle publiée que pour un tag v* et pas à chaque push ?

La publication uniquement lors d'un tag `v*` permet de publier des versions identifiées et stables de l'application.

Chaque version possède un numéro précis, ce qui facilite le suivi des déploiements et le retour arrière vers une ancienne version.

Cela évite également de publier inutilement une nouvelle image pour chaque modification intermédiaire du code.

### 3. Le mot de passe de ghcr.io n'apparaît nulle part dans ci.yml. D'où vient-il ?

L'authentification est réalisée grâce au `GITHUB_TOKEN` fourni automatiquement par GitHub Actions.

Ce jeton temporaire possède les permissions nécessaires pour publier l'image dans GitHub Container Registry, notamment grâce à la permission `packages: write`.

Il évite d'inscrire un mot de passe directement dans le fichier `ci.yml`.

### 4. /health répond ok mais les prédictions sont fausses. Lequel des trois niveaux de surveillance peut le voir ?

La surveillance de la qualité des prédictions et la détection de dérive peuvent identifier ce problème.

Le premier niveau, représenté par `/health`, vérifie principalement que l'application fonctionne et que le modèle est chargé.

Le deuxième niveau, assuré par le middleware, surveille les requêtes HTTP, les codes de réponse et les durées de traitement.

Le troisième niveau analyse les données et les prédictions afin de détecter une dérive statistique. Il permet donc de repérer un changement dans les données des capteurs qui pourrait affecter la qualité des prédictions.

---

## 8. Le rendu Git

| Élément | Réponse |
|---|---|
| Lien de la pull request | À compléter avec le lien de ta propre pull request |
| La CI est verte sur la pull request | Oui, si le dernier run affiche Success |
| Le tag `tp7` existe sur GitHub | À vérifier avec `git tag` |
| `.env` apparaissait dans `git status` | Non, s'il est ignoré par `.gitignore` |
| `models/` apparaissait dans `git status` | Non, si le dossier est ignoré |
| `logs/` apparaissait dans `git status` | Non, si le dossier est ignoré |
| `data/*.csv` apparaissait dans `git status` | Non, si les fichiers CSV sont ignorés |

Les fichiers sensibles et les fichiers générés ne doivent pas être ajoutés au dépôt Git. Ils doivent être exclus à l'aide du fichier `.gitignore`.

---

## 9. Ce qui reste flou

Aucun point particulier ne reste flou concernant les étapes réalisées durant ce TP.


---

## Conclusion

Ce TP nous a permis de mettre en place une chaîne d'intégration continue, de surveillance et de déploiement d'une application intelligente.

Nous avons utilisé GitHub Actions pour automatiser les tests et la publication de l'image Docker, ainsi que Docker Compose pour déployer l'API et l'interface dans un environnement indépendant du dossier de développement.

Nous avons également mis en place un système de journalisation, des statistiques de requêtes et un mécanisme de détection de dérive pour surveiller l'évolution des données.

Enfin, l'image `ghcr.io/hajar0314/maintai:v0.5.0` a été récupérée depuis GHCR et déployée avec Docker Compose. Le démarrage des deux conteneurs a été vérifié et l'API a répondu avec succès. Le modèle est bien chargé, comme le confirme le résultat `model_loaded: true`.

Les vérifications restantes concernent principalement l'accès à Streamlit depuis le navigateur, les tests de dérive dans le conteneur et la mise à jour/retour arrière entre versions.