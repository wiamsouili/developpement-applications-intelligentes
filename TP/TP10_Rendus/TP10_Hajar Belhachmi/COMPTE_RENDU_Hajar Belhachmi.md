# Compte rendu · TP10 : MaintAI 1.0, mesuré, expliqué, documenté

  ·  **Fait par :** Hajar Belhachmi  ·  **Date :** 21/12/2026   Heure : 12:05

---

## 1. Mise en place (dans `TP/TP10`)

Dernière ligne de `python -m pytest` avant d'écrire le moindre code :

```
27 failed, 106 passed
```

## 2. Sprint 1 : mesurer, puis choisir le seuil par le coût

**Prédiction.** Avec une panne ratée à 10 000 DH et une fausse alerte à 1 500 DH, le seuil le moins cher sera-t-il plus haut ou plus bas que 0,3 ? Pourquoi ?

Plus bas que 0,3. Une panne ratée coûte environ 6,7 fois plus qu'une fausse alerte : il vaut donc mieux alerter plus souvent, même avec une probabilité faible.

Vos fonctions `matrice_confusion`, `metriques`, `cout`, `meilleur_seuil` et `seuil_theorique` :

```python
def matrice_confusion(y_vrai, proba, seuil: float) -> dict:
    """Les quatre cases : vrais positifs, faux positifs, faux négatifs, vrais négatifs."""
    vp = fp = fn = vn = 0
    for y, p in zip(y_vrai, proba):
        alerte = p >= seuil
        if alerte and y == 1:
            vp += 1
        elif alerte:
            fp += 1
        elif y == 1:
            fn += 1
        else:
            vn += 1
    return {"vp": vp, "fp": fp, "fn": fn, "vn": vn}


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

Le F1 ne tient pas compte des coûts : il équilibre rappel et précision comme si les deux erreurs se valaient. À 0,35, on évite des fausses alertes par rapport à 0,15, mais on rate 38 pannes au lieu de 17, ce qui coûte beaucoup plus cher.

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

Oui pour les coefficients et la permutation : vibration, température, charge, heures. La permutation donne toutefois des valeurs très proches pour la température (0,171) et la charge (0,162). Cet ordre est cohérent avec la règle de `dataset.py`, où la vibration a le plus grand effet, suivie de la température, de la charge puis des heures, une fois pris en compte la dispersion de chaque variable.

Vos fonctions `importance_globale`, `contributions` et la route `/v1/explain` :

```python
def importance_globale(model) -> dict:
    """Le coefficient de chaque variable standardisée : l'effet d'un écart-type sur le logit."""
    coefficients = model.named_steps["clf"].coef_[0]
    return {f: round(float(c), 3) for f, c in zip(FEATURES, coefficients)}


def contributions(model, releve: dict) -> dict:
    """Valeurs SHAP exactes d'un relevé, sur l'échelle du logit."""
    clf = model.named_steps["clf"]
    z = model.named_steps["scale"].transform(pd.DataFrame([releve])[FEATURES])[0]
    parts = {f: float(c * v) for f, c, v in zip(FEATURES, clf.coef_[0], z)}
    base = float(clf.intercept_[0])
    logit = base + sum(parts.values())
    probabilite = 1 / (1 + math.exp(-logit))
    triees = sorted(parts.items(), key=lambda item: abs(item[1]), reverse=True)
    return {
        "base": round(base, 3),
        "contributions": {f: round(v, 3) for f, v in triees},
        "logit": round(logit, 3),
        "probabilite": round(probabilite, 4),
    }


@router.post("/explain", response_model=ExplicationOut)
def explain(reading: SensorReading) -> ExplicationOut:
    """TP10 : la probabilité, et ce que chaque variable y a contribué."""
    predictor = state.get("predictor")
    if predictor is None:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé : lancez python -m maintai.train puis redémarrez l'API",
        )
    e = contributions(predictor.model, reading.model_dump())
    return ExplicationOut(probabilite=e["probabilite"], base=e["base"], contributions=e["contributions"])
