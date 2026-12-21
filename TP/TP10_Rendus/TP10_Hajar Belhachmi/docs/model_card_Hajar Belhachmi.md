# Fiche du modèle : MaintAI, prédiction de panne

Version : 1.0.0 · Date : 21/12/2026 · Heure : 12:05 Fait par : Hajar Belhachmi

## Ce que fait le modèle
Le modèle reçoit un relevé de capteurs d'une machine et rend une probabilité de panne, avec une alerte si elle atteint le seuil. C'est une régression logistique sur des variables standardisées. La décision d'intervenir revient au chef d'équipe ou au technicien.

## Données
Données **synthétiques**, produites par `maintai/dataset.py` : 5 000 relevés, taux de panne 13,6 %. Découpage : 4 000 relevés pour l'entraînement, 1 000 pour le test (136 pannes).

Variables : `temperature_c` (°C), `vibration_mm_s` (mm/s), `load_pct` (%), `runtime_hours` (heures). Cible : `failure` (0 ou 1).

## Performances
Sur le jeu de test, au seuil 0,15 :

| Mesure | MaintAI | « Jamais de panne » |
|---|---|---|
| Rappel | 0,875 | 0,000 |
| Précision | 0,500 | 0,000 (aucune alerte) |
| F1 | 0,636 | 0,000 |
| Exactitude | 0,864 | 0,864 |

Sans seuil : AUC 0,944 et average precision 0,76 (chiffres du polycopié).

## Seuil d'alerte
Seuil utilisé : 0,15

Il minimise le coût parmi les seuils de 0,05 à 0,95, avec une panne ratée à 10 000 DH et une fausse alerte à 1 500 DH (ADR 009). Pour 1 000 relevés : 238 alertes dont 119 fausses, 17 pannes ratées, soit 348 500 DH.

## Ce qui compte pour le modèle
| Variable | Coefficient | Importance par permutation |
|---|---|---|
| `vibration_mm_s` | 2,164 | 0,519 |
| `temperature_c` | 1,370 | 0,171 |
| `load_pct` | 1,248 | 0,162 |
| `runtime_hours` | 0,718 | 0,055 |

Pour une alerte, `/v1/explain` montre la base et la contribution de chaque variable au logit.

## Limites
- Les données sont synthétiques : les performances sur de vraies machines sont inconnues.
- Des informations utiles sont absentes (type et âge de la machine, historique des réparations, évolution dans le temps).
- Loin des valeurs d'entraînement, la prédiction n'est pas fiable, même si l'API accepte le relevé.
- Une alerte sur deux est fausse au seuil choisi, et des pannes restent ratées.
- Les explications décrivent le modèle, pas la cause physique d'une panne.

## Usage prévu
Aider à choisir les machines à inspecter en priorité. Le modèle ne doit pas servir à arrêter automatiquement une machine, à remplacer une inspection de sécurité, ni à garantir qu'une machine sans alerte est saine.
