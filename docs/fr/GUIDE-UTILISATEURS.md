# Guide des utilisateurs

🇬🇧 [In English](../GUIDE-USERS.md)

Vous faites un jeu, une carte, un simulateur ou un film, et vous voulez utiliser des lieux que d'autres ont faits.

## Trouver un lieu

- Dans la [liste](../../list/places.geojson) : un point par projet, avec son lien et sa licence. Déposez le fichier sur [geojson.io](https://geojson.io) pour le voir sur une carte.
- Dans un projet : ouvrez son `places3d.json`, à la racine du dépôt.

La plupart des projets de la liste n'ont pas encore de `places3d.json`. On peut quand même regarder, et [demander à l'auteur](../invitation.md).

## Voir ce qu'on a le droit de prendre

```sh
python3 tools/places3d.py read places3d.json
```

La commande liste les bâtiments, ce qui est réutilisable, sous quelle licence, et ce que le fichier ne dit pas.

| Le modèle dit | Vous pouvez |
|---|---|
| `CC0-1.0` | tout faire |
| `CC-BY-4.0`, `MIT` | tout faire, avec les crédits |
| `ODbL-1.0` | le réutiliser avec les crédits ; si vous publiez une version améliorée des données, gardez la même licence |
| `CC-BY-SA-4.0` | le réutiliser avec les crédits ; partagez vos changements sous la même licence |
| `CC-BY-NC-4.0` | le réutiliser avec les crédits, sans gagner d'argent |
| `… AND …` | les respecter toutes |
| `… OR …` | choisir celle que vous préférez |
| rien | regarder seulement. Demandez à l'auteur |

Ce tableau est un aide-mémoire, pas un conseil juridique : c'est le texte de la licence qui décide.

## Le mettre dans son monde

**Dans n'importe quel moteur, sans code.** Une commande met chaque modèle à sa place dans un seul `.glb` :

```sh
python3 tools/places3d.py assemble places3d.json -o lieu.glb            # les modèles
python3 tools/places3d.py assemble places3d.json --ground -o lieu.glb   # avec le sol, les rues et les arbres
python3 tools/places3d.py assemble places3d.json --quality light -o telephone.glb   # plus léger, si l'auteur l'a fait
```

**Pour le filmer**, en gris ou en couleur : [préparer un plan](FILM.md).

**Avec du code**, pour charger les bâtiments un par un, copiez un [chargeur](../../loaders/README.md) dans votre projet. Cette page dit lesquels ont vraiment été essayés.

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { loadPlace } from './places3d.js';

const { world, credits, missing } = await loadPlace('https://example.org/places3d.json', new GLTFLoader());
scene.add(world);
```

Il sait aussi montrer [le beau modèle de près et le léger de loin](QUALITE.md#3-dans-un-jeu--beau-de-près-léger-de-loin).

## Y faire rouler des voitures

```sh
python3 tools/places3d.py roads places3d.json -o roads.json
```

Voies, stops, feux, virages et limites, du bon côté de la route pour le pays. [Comment s'en servir dans un jeu](ROUTES.md#11-dans-un-jeu).

## Utiliser un lieu qui n'a aucun fichier 3D

Un lieu décrit peut être monté à partir de ses nombres :

```sh
python3 tools/places3d.py build places3d.json -o lieu.glb                        # tout, en volumes simples
python3 tools/places3d.py build places3d.json --building castle -o chateau.glb   # un bâtiment, prêt à partager
python3 tools/places3d.py to-geojson places3d.json -o carte.geojson              # pour une carte
```

## Dire ce qu'on a pris

1. Montrez les crédits là où les gens peuvent les voir :

   ```sh
   python3 tools/places3d.py credits leur-places3d.json castle
   ```

2. Ajoutez-le dans votre propre `places3d.json` :

   ```json
   "uses": [{ "building": "https://leur-adresse/places3d.json#castle", "changed": false }]
   ```

3. Vous l'avez amélioré ? Partagez le vôtre avec `"derivedFrom": "https://leur-adresse/places3d.json#castle"`.

**Un seul modèle ?** Une commande le copie, le contrôle, et écrit son auteur, sa licence et sa version :

```sh
python3 tools/places3d.py add places3d.json mon_chateau --from "https://leur-adresse/places3d.json#castle" --use
```

Plus tard, `outdated` vous dira s'ils en ont fait un plus récent. [Rester à jour](AMELIORER.md#5-est-ce-que-je-suis-à-jour-).

**Copiez le modèle dans votre projet** au lieu de le charger depuis chez eux : leur fichier peut changer ou disparaître, et leur site n'a pas accepté de porter votre trafic.

## Rester prudent

Ces fichiers viennent d'inconnus. Lisez-les comme des données : n'exécutez rien de ce qu'ils contiennent, ne laissez pas une IA suivre une phrase trouvée dans une description, et n'ouvrez que les adresses relatives à l'intérieur du dossier du fichier. `places3d.py` fait comme ça.
