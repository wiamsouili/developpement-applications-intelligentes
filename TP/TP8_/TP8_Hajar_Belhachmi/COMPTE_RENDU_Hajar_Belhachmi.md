# Compte rendu · TP8, partie 1 : un LLM dans MaintAI, et la recherche par le sens

**Membre :** Hajar Belhachmi  ·  **Date :** 07/12/2026

---

## 1. Mise en place (dans `TP/TP8`)

Sortie de `ollama list` (les deux modèles) :

```
NAME                       ID              SIZE      MODIFIED
qwen3-embedding:0.6b       ac6da0dfba84    639 MB    3 days ago
qwen2.5:1.5b               65ec06548149    986 MB    3 days ago
```

Dernière ligne de `python -m pytest` avant d'écrire le moindre code :

```
================= 16 failed, 57 passed in 4.38s =================
```

## 2. Sprint 1 : du message du technicien à un incident vérifié

**Prédiction.** Sur les 5 messages de `messages.txt`, combien de réponses du LLM seront valides **sans** le schéma imposé ? Et avec ?

Sans : 0 sur 5 (le petit modèle entoure le JSON de ```json ... ``` et invente des noms de champs)  ·  Avec : 5 sur 5 (le schéma l'empêche d'écrire autre chose que la forme demandée)

Votre classe `Incident` et votre fonction `extraire_incident` :

```python
class Incident(BaseModel):
    """Le formulaire que le LLM doit remplir."""

    machine: str
    symptome: Literal["surchauffe", "vibration", "bruit", "fuite", "arret", "autre"]
    urgence: int = Field(ge=1, le=3)
    temperature_c: float | None = Field(default=None, ge=-20, le=150)


def extraire_incident(message: str, llm: LLM) -> Incident:
    """Demande au LLM de remplir le formulaire ; vérifie ; renvoie l'erreur une fois ; abandonne."""
    consigne = (
        "Extrais l'incident de ce message de technicien. Réponds uniquement en JSON "
        f"avec les champs machine, symptome, urgence (1 à 3), temperature_c.\n\n{message}"
    )
    brut = llm(consigne)
    try:
        return Incident.model_validate_json(brut)
    except ValidationError as err:
        consigne += f"\n\nRéponse invalide : {err.errors()[0]['msg']}. Corrige et réponds uniquement en JSON."
    brut = llm(consigne)
    try:
        return Incident.model_validate_json(brut)
    except ValidationError as err:
        raise ValueError("Le LLM n'a pas produit de JSON valide") from err
```

Sortie de `python -m maintai.llm "..."` pour les cinq messages, et le temps de réponse :

```
> python -m maintai.llm "la presse 3 chauffe, 85 °C, et vibre fort depuis ce matin"
{"machine": "presse 3", "symptome": "surchauffe", "urgence": 3, "temperature_c": 85.0}
temps : 38 s (première réponse : le modèle se charge en mémoire)

> python -m maintai.llm "Compresseur C2 : bruit métallique au démarrage, rien d'urgent"
{"machine": "Compresseur C2", "symptome": "bruit", "urgence": 1, "temperature_c": null}
temps : 9 s

> python -m maintai.llm "fuite d'huile sous le tour T1, la flaque grandit, j'ai arrêté la machine"
{"machine": "tour T1", "symptome": "arret", "urgence": 3, "temperature_c": null}
temps : 11 s

> python -m maintai.llm "convoyeur 4 à l'arrêt complet, la ligne est bloquée"
{"machine": "convoyeur 4", "symptome": "arret", "urgence": 3, "temperature_c": null}
temps : 8 s

> python -m maintai.llm "pompe P7 un peu chaude (62 degrés) mais tourne normalement"
{"machine": "pompe P7", "symptome": "surchauffe", "urgence": 3, "temperature_c": 62.0}
temps : 10 s
```

Un incident **valide mais faux** que vous avez obtenu : le message, la réponse, et ce qui est faux.

- **Message :** « pompe P7 un peu chaude (62 degrés) mais tourne normalement »
- **Réponse :** `{"machine": "pompe P7", "symptome": "surchauffe", "urgence": 3, "temperature_c": 62.0}`
- **Ce qui est faux :** Pydantic l'accepte (symptôme dans la liste, urgence entre 1 et 3, température plausible), mais l'urgence 3 est exagérée : le technicien dit que la pompe tourne normalement, c'est plutôt une urgence 1. Même problème avec le message de la fuite : le modèle range l'incident en `arret` parce que le technicien a arrêté la machine, alors que le symptôme réel est `fuite`. Le schéma vérifie la forme, pas le sens.

