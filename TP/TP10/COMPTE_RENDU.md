# Compte rendu · TP10 : MaintAI 1.0, mesuré, expliqué, documenté

**Groupe :** …  ·  **Membres :** …  ·  **Date :** …

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP10.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).
> Quand une partie demande une **prédiction**, écrivez-la **avant** d'exécuter, et ne la corrigez pas ensuite.

---

## 1. Mise en place (dans `TP/TP10`)

Dernière ligne de `python -m pytest` avant d'écrire le moindre code :

```
À coller : la sortie obtenue sur votre PC
```

## 2. Sprint 1 : mesurer, puis choisir le seuil par le coût

**Prédiction.** Avec une panne ratée à 10 000 DH et une fausse alerte à 1 500 DH, le seuil le moins cher sera-t-il plus haut ou plus bas que 0,3 ? Pourquoi ?

Plus bas : une panne ratée coûte environ 6,7 fois plus qu'une fausse alerte, il vaut donc la peine d'alerter plus tôt.

Vos fonctions `matrice_confusion`, `metriques`, `cout`, `meilleur_seuil` et `seuil_theorique` :

```python
def matrice_confusion(y_vrai, proba, seuil: float) -> dict:
    """Les quatre cases : vrais positifs, faux positifs, faux négatifs, vrais négatifs."""
    m = {"vp": 0, "fp": 0, "fn": 0, "vn": 0}
    for y, p in zip(y_vrai, proba):
        if p >= seuil:
            m["vp" if y == 1 else "fp"] += 1
        else:
            m["fn" if y == 1 else "vn"] += 1
    return m

def metriques(m: dict) -> dict:
    """Rappel, précision et F1 à partir de la matrice ; 0 quand la division est impossible."""
    vp, fp, fn = m["vp"], m["fp"], m["fn"]
    rappel = vp / (vp + fn) if vp + fn else 0.0
    precision = vp / (vp + fp) if vp + fp else 0.0
    f1 = 2 * rappel * precision / (rappel + precision) if rappel + precision else 0.0
    return {"rappel": round(rappel, 3), "precision": round(precision, 3), "f1": round(f1, 3)}

def cout(m: dict, cout_panne: float, cout_alerte: float) -> float:
    """Une panne ratée coûte cout_panne ; une fausse alerte coûte cout_alerte."""
    return m["fn"] * cout_panne + m["fp"] * cout_alerte

def meilleur_seuil(lignes: list[dict]) -> dict:
    """Le seuil de plus faible coût ; à coût égal, le plus haut (moins d'alertes)."""
    return min(lignes, key=lambda ligne: (ligne["cout"], -ligne["seuil"]))

def seuil_theorique(cout_panne: float, cout_alerte: float) -> float:
    """Le seuil qui minimise le coût si les probabilités du modèle sont justes (bien calibrées)."""
    return cout_alerte / (cout_alerte + cout_panne)
```

Sortie de `python -m maintai.evaluation` :

```
seuil   VP   FP   FN   VN  rappel précision     F1   coût (DH)
  0.05  132  229    4  635   0.971     0.366  0.531     383,500
  0.10  125  163   11  701   0.919     0.434  0.590     354,500
  0.15  119  119   17  745   0.875     0.500  0.636     348,500  <- le moins cher
  0.20  114   96   22  768   0.838     0.543  0.659     364,000
  0.25  108   78   28  786   0.794     0.581  0.671     397,000
  0.30  102   62   34  802   0.750     0.622  0.680     433,000
  0.35   98   53   38  811   0.721     0.649  0.683     459,500
  0.40   93   47   43  817   0.684     0.664  0.674     500,500
  0.45   87   37   49  827   0.640     0.702  0.669     545,500
  0.50   78   28   58  836   0.574     0.736  0.645     622,000
  0.55   72   22   64  842   0.529     0.766  0.626     673,000
  0.60   65   18   71  846   0.478     0.783  0.594     737,000
  0.65   62   15   74  849   0.456     0.805  0.582     762,500
  0.70   55   10   81  854   0.404     0.846  0.547     825,000
  0.75   49    5   87  859   0.360     0.907  0.516     877,500
  0.80   37    4   99  860   0.272     0.902  0.418     996,000
  0.85   33    2  103  862   0.243     0.943  0.386   1,033,000
  0.90   22    1  114  863   0.162     0.957  0.277   1,141,500
  0.95   13    0  123  864   0.096     1.000  0.174   1,230,000
Seuil théorique : 0.130 ; seuil mesuré le moins cher : 0.15
Pour l'adopter : python -m maintai.train --threshold 0.15
```

