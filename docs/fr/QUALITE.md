# Une 3D, plusieurs qualités

🇬🇧 [In English](../QUALITY.md)

**La même chose, plus ou moins détaillée.** Légère pour un téléphone, ou pour ce qui est loin. Détaillée pour une belle image, ou pour ce qui est tout près.

| Légère | Normale | Détaillée |
|---|---|---|
| ![Un arbre fait de trois grosses boules](../../.github/img/quality-tree-light.jpg) | ![Le même arbre, avec ses touffes de feuilles](../../.github/img/quality-tree-normal.jpg) | ![Le même arbre, feuille par feuille](../../.github/img/quality-tree-detailed.jpg) |
| 200 triangles, 18 ko | 1 874 triangles, 133 ko | 8 352 triangles, 615 ko |
| ![L'Arc, tout simple](../../.github/img/quality-arc-light.jpg) | ![L'Arc avec ses statues](../../.github/img/quality-arc-normal.jpg) | ![L'Arc avec des statues plus rondes et des personnages sur les frises](../../.github/img/quality-arc-detailed.jpg) |
| 426 triangles, 58 ko | 19 038 triangles, 1,3 Mo | 91 522 triangles, 2,1 Mo |

*Un modèle 3D est fait de triangles. Plus il y en a, plus il est fin, et plus l'ordinateur travaille.*

1. [Les trois règles](#1-les-trois-règles)
2. [Exporter dans une qualité](#2-exporter-dans-une-qualité)
3. [Dans un jeu : beau de près, léger de loin](#3-dans-un-jeu--beau-de-près-léger-de-loin)
4. [Ajouter une qualité à un modèle](#4-ajouter-une-qualité-à-un-modèle)
5. [Les modèles pris chez les autres](#5-les-modèles-pris-chez-les-autres)

## 1. Les trois règles

1. **La qualité normale existe toujours.** C'est le modèle lui-même. Les deux autres sont facultatives : s'il en manque une, on prend la normale.
2. **Seul le détail change.** Même taille, même place, mêmes couleurs. Sinon, l'arbre sauterait quand on s'en approche. L'outil refuse un fichier qui ne respecte pas ça.
3. **Une qualité appartient à une version.** Quand le modèle s'améliore, la nouvelle version commence avec sa qualité normale. On fait ensuite les autres, si ça vaut le coup.

| | La version | La qualité |
|---|---|---|
| Ce qu'elle dit | c'est mieux qu'avant | c'est pareil, en plus léger ou en plus riche |
| Combien on en utilise | une à la fois | une seule, ou les trois selon la distance |
| Pour en savoir plus | [Améliorer la 3D](AMELIORER.md) | cette page |

## 2. Exporter dans une qualité

```sh
python3 tools/places3d.py assemble places3d.json --quality light -o telephone.glb
python3 tools/places3d.py assemble places3d.json -o normal.glb
python3 tools/places3d.py assemble places3d.json --quality detailed -o image.glb
```

`light` veut dire légère, `detailed` détaillée.

| La place de l'Étoile en léger | La même en normal |
|---|---|
| ![La place vue d'en haut, en qualité légère](../../.github/img/quality-paris-light.jpg) | ![La place vue d'en haut, en qualité normale](../../.github/img/quality-paris-normal.jpg) |

| Toute la place, avec ses rues et ses voitures | Triangles à dessiner | Fichier |
|---|---|---|
| légère | 299 798 | 5,6 Mo |
| normale | 2 398 154 | 7,9 Mo |
| détaillée | 6 007 626 | 9,7 Mo |

L'outil donne ces deux chiffres à chaque export, et dit ce qui n'existe pas dans la qualité demandée.

Combien de triangles un téléphone peut-il dessiner ? Ça dépend du téléphone et du reste du jeu. Essayez sur le plus lent que vous voulez accepter.

## 3. Dans un jeu : beau de près, léger de loin

Le meilleur des deux : chaque chose change de qualité quand on se déplace.

| Ce qu'on voit | La qualité utilisée |
|---|---|
| ![L'Étoile vue d'une voiture, avec des feuilles sur l'arbre le plus proche](../../.github/img/quality-near.jpg) | ![La même vue, où chaque qualité a sa couleur](../../.github/img/quality-near-colours.jpg) |

*Rouge : détaillée. Jaune : normale. Bleu : légère. D'ici, l'ordinateur dessine 108 632 triangles pour les arbres et l'Arc, au lieu de 656 004 tout en normal.*

| | Détaillée, à moins de | Légère, à plus de |
|---|---|---|
| La règle | 2 fois son plus grand côté | 10 fois son plus grand côté |
| Un arbre de 10 m | 20 m | 100 m |
| L'Arc, 50 m de large | 101 m | 504 m |

Ces deux nombres sont notre choix, pas une loi. Regardez votre monde, puis changez `near` et `far`.

**three.js**

```js
const { world } = await loadPlace('places3d.json', new GLTFLoader(), { quality: 'auto' });
```

**Godot**

```gdscript
loader.quality = "auto"
```

Les deux ont été essayés, sur Paris et Londres. Pour Unity et Unreal, choisissez une seule qualité pour tout le lieu, avec `placements --quality light` : le changement selon la distance n'est pas écrit pour eux.

**Bon à savoir** : `auto` charge les fichiers de toutes les qualités. Si la mémoire manque, prenez `light` partout.

## 4. Ajouter une qualité à un modèle

```sh
python3 tools/places3d.py quality places3d.json mairie light --model mairie_legere.glb
python3 tools/places3d.py quality places3d.json mairie detailed --model mairie_riche.glb
```

Ou tout d'un coup, avec une nouvelle version :

```sh
python3 tools/places3d.py add places3d.json mairie --model nouvelle.glb --light nouvelle_legere.glb --by "Votre nom"
```

L'outil la compare à la qualité normale : même taille, même point zéro, passages toujours ouverts, plus légère ou plus riche. Le fichier normal ne bouge pas.

**Pour réussir une version légère**

- Gardez la silhouette et les couleurs : de loin, on ne voit que ça.
- Enlevez d'abord les plus petites choses, puis ce qui est caché.
- Remplacez les sculptures par des blocs simples, et les motifs par une petite image.
- Gardez le nom des pièces que le jeu fait bouger, comme les roues.
- **Commencez par ce qui se répète.** Un seul arbre léger en allège 672.

Blender (le modificateur Decimate) et [glTF Transform](https://gltf-transform.dev/cli) (`simplify`) savent enlever des triangles. Nous ne les avons pas utilisés ici : nos modèles viennent de [petits programmes](../../examples/README.md#models-that-get-better), qui dessinent chaque qualité.

**Elle est ratée ?** `quality … --replace` en met une meilleure. Le nouveau fichier prend un autre nom, et l'ancien reste pour ceux qui l'utilisent.

## 5. Les modèles pris chez les autres

Les qualités viennent avec le modèle, par `add --from` comme par `update`. L'auteur ajoute une version légère plus tard ? `outdated` le dit :

```text
QUALITIES     lime_trees  version 1   …/11-trees-and-cars/places3d.json#lime_tree
              the same version, now also in light
```

C'est-à-dire : la même version, maintenant aussi en léger. Votre modèle est toujours à jour. `update` ajoute seulement le fichier qui manque.

## Comment c'est écrit

Dans le modèle, à côté de son fichier :

```json
"model": {
  "url": "models/plane_trees-v2.glb",
  "version": 2,
  "license": "CC0-1.0",
  "triangles": 1874,
  "qualities": {
    "light": { "url": "models/plane_trees-v2-light.glb", "triangles": 200 },
    "detailed": { "url": "models/plane_trees-v2-detailed.glb", "triangles": 8352 }
  }
}
```

La licence, les auteurs et la position sont ceux du modèle. Un programme qui ne connaît pas les qualités montre `url`, et il a raison. [Les règles exactes, en anglais](../SPEC.md#qualities-of-a-version).
