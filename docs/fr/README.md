![Across Places 3D : un lieu réel construit une fois, utilisable dans tous les mondes 3D](../../.github/img/banner.png)

🇬🇧 [Read in English](../../.github/README.md)

**Un format ouvert pour refaire le monde extérieur en 3D : ses rues, ses routes, ses places et ses bâtiments.** Un seul fichier texte dit ce qui se trouve où, quelle taille ça fait, comment on y circule, quels fichiers 3D le montrent, qui les a faits, comment les réutiliser, et s'il existe une version plus belle.

Pour un **jeu de vélo**, un **jeu de voiture**, une **carte de ville**, le **blocking d'un film ou d'une vidéo**, un **projet d'histoire** ou une **visite virtuelle**.

![On construit un vrai lieu une fois, on ajoute un petit fichier, et chacun le reprend : jeu de vélo, jeu de voiture, carte de ville, blocking de film ou de vidéo, projet d'histoire, visite virtuelle](../../.github/img/rule.fr.svg)

![La place de l'Étoile à Paris, refaite à partir de son fichier](../../.github/img/world-paris.jpg)

*Place de l'Étoile, Paris. Tout vient d'[un seul fichier](../../examples/9-paris-etoile/places3d.json), tiré lui-même de la carte en une commande. L'Arc, les arbres et les voitures sont des modèles, dans des [versions qui s'améliorent](AMELIORER.md). Données © contributeurs OpenStreetMap, ODbL 1.0.*

[Démarrer](DEMARRER.md) · [Le monde extérieur](MONDE-EXTERIEUR.md) · [Les routes](ROUTES.md) · [Les mesures](MESURES.md) · [Améliorer](AMELIORER.md) · [Les qualités](QUALITE.md) · [Film](FILM.md) · [Exemples](../../examples/README.md)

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

## Préparer un plan de film ou de vidéo

![À gauche le plan en gris, avec une voiture orange. À droite le même en couleur : une voiture remonte les Champs-Élysées vers l'Arc de triomphe](../../.github/img/film-blocking.webp)

On place la caméra et les voitures dans la vraie rue, à sa vraie taille, avant de faire les vraies images. D'abord en gris, puis en couleur, avec des programmes gratuits. [Comment refaire celui-ci](FILM.md)

## Des mesures sur chaque plan

Des mètres dans le fichier, des mètres sur les plans français, des pieds et des mètres sur les plans anglais. Chaque plan dit si quelqu'un a mesuré, ou s'il est tracé d'après la carte. [Comment ça marche](MESURES.md)

## Le même identifiant, de plus en plus beau

| Version 1 | Version 2 : la forme | Version 3 : la pierre |
|---|---|---|
| ![Un bloc avec une ouverture carrée](../../.github/img/version-arc-v1.jpg) | ![L'Arc avec ses voûtes et ses statues](../../.github/img/version-arc-v2.jpg) | ![L'Arc avec ses blocs de pierre](../../.github/img/version-arc-v3.jpg) |

L'Arc garde son identifiant, seul son fichier 3D change. La taille, les passages et le poids sont contrôlés à chaque fois, et l'ancienne version reste, pour revenir en arrière.

**Quelqu'un en a fait une plus belle ?** Une commande va demander à l'auteur de chaque modèle que vous avez pris. Une autre prend les nouveautés :

```sh
python3 tools/places3d.py outdated places3d.json
python3 tools/places3d.py update places3d.json --all
```

| Une ville en retard | La même, à jour |
|---|---|
| ![Une ville avec un arc gris et des arbres en boule](../../.github/img/version-town-before.jpg) | ![La même ville avec la pierre, de vrais arbres et de vraies voitures](../../.github/img/version-town-after.jpg) |

[Améliorer, remplacer un arbre ou une voiture, revenir en arrière, rester à jour](AMELIORER.md)

## Une vraie ville n'est pas plate

| Montmartre, sur un sol plat | Le même fichier, avec sa pente |
|---|---|
| ![Montmartre à plat](../../.github/img/slope-paris-flat.jpg) | ![Montmartre et sa butte](../../.github/img/slope-paris.jpg) |

Une commande va chercher la forme du sol. Les rues montent, les escaliers ont de vraies marches, un socle bouche le vide sous les maisons. [Comment ça marche](PENTES.md)

## Léger pour un téléphone, riche pour une belle image

| Légère : 200 triangles | Normale : 1 874 | Détaillée : 8 352 |
|---|---|---|
| ![Un arbre fait de trois grosses boules](../../.github/img/quality-tree-light.jpg) | ![Le même arbre, avec ses touffes de feuilles](../../.github/img/quality-tree-normal.jpg) | ![Le même arbre, feuille par feuille](../../.github/img/quality-tree-detailed.jpg) |

Le même arbre, la même version, trois qualités. On en choisit une à l'export. Dans un jeu, on prend la belle de près et la légère de loin :

| Ce qu'on voit | Rouge : détaillée. Jaune : normale. Bleu : légère |
|---|---|
| ![L'Étoile vue d'une voiture](../../.github/img/quality-near.jpg) | ![La même vue, où chaque qualité a sa couleur](../../.github/img/quality-near-colours.jpg) |

Ici, les arbres et l'Arc demandent 108 632 triangles au lieu de 656 004. [Comment ça marche](QUALITE.md)

## Les documents

| Pour les gens | |
|---|---|
| [Démarrer](DEMARRER.md) | les premiers pas, en quelques minutes |
| [Refaire le monde extérieur](MONDE-EXTERIEUR.md) | dans quel ordre, avec quelles règles |
| [Les règles des routes](ROUTES.md) | voies, stops, ronds-points, priorités, vitesses, et comment les mettre dans un jeu |
| [Les pays](PAYS.md) | de quel côté on roule, à quelle vitesse, dans quelle unité |
| [Tailles et distances](MESURES.md) | mètres et pieds, plans, état des lieux |
| [Améliorer la 3D](AMELIORER.md) | une version après l'autre, remplacer un arbre, savoir si on est à jour |
| [Une 3D, plusieurs qualités](QUALITE.md) | légère pour un téléphone, belle de près et légère de loin dans un jeu |
| [Les pentes](PENTES.md) | obtenir la forme du sol, et y poser bâtiments, rues et escaliers |
| [Film et vidéo](FILM.md) | placer la caméra et les voitures dans la vraie rue, avant de tourner |
| [Gares, aéroports, ports](GARES.md) | des quais et des voies à leur vraie taille, et de quelle gare on parle |
| [Les autres normes](NORMES.md) | CityGML, IFC, IMDF, OpenDRIVE… ce que chacune couvre, et ce qu'on lui prend |
| [Les portes](PORTES.md) | un train, un bateau ou une route qui mène au lieu de quelqu'un d'autre |
| [Les essais](ESSAIS.md) | le format essayé sur les mondes des autres, avec des images |
| [Les versions](VERSIONS.md) | ce qui ne bouge plus, ce qui se prépare, jusqu'à quand un ancien fichier est lu |
| [Guide des auteurs](GUIDE-AUTEURS.md) | partager ses bâtiments |
| [Guide des utilisateurs](GUIDE-UTILISATEURS.md) | reprendre ceux des autres |
| [Contribuer](CONTRIBUER.md) | ajouter un projet, un mot, un pays |

Les pages techniques n'existent qu'en anglais : [spécification](../SPEC.md), [tous les champs](../FIELDS.md), [numéros de bâtiments](../BUILDING-NUMBERS.md), [chargeurs pour les moteurs 3D](../../loaders/README.md). [Le vocabulaire](../VOCABULARY.md) est dans les deux langues.

**Pour les IA** : les [skills](../../skills/README.md). Ils sont à part, et contiennent les mêmes règles sous forme de consignes.

## Et l'intérieur ?

Il vient en dernier, quand on peut entrer. Le format descend jusqu'aux pièces et aux chaises : voir [le château de Chenonceau](../../examples/5-interior/places3d.json), dont les pièces ont été dessinées par des bénévoles d'OpenStreetMap. [D'où vient ce plan, et ce qu'il vaut](MESURES.md#les-plans-dintérieur).

## Qui le fait

Créé par [Kévin Bigeard](https://github.com/labige44), fondateur d'**[Across The Line](https://www.acrosstheline.fr/)**, une plateforme de sport pour les clubs, les courses et les athlètes.

Version 0.8. Elle ne bouge plus pendant que des projets l'essaient, et les anciens fichiers sont lus pendant au moins un an : [les versions](VERSIONS.md). [Dites-nous ce qui manque](CONTRIBUER.md#changer-le-format).
