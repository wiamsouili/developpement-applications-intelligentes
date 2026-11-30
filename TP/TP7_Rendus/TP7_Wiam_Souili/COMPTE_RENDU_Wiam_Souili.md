# Compte rendu · TP7 : intégration continue, surveillance et déploiement

**Groupe :** …  ·  **Membres :** Wiam Souili, …  ·  **Date :** 30/11/2026

> Légende : les réponses de **réflexion et de code** sont rédigées. Les cases marquées **⚠ À COMPLÉTER**
> dépendent de vos vrais runs GitHub, de votre PC et de celui de votre camarade (liens, durées, IP, captures) :
> elles ne peuvent être remplies qu'en faisant la manipulation. Les valeurs « attendues » indiquées viennent
> du polycopié ou d'un calcul sur les mêmes données : remplacez-les par ce que **vous** observez.

---

## 1. Mise en place (dans `TP/TP7`)

Où se trouve votre fichier `ci.yml` dans le dépôt (chemin complet depuis la racine) ?

`.github/workflows/ci.yml`, à la racine du dépôt (et non dans `TP/TP7/.github`).

Dernière ligne de `python -m pytest` après la mise en place :

```
⚠ À COMPLÉTER. Attendu avec le starter : 8 failed, 42 passed
```

## 2. Sprint 1 : le fichier ci.yml

Votre fichier `ci.yml` (les deux jobs) :

```yaml
# Intégration continue de MaintAI (TP7).
# GitHub ne lit ce fichier qu'à la racine du dépôt : .github/workflows/ci.yml
# À chaque push sur main et à chaque pull request : lint, entraînement, tests, image Docker.
# À chaque tag v* (v0.5.0, v0.5.1...) : l'image est en plus publiée sur ghcr.io.

name: ci

on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:

defaults:
  run:
    working-directory: TP/TP7          # le projet est dans ce dossier du dépôt

jobs:
  test:
    runs-on: ubuntu-latest             # une machine Linux neuve, prêtée par GitHub
    steps:
      - uses: actions/checkout@v5      # 1. récupérer le code du commit
      - uses: actions/setup-python@v6  # 2. installer Python, comme sur nos PC
        with:
          python-version: "3.11"
          cache: pip
          cache-dependency-path: TP/TP7/requirements.txt
      - run: pip install -r requirements.txt   # 3. les bibliothèques (versions figées)...
      - run: pip install -e .                  #    ...puis le package maintai, en mode éditable
      - run: ruff check maintai tests ui       # 4. le style
      - run: python -m maintai.dataset         # 5. les données...
      - run: python -m maintai.train           #    ...puis le modèle
      - run: python -m pytest                  # 6. les tests
      - uses: actions/upload-artifact@v6       # 7. le modèle produit, téléchargeable depuis la page du run
        with:
          name: maintai-modele
          path: |
            TP/TP7/models/
            TP/TP7/data/sensors.csv

  image:
    needs: test                        # ne démarre que si le job test est vert
    runs-on: ubuntu-latest
    permissions:
      contents: read                   # lire le code du dépôt
      packages: write                  # publier l'image sur ghcr.io
    steps:
      - uses: actions/checkout@v5
      - run: docker build -t maintai:ci .
      - name: Publier l'image (tags v* seulement)
        if: startsWith(github.ref, 'refs/tags/v')   # seulement pour un tag v0.5.0, v0.5.1...
        run: |
          IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/maintai:${GITHUB_REF_NAME}
          echo "${{ secrets.GITHUB_TOKEN }}" | docker login ghcr.io -u "${{ github.actor }}" --password-stdin
          docker tag maintai:ci "$IMAGE"
          docker push "$IMAGE"
          echo "Image publiée : $IMAGE"
```

