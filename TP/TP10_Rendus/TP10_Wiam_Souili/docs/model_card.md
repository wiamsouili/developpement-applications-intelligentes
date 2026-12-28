# Fiche du modèle : MaintAI, prédiction de panne

Version : 1.0.0 · Date : 21/12/2026 · Équipe : à compléter

## Ce que fait le modèle
Il reçoit un relevé de quatre capteurs et rend une probabilité de panne, avec une alerte si elle atteint le seuil. C'est une régression logistique sur des variables standardisées. L'équipe de maintenance décide de la suite.

## Données
Données **synthétiques**, produites par `maintai/dataset.py` : 5 000 relevés, taux de panne 13,6 %. Découpage : 4 000 pour l'entraînement, 1 000 pour le test (136 pannes).

| Variable | Signification |
|---|---|
| temperature_c | température du moteur (°C) |
| vibration_mm_s | vitesse de vibration (mm/s) |
| load_pct | charge (% de la capacité nominale) |
| runtime_hours | heures de fonctionnement cumulées |

Cible : `failure` (1 = panne).

## Performances
Sur le jeu de test, au seuil 0,15 :

| | Rappel | Précision | F1 | Exactitude |
|---|---|---|---|---|
| MaintAI | 0,875 | 0,500 | 0,636 | 0,864 |
| « Jamais de panne » | 0,000 | 0,000 | 0,000 | 0,864 |

Sans seuil : AUC 0,944, average precision 0,76.

## Seuil d'alerte
Seuil utilisé : 0,15

Choisi par le coût (ADR 009) : panne ratée 10 000 DH, fausse alerte 1 500 DH. Pour 1 000 relevés : 238 alertes (119 fausses), 17 pannes ratées, coût des erreurs 348 500 DH.

## Ce qui compte pour le modèle
Ordre par les coefficients : vibration_mm_s (2,164), temperature_c (1,370), load_pct (1,248), runtime_hours (0,718). La permutation donne le même ordre (0,519 ; 0,171 ; 0,162 ; 0,055). `/v1/explain` montre, pour une alerte, ce que chaque variable ajoute au logit.

## Limites
- Les données sont synthétiques : les performances sur de vraies machines sont inconnues.
- Des informations utiles manquent (type de machine, historique des réparations, évolution dans le temps).
- Hors des plages d'entraînement (température de 28,6 à 94,5 °C, vibration de 0,02 à 22,23 mm/s, charge de 20 à 100 %, 3 à 20 000 h), la sortie n'est pas vérifiée.
- Le seuil a été choisi et mesuré sur le même jeu de test : le coût annoncé est probablement optimiste.
- Les explications décrivent le modèle, pas la cause physique d'une panne.

## Usage prévu
Aider à prioriser les inspections. Il ne doit pas servir à arrêter automatiquement une machine, à déclarer une machine sûre, ni à remplacer les procédures de sécurité.