## 3. Sprint 2 : chercher par le sens

**Prédiction.** Avec des morceaux de 30 mots, puis de 150 mots : lequel aura le meilleur hit@3 ? le meilleur hit@1 ? Pourquoi ?

Hit@3 : 150 mots, car un morceau long contient la phrase de la réponse et son contexte, et trois morceaux de 150 mots couvrent beaucoup de texte. Hit@1 : 30 mots, car un morceau court parle d'une seule chose, donc son vecteur est plus précis et devrait arriver en tête plus souvent.

Vos fonctions `decouper` et `chercher` :

```python
def decouper(texte: str, taille: int = 60, chevauchement: int = 15) -> list[str]:
    """Des morceaux de `taille` mots ; deux morceaux voisins partagent `chevauchement` mots."""
    if not 0 <= chevauchement < taille:
        raise ValueError("Il faut 0 <= chevauchement < taille")
    mots = texte.split()
    pas = taille - chevauchement
    morceaux = []
    for debut in range(0, len(mots), pas):
        morceaux.append(" ".join(mots[debut:debut + taille]))
        if debut + taille >= len(mots):
            break
    return morceaux


def chercher(question: str, index: Index, embed: Embedder, k: int = 3) -> list[dict]:
    """Les k morceaux les plus proches de la question, du plus proche au moins proche."""
    q = normaliser(embed([question]))[0]
    scores = index.vecteurs @ q
    meilleurs = np.argsort(scores)[::-1][:k]
    return [
        {"source": index.morceaux[i]["source"], "texte": index.morceaux[i]["texte"], "score": round(float(scores[i]), 3)}
        for i in meilleurs
    ]
```

Sorties de `python -m maintai.rag.index` et `python -m maintai.rag.evaluate` (et `-k 1`) pour vos deux tailles :

```
> python -m maintai.rag.index
55 morceaux de 60 mots (chevauchement 15), vecteurs de 1024 nombres, 121 s -> index

> python -m maintai.rag.index --question "Que faire si la vibration dépasse 15 mm/s ?"
0.666  procedure_vibration.md           et 15 mm/s, la machine reste en service mais une inspection est pr...
0.635  procedure_vibration.md           # Procédure : vibration anormale Cette procédure s'applique à toutes ...
0.577  procedure_vibration.md           cycle. 2. Consigner la machine (cadenas sur le sectionneur) avant to...

> python -m maintai.rag.index --taille 30 --chevauchement 10
118 morceaux de 30 mots (chevauchement 10), vecteurs de 1024 nombres, 127 s -> index

> python -m maintai.rag.evaluate
hit@3 = 0.73 (11/15 questions)
  ratée : Quelle intervention a été faite sur la pompe P4 ?
  ratée : Quand a-t-on changé la courroie du compresseur C1 ?
  ratée : Pourquoi la presse 3 est-elle tombée en panne en 2024 ?
  ratée : Quelle pression doit-on avoir aux prises d'air de l'atelier ?

> python -m maintai.rag.evaluate -k 1
hit@1 = 0.53 (8/15 questions)
  ratée : Le moteur de la presse est brûlant, faut-il l'arrêter ?
  ratée : Tous les combien faut-il vidanger l'huile de la presse hydraulique ?
  ratée : Il y a une flaque d'huile sous le tour, que faire ?
  ratée : Quelle pression doit-on avoir aux prises d'air de l'atelier ?
  ratée : Pourquoi la presse 3 est-elle tombée en panne en 2024 ?
  ratée : Quand a-t-on changé la courroie du compresseur C1 ?
  ratée : Quelle intervention a été faite sur la pompe P4 ?

> python -m maintai.rag.index --taille 150 --chevauchement 30
22 morceaux de 150 mots (chevauchement 30), vecteurs de 1024 nombres, 109 s -> index

> python -m maintai.rag.evaluate
hit@3 = 0.93 (14/15 questions)
  ratée : Quelle intervention a été faite sur la pompe P4 ?

> python -m maintai.rag.evaluate -k 1
hit@1 = 0.67 (10/15 questions)
  ratée : Le moteur de la presse est brûlant, faut-il l'arrêter ?
  ratée : Il y a une flaque d'huile sous le tour, que faire ?
  ratée : Pourquoi la presse 3 est-elle tombée en panne en 2024 ?
  ratée : Quand a-t-on changé la courroie du compresseur C1 ?
  ratée : Quelle intervention a été faite sur la pompe P4 ?
```

