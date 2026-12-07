# ADR 007 : Taille des morceaux de l'index de recherche

Date : 07/12/2026 · Fait par : Hajar Belhachmi

## Contexte
La recherche par le sens découpe les 17 documents du corpus (2 367 mots) en morceaux, puis range un vecteur par morceau. La taille des morceaux décide de ce que la recherche rend, et de ce que le LLM lira à la séance 11 : il faut trouver le bon passage avec la réponse dedans, sans surcharger un petit modèle qui tourne sur un portable sans carte graphique.

## Options étudiées
1. **30 mots, chevauchement 10 : 118 morceaux, index en 127 s, hit@1 = 0,53, hit@3 = 0,73.** Avantages : chaque morceau parle d'une seule chose ; le LLM aurait peu de texte à lire. Inconvénients : la phrase qui contient la réponse est souvent coupée, donc le bon document est trouvé sans la réponse ; l'index est le plus gros (118 vecteurs).
2. **150 mots, chevauchement 30 : 22 morceaux, index en 109 s, hit@1 = 0,67, hit@3 = 0,93.** Avantages : la réponse et son contexte sont dans le même morceau ; meilleurs résultats aux deux mesures ; un index petit (22 vecteurs). Inconvénients : un morceau mélange plusieurs sujets, donc le registre de maintenance, fait de lignes sans rapport, reste difficile (la question sur la pompe P4 est ratée) ; le LLM devra lire plus de texte.
3. **60 mots, chevauchement 15 (valeur par défaut) : 55 morceaux, index en 121 s.** Non mesuré avec evaluate pour cet ADR ; c'est un compromis que nous n'avons pas comparé.

## Décision
Nous retenons **150 mots avec un chevauchement de 30**. La raison principale est la contrainte de fiabilité : un incident ne doit pas être traité avec une procédure incomplète, et c'est avec cette taille que le bon passage, réponse comprise, est le plus souvent parmi les trois premiers résultats (14 questions sur 15 contre 11 sur 15).

## Conséquences
Cela facilite la réponse du LLM à la séance 11 : les trois morceaux trouvés donnent environ 450 mots (autour de 700 jetons) de contexte, contre environ 90 mots avec 30 mots. Cela rend plus difficile le travail du modèle de 1,5 milliard de paramètres sur un portable sans carte graphique : la consigne est plus longue, donc la réponse sera plus lente (plusieurs secondes de plus) et le petit modèle risque de se perdre dans un contexte plus grand. Il faudra surveiller le temps de réponse de la séance 11, les questions qui portent sur des lignes isolées du registre (hit@1 reste à 0,67), et refaire la mesure si le corpus grandit : 15 questions de test donnent une estimation grossière, une question de plus ou de moins change le résultat de 0,07.
