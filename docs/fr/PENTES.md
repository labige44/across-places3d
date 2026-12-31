# Les pentes

🇬🇧 [In English](../SLOPES.md)

**Une vraie ville n'est pas plate.** Sans la pente, les escaliers ne mènent nulle part et le Sacré-Cœur est au niveau du boulevard.

| Montmartre, sur un sol plat | Le même fichier, avec sa pente |
|---|---|
| ![Montmartre à plat](../../.github/img/slope-paris-flat.jpg) | ![Montmartre et sa butte](../../.github/img/slope-paris.jpg) |

*[Exemple 13](../../examples/13-paris-montmartre/places3d.json) : 66 m entre le boulevard et le sommet. Carte © les contributeurs d'OpenStreetMap, ODbL 1.0. Altitudes : IGN, RGE ALTI, Licence Ouverte 2.0.*

1. [Obtenir la forme du sol](#1-obtenir-la-forme-du-sol)
2. [Trois façons de se poser sur une pente](#2-trois-façons-de-se-poser-sur-une-pente)
3. [Voir ce qui ne va pas](#3-voir-ce-qui-ne-va-pas)
4. [Faire la 3D](#4-faire-la-3d)
5. [Exporter un bâtiment pour une pente](#5-exporter-un-bâtiment-pour-une-pente)
6. [Dans un jeu](#6-dans-un-jeu)
7. [Ce que ça vaut](#7-ce-que-ça-vaut)

## 1. Obtenir la forme du sol

```sh
python3 tools/places3d.py terrain places3d.json --download ign      # la France, précis
python3 tools/places3d.py terrain places3d.json --download world    # partout, moins précis
```

Une petite image est écrite à côté du fichier : plus un point est clair, plus le sol est haut. La licence et le crédit sont écrits aussi. `--size LARGEUR PROFONDEUR` sert quand le lieu n'est qu'un point, `--step 2` donne un sol plus fin.

Vous avez déjà la vôtre ? Écrivez-la dans `terrain.heightmap` : un PNG gris de **16 bits**, le nord en haut, centré sur l'origine du lieu. Avec 8 bits, le sol ressemble à un escalier.

## 2. Trois façons de se poser sur une pente

![Deux maisons et un pont couvert à flanc de colline](../../.github/img/slope-three.jpg)

*[Exemple 14](../../examples/14-slope/places3d.json), une colline inventée. De gauche à droite : `keep`, `level`, `over`.*

| `ground.fit` | Ce que devient le sol | Quand |
|---|---|---|
| `keep` (garder), ou rien | il reste comme il est. Un socle bouche le vide du côté bas, le côté haut rentre dans la colline | presque toutes les maisons d'une ville |
| `level` (aplanir) | il est aplani sous le bâtiment, puis rejoint la pente autour | un stade, une gare, un bâtiment sur sa plate-forme |
| `over` (passer au-dessus) | on n'y touche pas, on ne bouche rien | un pont, un viaduc |

```json
{ "id": "mairie", "anchor": { "lat": 48.8866, "lon": 2.3431 }, "ground": { "fit": "keep", "depth": 6 } }
```

- **La hauteur est celle du sol au point `anchor`.** Pas celle du coin le plus bas.
- `depth` : de combien les murs du modèle descendent sous y = 0. S'ils descendent assez, aucun socle n'est ajouté.
- `outline` : ce qui touche le sol, quand c'est plus grand que le contour du bâtiment, avec ses marches et ses terrasses.
- Un pont dit la hauteur de son zéro dans `anchor.altitude`.

**Le reste suit tout seul** : les rues épousent la pente, les arbres restent droits, les voitures s'inclinent, les escaliers ont de vraies marches, l'eau calme reste plate, les ponts vont tout droit d'une rive à l'autre.

| Rue Foyatier, 43 % |
|---|
| ![Des marches qui montent entre deux rangées d'arbres](../../.github/img/slope-steps.jpg) |

## 3. Voir ce qui ne va pas

```sh
python3 tools/places3d.py terrain places3d.json
```

La commande donne le point le plus bas et le plus haut, les bâtiments qui laisseraient un vide et de combien, puis les rues et les escaliers les plus raides. `validate` prévient quand une altitude ne va pas avec le sol, ou quand `level` creuserait une falaise.

[Les plans](../../examples/13-paris-montmartre/plan.fr.svg) montrent la pente avec des courbes de niveau : le long de chacune, l'altitude est la même. Là où elles se serrent, ça monte fort.

## 4. Faire la 3D

```sh
python3 tools/places3d.py assemble places3d.json --ground --terrain -o lieu.glb   # avec les modèles
python3 tools/places3d.py build places3d.json --terrain -o lieu.glb               # seulement des volumes simples
```

Sans `--terrain`, tout est posé sur un sol plat, comme avant.

## 5. Exporter un bâtiment pour une pente

- y = 0 est le sol **au point `anchor`**, souvent la porte principale.
- **Faites descendre les murs sous zéro** : 2 à 6 m suffisent presque partout. Personne ne voit ce qui est dans la terre, et votre bâtiment tient sur n'importe quelle pente.
- Dites-le : `"ground": { "depth": 4 }`. L'outil mesure votre fichier et vous prévient si c'est faux.
- Ne mettez pas la colline dans votre modèle. Elle y serait deux fois.

## 6. Dans un jeu

Votre jeu a son propre sol. Donnez sa hauteur au chargeur :

```js
const { world } = await loadPlace(adresse, loader, { groundAt: (x, z) => monSol.hauteur(x, z) });
```

Dans Godot : `loader.ground_at = func(x, z): return mon_sol.hauteur(x, z)`. Pour Unity, Unreal ou votre propre moteur, `placements --terrain` donne la liste de tout ce qui est posé, avec sa hauteur, et dit de combien le sol descend sous chaque bâtiment.

## 7. Ce que ça vaut

- **IGN, en France** : des relevés faits par avion, un point tous les mètres ou tous les cinq mètres. Les bâtiments et les arbres sont enlevés.
- **Monde** : un mélange de sources publiques, de quelques mètres à trente entre deux vrais points. Bon pour une colline, pas pour un trottoir. [Ses sources, à citer](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
- **Un mur de soutènement devient un talus raide** : entre deux points, le sol monte régulièrement.
- Une rue à flanc de colline penche un peu sur le côté. En vrai, elle est plus plate.