```

Un relevé de votre choix envoyé à `/v1/explain` (dans `/docs`), et ce que vous diriez au chef d'équipe en une phrase :

```
Relevé : {"temperature_c": 72.5, "vibration_mm_s": 6.1, "load_pct": 85, "runtime_hours": 15000}
Réponse : {"probabilite": 0.9553, "base": -3.728, "contributions": {"vibration_mm_s": 3.125, "temperature_c": 1.733, "load_pct": 1.313, "runtime_hours": 0.619}}
```

Au chef d'équipe : « Le modèle estime le risque de panne à environ 96 %, surtout à cause de la vibration élevée (6,1 mm/s), puis de la température : je propose de contrôler cette machine en priorité. »

## 4. Sprint 3 : tester le comportement, documenter, livrer

Vos tests de `tests/test_comportement.py` :

```python
@pytest.mark.parametrize("variable", FEATURES)
def test_plus_d_usure_ne_fait_jamais_baisser_le_risque(model, variable):
    plus = {**NORMAL, variable: NORMAL[variable] + HAUSSES[variable]}
    assert proba(model, plus) > proba(model, NORMAL)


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

La fiche `docs/model_card.md` est remplie (`tests/test_model_card.py` passe) : **oui**.

Le tag `v1.0.0` et l'image publiée sur `ghcr.io` (lien) :

[à compléter après la fusion : tag `v1.0.0` et lien `ghcr.io/<compte>/maintai:v1.0.0`]

## 5. Décision : l'ADR 009 « le seuil par le coût »

Copiez `docs/adr/000-modele.md` en `docs/adr/009-seuil-par-le-cout.md`. Les coûts retenus, le seuil choisi, ce qu'il coûte et ce qu'il change pour l'atelier (nombre d'alertes, pannes encore ratées).

ADR complet : `docs/adr/009-seuil-par-le-cout.md`. Coûts : 10 000 DH par panne ratée, 1 500 DH par fausse alerte. Seuil retenu : **0,15**, soit 348 500 DH pour 1 000 relevés, 238 alertes (dont 119 fausses) et 17 pannes encore ratées.

## 6. Questions de compréhension

1. Le modèle a une exactitude de 0,864, exactement comme la méthode qui ne prédit jamais de panne. Est-il inutile ?

   *Réponse :* Non. La méthode « jamais de panne » a un rappel de 0 : elle rate les 136 pannes. MaintAI en détecte 119 au seuil 0,15, avec la même exactitude. L'exactitude trompe parce que les pannes sont rares (13,6 %).

2. Un collègue propose le seuil 0,5 « parce que c'est le milieu ». Que lui répondez-vous, chiffres à l'appui ?

   *Réponse :* 0,5 n'a rien de particulier ici, puisque les deux erreurs n'ont pas le même coût. À 0,5 : 58 pannes ratées et 622 000 DH. À 0,15 : 17 pannes ratées et 348 500 DH, soit 273 500 DH de moins pour 1 000 relevés.

3. Pour ce modèle, base + contributions = logit. Pourquoi ce calcul exact ne marcherait-il pas tel quel pour une forêt aléatoire ?

   *Réponse :* Le calcul repose sur un modèle additif : chaque variable apporte coefficient × valeur standardisée au logit. Une forêt aléatoire n'a pas de coefficients et ses arbres combinent les variables (interactions). Il faudrait une autre méthode, comme TreeSHAP.

4. Un test de comportement échoue après un nouvel entraînement, alors que tous les tests unitaires passent. Que s'est-il probablement passé ?

   *Réponse :* Le code est correct, mais le modèle appris a changé (données différentes, réglages, type de modèle ou seuil). Son comportement ne respecte plus une attente, par exemple la qualité minimale ou la direction d'une variable.


## 7. Le rendu Git

 Etat de la CI  verte 



## 8. Ce qui reste flou