| | Seuil 0,3 (avant) | Meilleur F1 | Le moins cher |
|---|---|---|---|
| seuil | 0,30 | 0,35 | 0,15 |
| rappel / précision | 0,750 / 0,622 | 0,721 / 0,649 | 0,875 / 0,500 |
| coût pour 1 000 relevés (DH) | 433 000 | 459 500 | 348 500 |

Pourquoi le seuil du meilleur F1 n'est-il pas le moins cher ?

Le F1 ne tient pas compte des coûts : il traite les deux erreurs de façon équivalente, alors qu'une panne ratée coûte bien plus cher.

## 3. Sprint 2 : expliquer le modèle

Sortie de `python -m maintai.explain` :

```
Coefficients (effet d'un écart-type sur le logit) : {'temperature_c': 1.37, 'vibration_mm_s': 2.164, 'load_pct': 1.248, 'runtime_hours': 0.718}
Importance par permutation (baisse de l'average precision) : {'temperature_c': 0.171, 'vibration_mm_s': 0.519, 'load_pct': 0.162, 'runtime_hours': 0.055}
Relevé : {'temperature_c': 72.5, 'vibration_mm_s': 6.1, 'load_pct': 85.0, 'runtime_hours': 15000}
  base (relevé moyen) : -3.728
  vibration_mm_s   +3.125
  temperature_c    +1.733
  load_pct         +1.313
  runtime_hours    +0.619
  logit = +3.062  ->  probabilité 0.9553
  le modèle donne : 0.9553
```

L'ordre des variables (coefficients, puis permutation) est-il le même ? Est-il celui que vous attendiez en lisant `maintai/dataset.py` ?

Oui, l'ordre est le même : vibration, température, charge, heures. La température et la charge sont proches. Cela correspond à la règle de `dataset.py`, où la vibration pèse le plus une fois l'échelle de chaque variable prise en compte.

Vos fonctions `importance_globale`, `contributions` et la route `/v1/explain` :

```python
def importance_globale(model) -> dict:
    """Le coefficient de chaque variable standardisée : l'effet d'un écart-type sur le logit."""
    coefs = model.named_steps["clf"].coef_[0]
    return {f: round(float(c), 3) for f, c in zip(FEATURES, coefs)}

def contributions(model, releve: dict) -> dict:
    """Valeurs SHAP exactes d'un relevé, sur l'échelle du logit."""
    clf = model.named_steps["clf"]
    z = model.named_steps["scale"].transform(pd.DataFrame([releve])[FEATURES])[0]
    brutes = {f: float(c * v) for f, c, v in zip(FEATURES, clf.coef_[0], z)}
    base = float(clf.intercept_[0])
    logit = base + sum(brutes.values())
    triees = sorted(brutes.items(), key=lambda kv: abs(kv[1]), reverse=True)
    return {
        "base": round(base, 3),
        "contributions": {f: round(v, 3) for f, v in triees},
        "logit": round(logit, 3),
        "probabilite": round(1 / (1 + math.exp(-logit)), 4),
    }

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Le modèle est chargé une seule fois, au démarrage, et non à chaque requête
    try:
        state["predictor"] = Predictor.load(get_settings())
    except FileNotFoundError:
        state["predictor"] = None  # l'API démarre quand même ; /health le signale
    try:
        state["index"] = Index.charger(get_settings().index_dir)   # TP9 : l'index aussi, une fois
    except FileNotFoundError:
        state["index"] = None
    yield
    state.clear()


app = FastAPI(
    title="MaintAI API",
    version=__version__,
    description="Prédiction de panne à partir de relevés de capteurs.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(get_settings().cors_origins),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key"],
)



@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Chaque requête : une ligne dans le journal et un passage dans les compteurs."""
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    stats.record(response.status_code, ms)
    logger.info("%s %s %d %.1f ms", request.method, request.url.path, response.status_code, ms)
    return response


router = APIRouter(prefix="/v1", dependencies=[Depends(require_api_key)])


# TP9 : les modèles derrière des fonctions ; les tests les remplacent par des faux (dependency_overrides)
def get_embed() -> Embedder:
    return ollama_embed


def get_llm_reponse() -> LLM:
    return ollama_reponse


def get_llm_incident() -> LLM:
    return ollama_incident


Role = Annotated[str, Depends(require_api_key)]                  # « technicien » ou « admin »
Embed = Annotated[Embedder, Depends(get_embed)]
LlmReponse = Annotated[LLM, Depends(get_llm_reponse)]
LlmIncident = Annotated[LLM, Depends(get_llm_incident)]


@app.get("/health", response_model=HealthOut)
def health() -> HealthOut:
    return HealthOut(status="ok", model_loaded=state.get("predictor") is not None)


@app.get("/stats")
def get_stats() -> dict:
    """Compteurs depuis le démarrage : nombre de requêtes, erreurs 5xx, durée moyenne."""
    return stats.summary()


@router.post("/predict", response_model=PredictionOut)
def predict(reading: SensorReading) -> PredictionOut:
    predictor = state.get("predictor")
    if predictor is None:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé : lancez python -m maintai.train puis redémarrez l'API",
        )
    result = predictor.predict(reading.model_dump())
    log_prediction(get_settings().predictions_log, reading.model_dump(), result)
    return PredictionOut(**result)


@router.post("/explain", response_model=ExplicationOut)
def explain(reading: SensorReading) -> ExplicationOut:
    """TP10 : la probabilité, et ce que chaque variable y a contribué."""
    predictor = state.get("predictor")
    if predictor is None:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé : lancez python -m maintai.train puis redémarrez l'API",
        )
    return ExplicationOut(**contributions(predictor.model, reading.model_dump()))
```