Le premier run de la pull request (avant d'avoir écrit `ci.yml`, ou avec le starter incomplet) :

| Question | Réponse |
|---|---|
| lien du run (onglet Actions) | ⚠ À COMPLÉTER |
| durée | ⚠ À COMPLÉTER |
| étape en échec | ⚠ À COMPLÉTER (attendu : `python -m pytest`, puis `ruff` ou `docker build` selon l'état du code) |
| étapes et job « skipped » | Les étapes suivant l'étape rouge du job `test` (dont l'envoi de l'artefact) et tout le job `image` (il dépend de `test` via `needs`) |
| tests en échec (journal de l'étape rouge) | ⚠ À COMPLÉTER : ceux de `tests/test_monitoring.py` (log des requêtes, `/stats`, journal des prédictions, `mean_shift`) |

**Piège.** Avec `ci.yml` resté dans `TP/TP7/.github/workflows/`, que montre l'onglet Actions ? Pourquoi ?

L'onglet Actions reste vide : GitHub ne cherche les workflows que dans `.github/workflows/` à la **racine** du dépôt. Un fichier plus profond n'est jamais lu, donc aucun run ne démarre, ni rouge ni vert. C'est aussi pourquoi `pytest` signale « 10 failed » et demande de déplacer le dossier.

Pourquoi ne faut-il pas fusionner une pull request rouge ?

Rouge signifie qu'une vérification automatique a échoué (style, test ou construction de l'image). Fusionner mettrait ce défaut dans `main`, que tout le monde récupère et d'où partent les tags et les images déployées : la garantie « le code de `main` passe toujours les tests » serait perdue, et chaque camarade qui fait `git pull` hériterait du problème.

## 3. Sprint 2 : surveiller

Trois lignes de `docker compose logs api` (forme attendue, à remplacer par vos lignes) :

```
INFO GET /health 200 2.8 ms
INFO POST /v1/predict 401 2.8 ms
INFO POST /v1/predict 422 1.4 ms
```

Réponse de `GET /stats` après vos essais (forme attendue) :

```
{"requests":3,"errors":0,"mean_latency_ms":2.3,"by_status":{"200":1,"401":1,"422":1}}
```

`errors` ne compte que les 5xx (pannes côté serveur) : un 401 ou un 422 est une erreur du client.

| Relevés envoyés | Commande | Sortie de `python -m maintai.drift` (variable, écart) | Code de sortie |
|---|---|---|---|
| normaux | `simulate --key ...` | 50 relevés, tous les écarts ≤ 0,12 (température ≈ 0,02) : `ok` | 0 |
| puis plus chauds | `simulate --key ... --hotter 15 --seed 2` | 100 relevés cumulés : `temperature_c` ≈ 0,76 : **DÉRIVE** ; les trois autres variables restent `ok` | 1 |

(Valeurs calculées sur les mêmes jeux : 50 relevés `seed=1`, puis 50 relevés `seed=2` + 15 °C, contre `data/sensors.csv`. Le polycopié affiche 0,77 : à ±0,01 selon les données. ⚠ Vérifiez avec vos propres sorties et `echo %errorlevel%`.)

Le run de la pull request après le sprint 2 : lien, durée, résultat.

⚠ À COMPLÉTER : lien du run, durée (≈ 2 min 42 s dans le polycopié), résultat attendu : vert, `50 passed`.

## 4. Sprint 3 : publier et déployer

Le nom complet de l'image publiée (dernière ligne de l'étape « Publier l'image ») :

```
ghcr.io/<compte en minuscules>/maintai:v0.5.0        ⚠ À COMPLÉTER avec votre compte
```

Sur le PC de déploiement (prénom du membre : ⚠ …), sortie de `docker compose ps` :

```
⚠ À COMPLÉTER (deux services : api sur 8000, ui sur 8501)
```

| Essai, depuis un **autre** PC | Adresse utilisée | Réponse |
|---|---|---|
| `GET /health` | `http://<IP>:8000/health` | ⚠ attendu : `{"status":"ok","model_loaded":true}` |
| l'interface Streamlit | `http://<IP>:8501` | ⚠ la page MaintAI s'affiche |
| `simulate --url ... --hotter 15` | `--url http://<IP>:8000` | ⚠ attendu : « 50 relevés envoyés à http://<IP>:8000 : N alertes » |

Sortie de `docker compose exec api python -m maintai.drift` sur le PC de déploiement :

```
⚠ À COMPLÉTER. Attendu : 50 relevés reçus ... temperature_c écart ≈ 1,5  DÉRIVE
```

Pourquoi l'écart de `temperature_c` est-il plus grand ici qu'au sprint 2, pour des relevés aussi chauds ?

Le journal `predictions.jsonl` du PC de déploiement est neuf : il ne contient que les 50 relevés chauds (+15 °C). Au sprint 2, le journal mélangeait 50 relevés normaux et 50 relevés chauds : la moyenne reçue n'était décalée que de la moitié de 15 °C, soit ≈ 0,76 écart-type. Ici, toute la moyenne est décalée de ≈ 15 °C, soit ≈ 1,5 écart-type (σ ≈ 10 °C). La dérive mesurée dépend de la proportion de relevés anormaux dans la fenêtre observée : un journal qui garde tout l'historique « dilue » une dérive récente.

Mise à jour puis retour arrière :

| Étape | Valeur de `MAINTAI_IMAGE` | Version affichée dans `/docs` | Durée |
|---|---|---|---|
| version 1 | `ghcr.io/<compte>/maintai:v0.5.0` | 0.5.0 | ⚠ |
| version 2 | `ghcr.io/<compte>/maintai:v0.5.1` | 0.5.1 | ⚠ |
| retour arrière | `ghcr.io/<compte>/maintai:v0.5.0` | 0.5.0 | ⚠ (≈ 7 s dans le polycopié) |

Que faut-il sur le PC de déploiement ? Qu'est-ce qui n'y est **pas** ?

Il faut : Docker Desktop, un dossier avec `compose.yaml`, un `.env` écrit à la main (`MAINTAI_IMAGE`, `MAINTAI_API_KEY`), et `models/` + `data/` de l'artefact `maintai-modele` du même run. Il n'y a **pas** : Python, le code source, Git, le dépôt, ni de construction d'image (`docker build`) : l'image est téléchargée sur ghcr.io. Le `.env` et le modèle ne passent jamais par Git.

## 5. Comparaison : MLflow + Docker + GitHub Actions, Kubeflow, Azure ML

| Critère | Notre chaîne (MLflow, DVC, Docker, Actions) | Kubeflow | Azure ML |
|---|---|---|---|
| Où ça tourne | Un PC, GitHub Actions (machine prêtée) et Docker Desktop ; tout dans le dépôt | Un cluster Kubernetes (sur site ou cloud) | Le cloud Microsoft, service géré |
| Ce qu'il faut installer ou payer | Rien à payer pour ce volume (Actions et ghcr.io gratuits dans les limites) ; Docker, Git, Python | Un cluster Kubernetes à installer, exploiter et payer (nœuds, GPU éventuels) ; compétences DevOps | Un abonnement Azure ; payé à la minute de calcul et au stockage |
| Suivi des expériences | MLflow (`mlflow ui`, `mlflow.db`) ; DVC pour les versions des données | Métadonnées de pipeline et d'expériences intégrées ; MLflow possible en complément | Suivi des jobs et métriques intégré (compatible MLflow) |
| Pipeline d'entraînement planifié | Manuel ou déclenché par un push/tag ; planification possible via `schedule:` dans Actions, mais sans orchestration de dépendances | Kubeflow Pipelines : composants, étapes en conteneurs, exécutions récurrentes | Jobs et pipelines Azure ML, planifiables, sur clusters de calcul |
| Mise en service du modèle | Image Docker sur ghcr.io, `docker compose up -d` ; retour arrière par le tag dans `.env` | Serving sur Kubernetes (par exemple KServe), mises à jour progressives | Endpoints gérés (en ligne ou par lots), déploiements bleu/vert |
| Surveillance | Faite à la main : journal, `/stats`, `python -m maintai.drift` | À brancher soi-même (Prometheus, outils de dérive) | Surveillance de modèle et de dérive proposée par la plateforme |
| Quand ça vaut la complexité | Un modèle, une petite équipe, peu de machines, budget nul : notre cas | Nombreux modèles, ré-entraînements planifiés, gros volumes, GPU, plusieurs équipes, et une équipe capable d'exploiter Kubernetes | L'entreprise est déjà sur Azure, ne veut pas gérer des serveurs, accepte de payer à l'usage |

Pour MaintAI aujourd'hui, que recommandez-vous, et à partir de quand changeriez-vous d'avis ?

Je recommande de **garder notre chaîne** : un seul modèle, une seule équipe, des données synthétiques et un déploiement qui tient en un `docker compose up -d`. Elle est gratuite, reproductible (image testée, tag = commit) et chaque étape est compréhensible. Je changerais d'avis si (a) le nombre de modèles ou de machines croît au point que les copies manuelles d'artefacts et de `.env` deviennent source d'erreurs, (b) il faut ré-entraîner régulièrement sur de gros volumes ou des GPU, (c) plusieurs équipes doivent partager pipelines et modèles, ou (d) l'entreprise impose déjà Azure ou Kubernetes. Azure ML serait alors le choix si l'entreprise est déjà sur Azure ; Kubeflow si elle exploite déjà Kubernetes.

## 6. Décision : l'ADR 006

Dans `docs/adr/006-deploiement.md` : comment l'image et le modèle arrivent sur le PC de déploiement, et comment revenir en arrière. Résumez en deux phrases :

À chaque tag `v*`, la CI teste puis publie l'image `ghcr.io/<compte>/maintai:<tag>` et garde le modèle dans l'artefact du même run ; le PC de déploiement n'a que Docker, un `compose.yaml`, un `.env` et ce modèle. Le retour arrière consiste à remettre l'ancien tag dans `MAINTAI_IMAGE` puis à relancer `docker compose up -d` (quelques secondes), au prix de devoir garder image, modèle et `.env` synchronisés à la main.

## 7. Questions de compréhension

1. Intégration continue : que vérifie-t-elle, et que ne vérifie-t-elle pas ?
   Elle vérifie, sur une machine neuve, que le projet s'installe, respecte le style (`ruff`), s'entraîne, passe les tests et que l'image Docker se construit. Elle ne vérifie pas la qualité du modèle sur des données réelles, ni la dérive des données en production, ni que le service tourne correctement sur la machine de déploiement (réseau, pare-feu, `.env`, modèle monté), ni les cas que les tests ne couvrent pas.
2. Pourquoi l'image n'est-elle publiée que pour un tag `v*`, et pas à chaque push ?
   Un tag désigne une version volontaire, numérotée et testée : on ne publie que ce qu'on est prêt à déployer, avec un nom stable permettant le retour arrière. Publier à chaque push remplirait le registre de versions intermédiaires, risquerait de mettre en service du code non relu et rendrait les versions indiscernables.
3. Le mot de passe de ghcr.io n'apparaît nulle part dans `ci.yml`. D'où vient-il ?
   De `secrets.GITHUB_TOKEN` : GitHub génère automatiquement, pour chaque run, un jeton temporaire, dont les droits sont ceux déclarés dans `permissions` (`packages: write`). Il expire à la fin du run, donc rien de secret n'est écrit ni dans le dépôt ni dans le fichier.
4. `/health` répond `ok` mais les prédictions sont fausses. Lequel des trois niveaux de surveillance peut le voir ?
   Le niveau 3, le modèle : `python -m maintai.drift` compare les relevés reçus (`logs/predictions.jsonl`) aux données d'entraînement. `/health` (niveau 1) ne dit que « le service répond et le modèle est chargé » ; `/stats` et le journal (niveau 2) ne voient que codes et durées. Un modèle que le monde a dépassé répond 200 avec de mauvaises prédictions.

## 8. Le rendu Git

- Lien de la pull request : ⚠ À COMPLÉTER
- La CI est verte sur la pull request : ⚠ oui / non
- Le tag `tp7` existe sur GitHub : ⚠ oui / non
- `git status` avant le commit : `.env`, `models/`, `logs/` ou `data/*.csv` apparaissaient-ils ? Non : ils sont dans `.gitignore`. ⚠ Vérifiez chez vous.

## 9. Ce qui reste flou

rien 