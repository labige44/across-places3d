![Across Places 3D : un lieu réel construit une fois, utilisable dans tous les mondes 3D](../../.github/img/banner.png)

🇬🇧 [Read in English](../../.github/README.md)

**Un format ouvert pour refaire le monde extérieur en 3D : ses rues, ses routes, ses places et ses bâtiments.** Un seul fichier texte dit ce qui se trouve où, quelle taille ça fait, comment on y circule, quels fichiers 3D le montrent, qui les a faits et comment les réutiliser.

![La place de l'Étoile à Paris, refaite à partir de son fichier](../../.github/img/world-paris.jpg)

*Place de l'Étoile, Paris. Tout vient d'[un seul fichier](../../examples/9-paris-etoile/place3d.json), tiré lui-même de la carte en une commande. Données © contributeurs OpenStreetMap, ODbL 1.0.*

[Démarrer](DEMARRER.md) · [Le monde extérieur](MONDE-EXTERIEUR.md) · [Les routes](ROUTES.md) · [Les mesures](MESURES.md) · [Exemples](../../examples/README.md)

## Du vrai lieu à votre monde

| 1. Le lieu | 2. Son plan, avec les mesures | 3. Sa 3D |
|---|---|---|
| ![La place de l'Étoile vue du ciel](https://thumb.wikimedia.org/wikipedia/commons/thumb/7/79/Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg/960px-Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg) | ![Plan de la place de l'Étoile, avec les mesures](../../examples/9-paris-etoile/plan.fr.svg) | ![La place de l'Étoile en 3D](../../.github/img/world-paris.jpg) |

*Photo : [IGN, BD ORTHO 2018](https://commons.wikimedia.org/wiki/File:Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg), Licence Ouverte. Plan et 3D : © contributeurs OpenStreetMap, ODbL 1.0.*

## Les règles des routes, pour les jeux aussi

| France : à droite | Grande-Bretagne : à gauche |
|---|---|
| ![Les Champs-Élysées vus d'une voiture](../../.github/img/street-paris.jpg) | ![Whitehall vu d'une voiture](../../.github/img/street-london.jpg) |

| Des voitures qui les suivent : Paris | Londres |
|---|---|
| ![Des voitures tournent place de l'Étoile, dans le sens inverse des aiguilles d'une montre](../../examples/9-paris-etoile/traffic.svg) | ![Des voitures tournent à Trafalgar Square, dans le sens des aiguilles d'une montre](../../examples/10-london-trafalgar/traffic.svg) |

*Ces deux plans bougent. Leurs voitures, inventées, suivent les voies, les feux et les priorités des fichiers.*

On écrit le pays une fois. Le côté de la route, les voies, le sens des ronds-points, l'unité des panneaux et les limites habituelles en découlent.

| La question | La réponse |
|---|---|
| Grande route ou petite route ? | neuf classes, de l'autoroute au chemin, avec leur largeur et leur nombre de voies habituels |
| Où s'arrête une voiture, et laquelle ? | stops, feux et passages piétons sont des points de la route, avec un sens |
| Qui passe en premier ? | le feu, puis le panneau, puis le rond-point, puis la règle du pays |
| À quelle vitesse ? | le panneau, ou la règle du pays, ou rien : jamais une supposition |

Une commande écrit les voies, les stops et les virages pour un jeu. [Toutes les règles](ROUTES.md) · [70 pays et territoires qui roulent à gauche, 21 pays avec leurs limites](PAYS.md)

## Des mesures sur chaque plan

Des mètres dans le fichier, des mètres sur les plans français, des pieds et des mètres sur les plans anglais. Chaque plan dit si quelqu'un a mesuré, ou s'il est tracé d'après la carte. [Comment ça marche](MESURES.md)

## Les documents

| Pour les gens | |
|---|---|
| [Démarrer](DEMARRER.md) | les premiers pas, en quelques minutes |
| [Refaire le monde extérieur](MONDE-EXTERIEUR.md) | dans quel ordre, avec quelles règles |
| [Les règles des routes](ROUTES.md) | voies, stops, ronds-points, priorités, vitesses, et comment les mettre dans un jeu |
| [Les pays](PAYS.md) | de quel côté on roule, à quelle vitesse, dans quelle unité |
| [Tailles et distances](MESURES.md) | mètres et pieds, plans, état des lieux |
| [Guide des auteurs](GUIDE-AUTEURS.md) | partager ses bâtiments |
| [Guide des utilisateurs](GUIDE-UTILISATEURS.md) | reprendre ceux des autres |
| [Contribuer](CONTRIBUER.md) | ajouter un projet, un mot, un pays |

Les pages techniques n'existent qu'en anglais : [spécification](../SPEC.md), [tous les champs](../FIELDS.md), [numéros de bâtiments](../BUILDING-NUMBERS.md), [chargeurs pour les moteurs 3D](../../loaders/README.md). [Le vocabulaire](../VOCABULARY.md) est dans les deux langues.

**Pour les IA** : les [skills](../../skills/README.md). Ils sont à part, et contiennent les mêmes règles sous forme de consignes.

## Et l'intérieur ?

Il vient en dernier, quand on peut entrer. Le format descend jusqu'aux pièces et aux chaises : voir [le château de Chenonceau](../../examples/5-interior/place3d.json), dont les pièces ont été dessinées par des bénévoles d'OpenStreetMap. [D'où vient ce plan, et ce qu'il vaut](MESURES.md#les-plans-dintérieur).

## Qui le fait

Créé par [Kévin Bigeard](https://github.com/labige44), fondateur d'**[Across The Line](https://www.acrosstheline.fr/)**, une plateforme de sport pour les clubs, les courses et les athlètes.

Version 0.4, un brouillon : [dites-nous ce qui manque](CONTRIBUER.md#changer-le-format).