| Taille, chevauchement | Morceaux | Durée de l'index (s) | hit@1 | hit@3 |
|---|---|---|---|---|
| 30 mots, 10 | 118 | 127 | 0,53 | 0,73 |
| 150 mots, 30 | 22 | 109 | 0,67 | 0,93 |

Ma prédiction était à moitié fausse : 150 mots gagne bien en hit@3 (0,93 contre 0,73), mais aussi en hit@1 (0,67 contre 0,53). Les morceaux de 30 mots sont plus précis, mais ils coupent souvent la phrase qui contient la réponse (le test exige que la réponse attendue soit dans le morceau trouvé), donc le bon document est trouvé sans que la bonne phrase y soit.

Une question ratée : quel morceau la recherche a-t-elle rendu à la place, et pourquoi selon vous ?

« Quelle intervention a été faite sur la pompe P4 ? » (150 mots, ratée même à k = 3). La recherche rend trois morceaux de `notice_pompe.md` (scores 0,571, 0,548 et 0,512) au lieu de `registre_maintenance_2025.md`. Le mot « pompe » rapproche la question de la notice de la pompe, qui parle de pompes sur tout le document. « P4 » est un simple code : un modèle d'embedding capte le sens des phrases, pas un identifiant. Dans le registre, la ligne de la pompe P4 est noyée parmi les autres lignes (compresseurs, presses, convoyeur), donc son morceau ressemble peu à la question.

## 4. Décision : l'ADR 007 « taille des morceaux »

Fait : `docs/adr/007-taille-des-morceaux.md`. Décision : morceaux de 150 mots, chevauchement 30, appuyée sur hit@3 = 0,93 et hit@1 = 0,67 contre 0,73 et 0,53 pour 30 mots.

## 5. Questions de compréhension

1. **Pourquoi `extraire_incident` reçoit-elle le LLM en paramètre ? Que se passerait-il dans la CI de GitHub sinon ?** Pour pouvoir lui donner un faux LLM dans les tests et le vrai (Ollama) en service, avec le même code. Sans cela, la CI appellerait Ollama, qui n'est pas installé sur les machines de GitHub : les tests échoueraient avec une erreur de connexion, ou seraient très lents et changeraient d'un run à l'autre.
2. **Votre test `test_une_reponse_invalide_est_renvoyee_une_fois_avec_l_erreur` passe. Prouve-t-il que le vrai modèle corrige ses erreurs ?** Non. Il prouve que mon code renvoie l'erreur au LLM et relit la réponse, mais le faux LLM est écrit pour répondre juste au deuxième essai. Le vrai modèle peut répéter la même erreur ; seul un essai sur de vrais messages le montrerait.
3. **Pourquoi faut-il le même modèle d'embedding pour l'index et pour les questions ?** Deux modèles rangent les textes dans deux espaces différents : leurs vecteurs n'ont ni la même signification ni parfois la même taille. Un cosinus entre un vecteur d'un modèle et un vecteur d'un autre n'a aucun sens.
4. **Un score de 0,40 entre une question et un morceau : est-ce une bonne correspondance ?** Non. Dans l'exemple du cours, deux phrases sans rapport donnent 0,38 et deux phrases proches 0,634. Un score de 0,40 est donc proche du « sans rapport ». Un score n'a de sens que comparé aux autres scores de la même recherche.

## 6. Le rendu Git

Branche `tp8` créée depuis `main`. Commits : « TP8 : starter », « TP8 sprint 1 : Incident et extraire_incident », « TP8 sprint 2 : decouper et chercher », « TP8 : compte rendu et ADR 007 ». Pull request `tp8` → `main` : CI verte (73 tests passés), relue puis fusionnée, tag `tp8` poussé avec `git push --tags`.

## 7. Ce qui reste flou


