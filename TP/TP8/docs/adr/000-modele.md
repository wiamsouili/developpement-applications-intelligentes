# ADR 000 : [titre de la décision]

Date : [07/12/2026] · Auteurs : [El aouazi hafsa]

## Contexte
[Le problème en deux phrases : quelle contrainte du projet impose une décision ?]

## Options étudiées
1. Découpage en petits morceaux (30 mots, chevauchement de 7 mots) :
- Avantages : informations plus ciblées, recherche potentiellement plus précise.
- Inconvénients : davantage de morceaux à indexer, risque de séparer des informations qui doivent être comprises ensemble.
2. Découpage en grands morceaux (150 mots, chevauchement de 37 mots) :
- Avantages : conserve davantage de contexte, limite le nombre de morceaux et peut améliorer la recherche lorsque plusieurs informations sont liées.
- Inconvénients : les morceaux peuvent contenir des informations moins pertinentes pour une question précise.

## Décision
Nous retenons le découpage en morceaux de 150 mots avec un chevauchement de 37 mots, sous réserve de confirmer les résultats de l'indexation et de l'évaluation.

Ce choix est motivé par la nécessité de conserver suffisamment de contexte dans les documents techniques. Les premiers résultats communiqués montrent un hit@3 de 0,93 pour la configuration de 150 mots, contre 0,73 pour celle de 30 mots. Cependant, l'indexation de 150 mots doit être vérifiée avant de considérer cette comparaison comme définitive.

## Conséquences
La recherche sémantique dispose de morceaux contenant davantage de contexte.

Le nombre de morceaux à indexer est potentiellement réduit.

Certaines recherches très précises peuvent être moins performantes si les morceaux contiennent trop d'informations.

Il faudra surveiller les résultats de hit@1 et hit@3, ainsi que les questions pour lesquelles la recherche ne retrouve pas le bon document.

Les performances devront être réévaluées si le corpus documentaire évolue.
