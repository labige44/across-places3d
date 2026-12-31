# Améliorer la 3D, version après version

🇬🇧 [In English](../IMPROVE.md)

**L'identifiant ne change jamais. Le fichier 3D, si.** On publie tôt, avec un modèle simple. On l'améliore ensuite, autant de fois qu'on veut, sans rien casser chez ceux qui l'utilisent.

| Version 1 | Version 2 | Version 3 |
|---|---|---|
| ![Un bloc avec une ouverture carrée](../../.github/img/version-arc-v1.jpg) | ![L'Arc avec ses voûtes et ses statues, d'une seule couleur](../../.github/img/version-arc-v2.jpg) | ![L'Arc avec ses blocs de pierre](../../.github/img/version-arc-v3.jpg) |
| le volume de la carte | **la forme** : voûtes, corniche, statues | **les matières** : la pierre. La forme ne bouge pas |

*L'Arc de Triomphe, `arc_de_triomphe` dans [l'exemple 9](../../examples/9-paris-etoile/places3d.json). Trois fichiers, un seul identifiant. Les statues et les reliefs sont suggérés, pas copiés.*

1. [La règle en six étapes](#1-la-règle-en-six-étapes)
2. [Ce qui ne change jamais](#2-ce-qui-ne-change-jamais)
3. [Faire une nouvelle version](#3-faire-une-nouvelle-version)
4. [Remplacer un arbre ou une voiture](#4-remplacer-un-arbre-ou-une-voiture)
5. [Est-ce que je suis à jour ?](#5-est-ce-que-je-suis-à-jour-)
6. [Reprendre le monde d'un autre](#6-reprendre-le-monde-dun-autre)
7. [Dans un jeu](#7-dans-un-jeu)

## 1. La règle en six étapes

1. **Lire.** Quelle version est en place, ce qui a déjà été essayé, ce qui a été refusé.
2. **Essayer.** Une seule couche à la fois : la forme, **ou** les matières, **ou** la lumière. Sinon, on ne sait plus ce qui a fait du bien ou du mal.
3. **Contrôler.** La taille, le point zéro, les passages, le poids. L'outil refuse ce qui casserait.
4. **Comparer.** Deux images prises **du même endroit**, avant et après, à côté d'une photo du vrai lieu. Pas mieux ? On refuse.
5. **Remplacer.** Le nouveau fichier prend la place. L'ancien reste.
6. **Noter.** Une ligne : la date, ce qui a changé, et pourquoi.

**Avant d'embellir, une répétition à vide** : mettez une autre version, revenez à la première, et vérifiez que tout est revenu pareil. Si le chemin du retour marche, on peut essayer sans crainte.

## 2. Ce qui ne change jamais

On l'écrit une fois dans le fichier, sous le nom de `contract`. Une nouvelle version qui ne le respecte pas est refusée.

```json
"contract": {
  "size": [50.4, 50, 28.2],
  "maxTriangles": 30000,
  "open": [[-5.5, 0.1, -14, 5.5, 20, 14]]
}
```

| Le mot | Ce qu'il protège |
|---|---|
| `size`, `margin` | la largeur, la hauteur et la profondeur en mètres, et l'écart permis |
| `maxTriangles`, `maxBytes` | le poids, pour que ça reste fluide |
| `open` | les passages qui doivent rester libres, comme la voûte de l'Arc |
| `nodes` | les morceaux que le jeu fait bouger : roues, portes, phares |
| `animations` | les mouvements qui doivent rester |

Sans `contract`, l'outil compare quand même la taille et le point zéro avec la version en place.

**La taille était fausse ?** C'est la base qu'on corrige, pas le décor. Faites-en une version à part, avec `--changed size` et la source de la nouvelle mesure. Le décor vient après.

## 3. Faire une nouvelle version

```sh
python3 tools/places3d.py versions places3d.json arc_de_triomphe
```

```text
arc_de_triomphe  Arc de Triomphe
    1  2026-12-31  first      The plain volume of the map: square openings
    2  2026-12-31  shape      The two real vaults, the cornice, the shields and the statues
  > 3  2026-12-31  materials  Blocks of stone. The shape does not move
```

Votre nouveau modèle est prêt :

```sh
python3 tools/places3d.py add places3d.json arc_de_triomphe --model essai.glb --changed light --note "Éclairé la nuit" --by "Votre nom"
```

L'outil le contrôle, le range sous `models/arc_de_triomphe-v4.glb` et l'ajoute à la liste. **Rien n'est encore remplacé.** Comparez, puis décidez :

```sh
python3 tools/places3d.py use places3d.json arc_de_triomphe 4                          # on la prend
python3 tools/places3d.py use places3d.json arc_de_triomphe 3                          # on revient en arrière
python3 tools/places3d.py refuse places3d.json arc_de_triomphe 4 --why "Trop jaune"    # on n'en veut pas
```

Une version refusée reste dans la liste avec sa raison : personne ne perdra de temps à la refaire. Un fichier partagé n'est jamais écrasé : une correction, même petite, est une nouvelle version.

## 4. Remplacer un arbre ou une voiture

Un arbre est décrit une fois et répété partout. Changer son fichier les change donc tous.

| Avant | Après | Un autre arbre |
|---|---|---|
| ![Une boule sur un bâton](../../.github/img/version-tree-v1.jpg) | ![Un tronc, des branches, des feuilles](../../.github/img/version-tree-v2.jpg) | ![Un cerisier en fleur](../../.github/img/version-tree-cherry.jpg) |
| ![Une voiture faite de deux boîtes](../../.github/img/version-car-v1.jpg) | ![Une voiture avec ses vitres et ses roues](../../.github/img/version-car-v2.jpg) | ![Un taxi](../../.github/img/version-car-taxi.jpg) |

Ils viennent de [notre collection](../../examples/11-trees-and-cars/places3d.json), libre de droits. Pour en prendre un :

```sh
C=https://raw.githubusercontent.com/labige44/across-places3d/master/examples/11-trees-and-cars/places3d.json
python3 tools/places3d.py add places3d.json plane_trees --from "$C#cherry_tree" --use
```

| Place de l'Étoile, tout en version 1 | Tout à jour | Des cerisiers à la place des platanes |
|---|---|---|
| ![La place avec des arbres en boule](../../.github/img/version-paris-before.jpg) | ![La place avec de vrais arbres](../../.github/img/version-paris-after.jpg) | ![La place avec des arbres roses](../../.github/img/version-paris-cherry.jpg) |

Les cerisiers sont jolis, mais faux : à l'Étoile, ce sont des platanes. Le fichier les garde donc comme **version refusée**, avec cette raison.

**Attention au poids.** L'arbre en version 2 a 1 874 triangles au lieu de 112, et la place compte 672 arbres. Sur un téléphone, ou pour les arbres lointains, prenez sa **qualité légère** : 200 triangles. [Une 3D, plusieurs qualités](QUALITE.md).

**Les voitures** : décrivez chacune sans position, puis listez-les dans `traffic.vehicles`. `assemble --cars` les pose sur les bonnes voies, dans le bon sens. Un identifiant écrit deux fois sort deux fois plus souvent.

## 5. Est-ce que je suis à jour ?

Chaque modèle pris ailleurs garde l'adresse de son auteur, dans `model.from`. Une commande va lui demander :

```sh
python3 tools/places3d.py outdated places3d.json
```

```text
NEWER         the_arch  2 -> 3   …/9-paris-etoile/places3d.json#arc_de_triomphe
              3  2026-12-31  Blocks of stone. The shape does not move
up to date    lime_trees  version 1   …/11-trees-and-cars/places3d.json#lime_tree
```

| L'outil dit | Cela veut dire |
|---|---|
| `up to date` | vous avez la dernière |
| `NEWER` | il y en a une plus récente, avec ce qui a changé |
| `QUALITIES` | la même version existe maintenant aussi [en plus léger ou en plus riche](QUALITE.md). Vous êtes à jour |
| `CHANGED` | le fichier a changé sans nouveau numéro : regardez avant de prendre |
| `the author went back` | l'auteur est revenu à une version plus ancienne |
| `refused here` | vous avez déjà dit non à celle-là |
| `GONE`, `NO ANSWER` | elle n'existe plus, ou le site ne répond pas. Votre copie marche toujours |
| `LICENCE CHANGED` | la licence n'est plus la même : à lire avant de prendre |

Pour prendre les nouvelles :

```sh
python3 tools/places3d.py update places3d.json the_arch          # une seule
python3 tools/places3d.py update places3d.json --all --look      # voir ce qui passerait, sans rien changer
python3 tools/places3d.py update places3d.json --all --wait      # les rapporter, sans les mettre en place
python3 tools/places3d.py update places3d.json --all             # toutes
```

Chacune passe par les mêmes contrôles, et l'ancienne reste là pour revenir en arrière.

**« Plus récente » ne veut pas dire « plus belle ».** L'outil dit ce qui est nouveau, et si ça tient en place. Pour savoir si c'est plus beau, il faut regarder.

## 6. Reprendre le monde d'un autre

**Quelques modèles** : prenez-les avec `add --from`. **Tout le lieu** : copiez le dossier, et écrivez d'où il vient :

```json
"copyOf": "https://example.org/town/places3d.json"
```

Ensuite, `outdated` dit aussi ce qui a été ajouté, enlevé ou décrit autrement là-bas. Ce que vous avez changé vous-même est marqué `yours`, et n'est jamais remplacé.

| Une ville inventée, en retard | La même après `update --all` |
|---|---|
| ![Une ville avec un arc gris, des arbres en boule et des voitures en boîtes](../../.github/img/version-town-before.jpg) | ![La même ville avec la pierre, de vrais arbres et de vraies voitures](../../.github/img/version-town-after.jpg) |

**Essayez** : [l'exemple 12](../../examples/12-another-world/places3d.json) est en retard exprès : six modèles ont une version plus récente, et deux existent aussi en léger.

```sh
cp -r examples/12-another-world essai
python3 tools/places3d.py outdated essai/places3d.json
python3 tools/places3d.py update essai/places3d.json --all
```

**Vous avez amélioré le modèle d'un autre ?** Ce n'est plus sa version, c'est la vôtre : écrivez `derivedFrom` à la place de `from`, et partagez-la. Il pourra la reprendre.

## 7. Dans un jeu

- **Un jeu garde ses versions** jusqu'à ce que son auteur dise oui. Rien ne se met à jour tout seul, encore moins pendant qu'on joue.
- **Copiez les fichiers dans le jeu.** Ne les chargez pas depuis le site de l'auteur.
- Retrouvez les choses par leur **identifiant**, jamais par le nom du fichier.
- Après un remplacement, rejouez les passages importants : traverser l'Arc, ouvrir une porte, faire un tour de circuit.

Pour savoir chaque nuit s'il y a du nouveau, `outdated --strict` répond par une erreur dès qu'une version plus récente existe. `--json` donne la même chose pour un programme.
