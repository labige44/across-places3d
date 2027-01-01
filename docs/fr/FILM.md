# Préparer un plan de film ou de vidéo (blocking)

🇬🇧 [In English](../FILM.md)

**Le blocking**, c'est placer la caméra, les gens et les voitures avant de faire les vraies images. En gris, sans détail : on regarde le mouvement, pas la beauté. Ici la rue est la vraie, à sa vraie taille : le plan qu'on choisit peut donc se tourner sur place.

![À gauche le plan en gris, avec une voiture orange. À droite le même en couleur : une voiture remonte les Champs-Élysées vers l'Arc de triomphe](../../.github/img/film-blocking.webp)

*Champs-Élysées, Paris, à partir d'[un seul fichier](../../examples/9-paris-etoile/places3d.json). La voiture suit une vraie voie, à 47 km/h. Carte © contributeurs OpenStreetMap, ODbL 1.0.*

## Refaire celui-ci

Il faut Python et [Godot 4](https://godotengine.org), tous deux gratuits. Aucun autre programme.

**1. Le lieu dans un seul fichier 3D, et ses voies :**

```sh
python3 tools/places3d.py assemble examples/9-paris-etoile/places3d.json --ground -o paris.glb
python3 tools/places3d.py roads examples/9-paris-etoile/places3d.json -o roads.json
```

**2. Un projet Godot vide.** Un dossier `shot` avec un seul fichier, `project.godot`, qui donne la taille de la vidéo :

```ini
config_version=5

[display]
window/size/viewport_width=1280
window/size/viewport_height=720
```

**3. Filmer**, avec [film.gd](../../loaders/godot/film.gd). Il écrit la vidéo tout seul :

```sh
godot --path shot --write-movie grey.avi --fixed-fps 24 -s "$PWD/loaders/godot/film.gd" -- \
  world="$PWD/paris.glb" car="$PWD/examples/11-trees-and-cars/models/car_red-v2.glb" roads="$PWD/roads.json" \
  lanes=avenue_des_champs_elysees_2.1b3,avenue_des_champs_elysees.1b3,avenue_des_champs_elysees_4.1b3 \
  start=56 seconds=6.5 speed=47 look=grey
```

Écrivez `look=colour` pour la version en couleur. La vidéo est dans le dossier `shot`.

## Changer le plan

| Vous voulez | Changez |
|---|---|
| une autre caméra | `FIRST` et `LAST`, en haut du fichier : mètres à droite de la voiture, au-dessus du sol, derrière elle |
| un autre objectif | `LENS` : un petit angle rapproche, un grand montre plus large |
| une autre rue | `lanes` : les noms sont dans `roads.json`, et `next` dit laquelle vient après |
| un vélo, un coureur | `car=` accepte tout `.glb` dont l'avant regarde le sud, et `speed` est en km/h |
| un autre lieu | [partir de la carte](DEMARRER.md) : n'importe quelle rue du monde |

Vous préférez Blender ? Ouvrez-y `paris.glb` : une unité vaut un mètre, donc la même caméra et le même objectif y cadrent la même image que sur place.

## Avant de le montrer

- **Gardez les crédits.** `assemble` les affiche. Mettez-les à la fin de la vidéo.
- **Le gris veut dire « pas fini ».** Un bâtiment dont on ne connaît pas la hauteur prend la hauteur moyenne autour de lui : `build` les nomme. Vérifiez ceux que la caméra voit.
- **Avec une IA.** Certains outils vidéo prennent une vidéo grise comme guide du mouvement. Nous ne l'avons pas essayé : [dites-nous](https://github.com/labige44/across-places3d/issues) ce que ça donne.