Un relevé de votre choix envoyé à `/v1/explain` (dans `/docs`), et ce que vous diriez au chef d'équipe en une phrase :

```
Relevé : {"temperature_c": 72.5, "vibration_mm_s": 6.1, "load_pct": 85, "runtime_hours": 15000}
Réponse attendue (calculée par contributions) : probabilite 0.9553, base -3.728
vibration +3.125, température +1.733, charge +1.313, heures +0.619
```

Au chef d'équipe : « Cette machine est signalée surtout à cause de sa vibration, puis de sa température ; faites-la inspecter en priorité. »

## 4. Sprint 3 : tester le comportement, documenter, livrer

Vos tests de `tests/test_comportement.py` :

```python
@pytest.fixture
def model(trained_model):
    return joblib.load(trained_model / "models" / "model.joblib")


def proba(model, releve: dict) -> float:
    return float(model.predict_proba(pd.DataFrame([releve])[FEATURES])[0, 1])


def test_qualite_minimale_au_seuil_choisi(model, trained_model):
    from maintai.data import load_data, split

    _, X_test, _, y_test = split(load_data(trained_model / "sensors.csv"))
    p = model.predict_proba(X_test)[:, 1]
    m = metriques(matrice_confusion(list(y_test), list(p), get_settings().threshold))
    assert m["rappel"] >= 0.85        # au plus 15 % des pannes ratées (ADR 009)
    assert m["precision"] >= 0.45     # au moins une alerte sur deux est une vraie panne, à peu près


# Direction, invariance et cas extrême

@pytest.mark.parametrize("variable", FEATURES)
def test_plus_d_usure_ne_fait_jamais_baisser_le_risque(model, variable):
    use = {**NORMAL, variable: NORMAL[variable] + HAUSSES[variable]}
    assert proba(model, use) > proba(model, NORMAL)

@pytest.fixture
def model(trained_model):
    return joblib.load(trained_model / "models" / "model.joblib")


def proba(model, releve: dict) -> float:
    return float(model.predict_proba(pd.DataFrame([releve])[FEATURES])[0, 1])


def test_qualite_minimale_au_seuil_choisi(model, trained_model):
    from maintai.data import load_data, split

    _, X_test, _, y_test = split(load_data(trained_model / "sensors.csv"))
    p = model.predict_proba(X_test)[:, 1]
    m = metriques(matrice_confusion(list(y_test), list(p), get_settings().threshold))
    assert m["rappel"] >= 0.85        # au plus 15 % des pannes ratées (ADR 009)
    assert m["precision"] >= 0.45     # au moins une alerte sur deux est une vraie panne, à peu près


# Direction, invariance et cas extrême

@pytest.mark.parametrize("variable", FEATURES)
def test_plus_d_usure_ne_fait_jamais_baisser_le_risque(model, variable):
    use = {**NORMAL, variable: NORMAL[variable] + HAUSSES[variable]}
    assert proba(model, use) > proba(model, NORMAL)


def test_l_ordre_des_champs_ne_change_rien(model):
    inverse = dict(reversed(list(NORMAL.items())))
    assert proba(model, inverse) == pytest.approx(proba(model, NORMAL))

@pytest.fixture
def model(trained_model):
    return joblib.load(trained_model / "models" / "model.joblib")


def proba(model, releve: dict) -> float:
    return float(model.predict_proba(pd.DataFrame([releve])[FEATURES])[0, 1])


def test_qualite_minimale_au_seuil_choisi(model, trained_model):
    from maintai.data import load_data, split

    _, X_test, _, y_test = split(load_data(trained_model / "sensors.csv"))
    p = model.predict_proba(X_test)[:, 1]
    m = metriques(matrice_confusion(list(y_test), list(p), get_settings().threshold))
    assert m["rappel"] >= 0.85        # au plus 15 % des pannes ratées (ADR 009)
    assert m["precision"] >= 0.45     # au moins une alerte sur deux est une vraie panne, à peu près


# Direction, invariance et cas extrême

@pytest.mark.parametrize("variable", FEATURES)
def test_plus_d_usure_ne_fait_jamais_baisser_le_risque(model, variable):
    use = {**NORMAL, variable: NORMAL[variable] + HAUSSES[variable]}
    assert proba(model, use) > proba(model, NORMAL)


def test_l_ordre_des_champs_ne_change_rien(model):
    inverse = dict(reversed(list(NORMAL.items())))
    assert proba(model, inverse) == pytest.approx(proba(model, NORMAL))


def test_une_machine_tres_usee_declenche_une_alerte(model):
    usee = {"temperature_c": 85.0, "vibration_mm_s": 9.0, "load_pct": 95.0, "runtime_hours": 19000}
    assert proba(model, usee) >= get_settings().threshold

```

