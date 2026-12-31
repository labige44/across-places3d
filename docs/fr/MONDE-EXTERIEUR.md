# Refaire le monde extérieur

🇬🇧 [In English](../OUTDOORS.md)

Un lieu, c'est d'abord ce qu'on voit en marchant dans la rue. On commence là. Les pièces et les chaises viennent en dernier, et la plupart des lieux n'en ont jamais besoin.

| Place de l'Étoile, Paris | Trafalgar Square, Londres |
|---|---|
| ![La place de l'Étoile refaite à partir de son fichier](../../.github/img/world-paris.jpg) | ![Trafalgar Square refait à partir de son fichier](../../.github/img/world-london.jpg) |

*Montés par une commande à partir de [leurs](../../examples/9-paris-etoile/places3d.json) [fichiers](../../examples/10-london-trafalgar/places3d.json). Données © contributeurs OpenStreetMap, ODbL 1.0.*

## L'ordre

Chaque étape tient sans la suivante. On s'arrête là où le projet n'a pas besoin de plus.

| | Quoi | Où dans le fichier | C'est bon quand |
|---|---|---|---|
| 1 | **Le cadre** : quel lieu, quel pays, jusqu'où | `geometry`, `country`, `origin` | le pays est écrit : le côté de la route et les unités en dépendent |
| 2 | **Les routes** : elles portent tout le reste | `ways`, `traffic` | elles se rejoignent, chacune a sa classe. [Les règles](ROUTES.md) |
| 3 | **Le sol** : places, trottoirs, herbe, eau | `areas` | aucun trou entre une route et une façade |
| 4 | **Les bâtiments** : le contour, puis la hauteur, puis le toit | `buildings` | on reconnaît le monument depuis la rue |
| 5 | **Ce qui est posé là** : arbres, lampadaires, bancs, statues | `objects` | décrit une fois, répété ensuite |
| 6 | **Le modèle 3D** des quelques bâtiments qui comptent | `buildings[].model` | il est à sa place, avec sa licence |
| 7 | **L'intérieur**, seulement si on peut y entrer | `buildings[].levels` | on dit d'où viennent [les mesures](MESURES.md#les-plans-dintérieur) |

## Huit règles

1. **1 unité = 1 mètre.** Pour chaque arbre et chaque bordure. L'est est +X, le haut +Y, le sud +Z.
2. **Un seul zéro pour tout le lieu**, au sol. Tout se mesure à partir de lui.
3. **La rue se regarde à hauteur d'yeux, 1,60 m.** On vérifie de là avant de dire que c'est fini, pas seulement depuis le ciel.
4. **On compare avec une photo** prise du même endroit. On l'écrit dans `image`, avec son auteur et sa licence.
5. **Ce que personne n'a mesuré est signalé.** Un bâtiment sans hauteur est dessiné plus pâle, à la hauteur habituelle de ses voisins, et reste sans hauteur dans le fichier.
6. **On répète, on ne recopie pas.** Un lampadaire décrit une fois, posé quarante fois.
7. **On cite la carte et les photos.**
8. **Ce qu'on ajoute pour remplir la scène le dit.** Des passants, des voitures garées, un arbre que personne n'a vu : `"decor": true`. La rue est vivante, et personne ne les prend pour des faits.

## Le faire

```sh
python3 tools/places3d.py from-osm carte.json --download --bbox 48.8716,2.2917,48.8760,2.2984 --country FR --built-up yes --name "Place de l'Étoile" --repository https://github.com/vous/votre-projet -o places3d.json
python3 tools/places3d.py validate places3d.json
python3 tools/places3d.py draw places3d.json --lang fr -o plan.svg            # le plan, avec ses mesures
python3 tools/places3d.py measure places3d.json --lang fr -o mesures.md       # l'état des lieux
python3 tools/places3d.py roads places3d.json -o roads.json                   # voies, stops et limites, pour un jeu
python3 tools/places3d.py build places3d.json --cars -o lieu.glb              # la 3D
```

Le cadre est sud, ouest, nord, est. Moins d'un kilomètre : une place et ses rues.

**Le lieu n'est pas plat ?** Allez chercher son sol, puis ajoutez `--terrain` à la construction : [les pentes](PENTES.md).

## Les tailles habituelles, quand la carte ne dit rien

Pour dessiner quelque chose de crédible. **Ne jamais les écrire dans le fichier comme si on les avait mesurées.**

| | Mètres |
|---|---|
| Un étage de logement | 3 |
| Un étage d'immeuble ancien | 3,2 à 4 |
| Bordure de trottoir | 0,15 de haut |
| Trottoir | 1,5 à 3 de large |
| Porte | 0,9 × 2,1 |
| Lampadaire | 4 à 5 dans une rue, 8 à 10 sur une avenue |
| Arbre de rue | 6 à 15 |
| Banc | 1,8 × 0,6 |
| Voiture garée | 4,3 × 1,8 |

## D'où viennent les faits

| Il vous faut | Regardez | On peut le partager |
|---|---|---|
| Contours, rues, arbres | [OpenStreetMap](https://www.openstreetmap.org) | oui, ODbL, avec le crédit |
| Hauteurs des bâtiments | les données publiques du pays. En France, la [BD TOPO](https://geoservices.ign.fr/bdtopo) | lire sa licence |
| Forme du sol | `terrain --download` : l'[IGN](https://geoservices.ign.fr/rgealti) en France, des sources publiques ailleurs | oui, avec le crédit |
| Photos | [Wikimedia Commons](https://commons.wikimedia.org), ou les vôtres | oui, chacune avec son auteur et sa licence |
| Un plan, une hauteur | Google Maps, Google Earth, Street View | **non** |
