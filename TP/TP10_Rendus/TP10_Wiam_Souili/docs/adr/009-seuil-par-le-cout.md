# ADR 009 : le seuil d'alerte choisi par le coût

Date : 21/12/2026 · Auteurs : à compléter

## Contexte
Le chef d'atelier veut réduire les pannes imprévues. Une panne ratée coûte 10 000 DH et une fausse alerte 1 500 DH.

## Options étudiées (1 000 relevés de test)
1. Seuil 0,30 (actuel) : rappel 0,750, précision 0,622, 433 000 DH. Moins d'alertes, mais 34 pannes ratées.
2. Seuil 0,35 (meilleur F1) : rappel 0,721, précision 0,649, 459 500 DH. Le F1 ignore la différence de coût.
3. Seuil 0,15 (le moins cher) : rappel 0,875, précision 0,500, 348 500 DH. Plus d'alertes à vérifier.

## Décision
Seuil 0,15 : c'est le coût le plus faible parmi les seuils testés (le seuil théorique est 0,130).

## Conséquences
Par rapport à 0,30 : 238 alertes au lieu de 164, 17 pannes ratées au lieu de 34, 84 500 DH économisés. Une alerte sur deux est fausse : l'atelier doit pouvoir absorber ces vérifications. À revoir si les coûts, les données ou le modèle changent.