Classez les fichiers de `tests/` par niveau (un fichier peut apparaître deux fois) :

| Niveau | Fichiers |
|---|---|
| données (colonnes attendues, fichier refusé, découpage stratifié) | test_data, test_monitoring |
| modèle (meilleur que la baseline, qualité minimale, direction, invariance, explications) | test_train, test_tracking, test_evaluation, test_explain, test_comportement |
| API (une requête HTTP, son code et sa réponse : 200, 401, 403, 422, 503) | test_api, test_security, test_assistant_api, test_explain_api |
| client et interface (le client Python, l'application Streamlit) | test_client, test_ui, test_cli |
| RAG et LLM (recherche, réponses citées, injections, avec un faux LLM) | test_rag, test_answer, test_llm, test_securite_rag |
| livraison (paquet, Docker, CI, fiche du modèle) | test_package, test_docker, test_ci, test_model_card |

La fiche `docs/model_card.md` est remplie (`tests/test_model_card.py` passe) : à confirmer avec pytest sur votre PC.

Le tag `v1.0.0` et l'image publiée sur `ghcr.io` (lien) :

À compléter après la publication.

## 5. Décision : l'ADR 009 « le seuil par le coût »

Copiez `docs/adr/000-modele.md` en `docs/adr/009-seuil-par-le-cout.md`. Les coûts retenus, le seuil choisi, ce qu'il coûte et ce qu'il change pour l'atelier (nombre d'alertes, pannes encore ratées).

Voir docs/adr/009-seuil-par-le-cout.md : coûts 10 000 et 1 500 DH, seuil 0,15, 348 500 DH pour 1 000 relevés, 238 alertes, 17 pannes ratées.

## 6. Questions de compréhension

1. Le modèle a une exactitude de 0,864, exactement comme la méthode qui ne prédit jamais de panne. Est-il inutile ?

   Non. L'exactitude trompe quand la panne est rare : au seuil 0,15, le modèle voit 119 pannes sur 136, la méthode « jamais de panne » n'en voit aucune.
2. Un collègue propose le seuil 0,5 « parce que c'est le milieu ». Que lui répondez-vous, chiffres à l'appui ?

   0,5 coûte 622 000 DH pour 1 000 relevés et rate 58 pannes ; 0,15 coûte 348 500 DH et en rate 17.
3. Pour ce modèle, base + contributions = logit. Pourquoi ce calcul exact ne marcherait-il pas tel quel pour une forêt aléatoire ?

   Une forêt n'est pas une somme de termes coefficient × variable : elle a des seuils et des interactions. Il faudrait une autre méthode, par exemple TreeSHAP.
4. Un test de comportement échoue après un nouvel entraînement, alors que tous les tests unitaires passent. Que s'est-il probablement passé ?

   Le code est correct mais le modèle a changé : données, réglages ou seuil différents lui ont fait perdre un comportement attendu (qualité minimale ou direction).

## 7. Le rendu Git

Branche, commits, lien de la pull request, état de la CI (verte ?), tag :

À compléter.

## 8. Ce qui reste flou

À compléter.
