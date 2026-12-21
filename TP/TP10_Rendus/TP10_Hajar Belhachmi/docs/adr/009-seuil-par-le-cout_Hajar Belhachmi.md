# ADR 009 : choisir le seuil d'alerte par le coût

Date : 21/12/2026 · Heure : 12:05 Fait par : Hajar Belhachmi

## Contexte
Le chef d'atelier trouve qu'il y a trop de pannes imprévues. Une panne ratée coûte 10 000 DH et une fausse alerte 1 500 DH : le seuil doit tenir compte de cette différence. Coût = FN × 10 000 + FP × 1 500.

## Options étudiées
Mesures sur 1 000 relevés de test, dont 136 pannes.

1. **Garder 0,30** : 164 alertes et 62 fausses seulement, mais 34 pannes ratées ; coût 433 000 DH.
2. **Meilleur F1, 0,35** : encore moins d'alertes (151, dont 53 fausses), mais 38 pannes ratées ; coût 459 500 DH.
3. **Le moins cher, 0,15** : 17 pannes ratées, mais 238 alertes dont 119 fausses ; coût 348 500 DH.

Le seuil théorique est 1 500 / (1 500 + 10 000) = 0,130, si les probabilités sont bien calibrées.

## Décision
Nous retenons **0,15**, le moins cher des seuils testés (de 0,05 à 0,95, par pas de 0,05). Le F1 ne convient pas, car il ne tient pas compte du coût différent des deux erreurs.

## Conséquences
- Par rapport à 0,30, les pannes ratées passent de 34 à 17 et le coût baisse de 84 500 DH pour 1 000 relevés.
- L'atelier reçoit 74 alertes de plus (238 au lieu de 164) et doit pouvoir les vérifier ; une alerte sur deux est fausse.
- Le rappel est de 0,875 et la précision de 0,500.
- Il faudra recalculer le seuil si les coûts, les données ou le modèle changent.
