# Les règles des routes

🇬🇧 [In English](../ROADS.md)

Où est la route, quelle est sa taille, de quel côté on roule, où l'on s'arrête, à quelle vitesse. Les mêmes règles servent à une carte, à un monde en 3D et à un jeu vidéo.

| Paris : à droite | Londres : à gauche |
|---|---|
| ![L'avenue des Champs-Élysées vue d'une voiture](../../.github/img/street-paris.jpg) | ![Whitehall vu d'une voiture](../../.github/img/street-london.jpg) |

*Les deux images sortent du même programme. Seul le pays change dans le fichier : `"country": "FR"` et `"country": "GB"`.*

1. [Où est la route](#1-où-est-la-route)
2. [Grande route ou petite route](#2-grande-route-ou-petite-route)
3. [Largeur et voies](#3-largeur-et-voies)
4. [À gauche ou à droite](#4-à-gauche-ou-à-droite)
5. [Les ronds-points](#5-les-ronds-points)
6. [Stops, feux, passages piétons](#6-stops-feux-passages-piétons)
7. [Tourner est interdit](#7-tourner-est-interdit)
8. [La vitesse](#8-la-vitesse)
9. [Qui passe en premier](#9-qui-passe-en-premier)
10. [Ce que personne ne sait](#10-ce-que-personne-ne-sait)
11. [Dans un jeu](#11-dans-un-jeu)

![Un petit réseau de routes avec tout dessus](../../examples/7-every-field/plan.fr.svg)

*Un hameau inventé qui montre chaque règle une fois : deux voies, un stop, un feu, un passage piéton, un petit rond-point, une ligne de tram à traverser.*

## 1. Où est la route

- La ligne d'une route est **le milieu de la chaussée**, entre les deux bordures. Les trottoirs sont à part.
- **Deux routes qui se croisent ont un point en commun.** Un pont au-dessus d'une route n'en a aucun : il porte `"layer": 1`.
- Sur une route à sens unique, les points suivent la circulation.
- Une grande avenue avec un terre-plein central, ce sont deux routes, une par sens.

## 2. Grande route ou petite route

Un seul mot, `class`, de la plus grande à la plus petite. Il parle du rôle de la route, pas de sa largeur.

<!-- classes:fr -->
| | `class` | | OpenStreetMap | Voies par sens | Largeur d'une voie |
|---|---|---|---|---|---|
| 1 | `motorway` | Autoroute | `motorway` | 2 | 3,5 m |
| 2 | `express` | Voie rapide | `trunk` | 1 | 3,5 m |
| 3 | `main` | Grande route | `primary` | 1 | 3,25 m |
| 4 | `secondary` | Route secondaire | `secondary` | 1 | 3,25 m |
| 5 | `collector` | Petite route | `tertiary` | 1 | 3 m |
| 6 | `local` | Rue de quartier | `unclassified`, `residential`, `road` | 1 | 3 m |
| 7 | `shared` | Zone de rencontre | `living_street` | 1 | 2,75 m |
| 8 | `service` | Voie de service | `service` | 1 | 2,75 m |
| 9 | `track` | Chemin carrossable | `track` | 1 | 1,5 m |
<!-- /classes -->

Une route peut ne pas avoir de classe : `kind` suffit alors pour en déduire une (une `street` est une rue de quartier).

## 3. Largeur et voies

- `width` va **de bordure à bordure**, sans les trottoirs. Les trottoirs ont leur propre largeur dans `sidewalk`.
- `lanes` compte les deux sens ensemble. `lanesForward` et `lanesBackward` disent comment elles se partagent, « forward » étant l'ordre des points.
- `laneWidth` quand on la connaît.
- `laneMarkings: false` quand aucune ligne n'est peinte entre les voies, comme sur l'anneau de l'Étoile. Les voies existent toujours pour les voitures, mais rien n'est dessiné au sol. Les allées privées, les chemins et les allées de parking n'ont pas de ligne au milieu, sauf si vous écrivez `true`.

**Un fait passe avant une supposition.** La largeur d'une route se calcule dans cet ordre :

1. la `width` du fichier ;
2. le **contour de la chaussée**, une zone de type `road` (`area:highway` dans OpenStreetMap). Il donne aussi le vrai milieu : la ligne d'une route dit où elle passe, pas toujours où est son milieu ;
3. le nombre de voies multiplié par la largeur habituelle ;
4. la route habituelle de cette classe.

Dans les deux derniers cas, la largeur est supposée : un arbre, un lampadaire, un banc, une statue ou une fontaine qui se trouve dedans repousse donc le bord, d'un quart de la largeur au plus. Si ça ne suffit pas, `validate` dit ce qui se trouve là où roulent les voitures.

`roads.json` dit d'où vient chaque valeur : `widthFrom` vaut `file` (fichier), `outline` (contour), `beside` (bord repoussé), `lanes` (voies) ou `default` (habituelle).

> **Un exemple, l'Étoile.** La carte disait douze voies, sans largeur : 12 × 3,25 = 39 m, dessinés autour d'une ligne qui n'est pas au milieu. La route recouvrait 47 arbres. Le contour de la chaussée dit 27,4 m, et [la Ville de Paris](https://cdn.paris.fr/paris/2023/12/12/apcq-11-23-triangle-d-or-brFp.pdf) dit que l'anneau est passé de douze voies à huit début 2024 : 27,4 ÷ 8 = 3,4 m chacune. Les deux concordent, et aucun arbre n'est sur la route.

## 4. À gauche ou à droite

Le pays décide. On écrit `"country"` une seule fois, sur le lieu : 70 pays et territoires roulent à gauche, les autres à droite. [La liste](PAYS.md).

Les voies se comptent **depuis le trottoir** : la voie 1 est la plus lente, à droite en France, à gauche en Grande-Bretagne. Tout le reste en découle : où sont les feux, où est peinte la ligne d'arrêt, dans quel sens tourne un rond-point.

Une exception, ou un lieu sans pays ? `"traffic": { "side": "left" }`.

## 5. Les ronds-points

| On roule à | Les ronds-points tournent |
|---|---|
| droite | dans le sens inverse des aiguilles d'une montre, vus de dessus |
| gauche | dans le sens des aiguilles d'une montre |

Deux choses se ressemblent et ne fonctionnent pas pareil :

- `"ring": "roundabout"` : **celui qui est sur l'anneau passe en premier**, celui qui arrive cède le passage.
- `"ring": "circle"` : un anneau sans cette règle. Place de l'Étoile, à Paris, l'anneau laisse passer ceux qui arrivent de la droite.

Les points d'un anneau suivent la circulation. Le contrôle prévient quand un anneau tourne dans le mauvais sens pour son pays.

## 6. Stops, feux, passages piétons

Ce sont des points **de la route**, dans ses `controls`, jamais des objets posés quelque part à côté.

```json
"controls": [
  { "kind": "stop", "anchor": { "lat": 39.9998244, "lon": -29.9999532 }, "direction": "backward" },
  { "kind": "crossing", "anchor": { "lat": 39.9998649, "lon": -29.9998595 } }
]
```

- `kind` : `stop`, `give_way` (cédez le passage), `traffic_light` (feu), `crossing` (passage piéton), `speed_bump` (ralentisseur), `level_crossing` (passage à niveau).
- `anchor` : là où le conducteur s'arrête, sur la ligne de la route.
- `direction` : pour qui. `forward` suit l'ordre des points, `backward` va contre.

Une carte sait souvent qu'il y a un stop sans dire pour qui. L'outil prend le sens du carrefour le plus proche, et écrit `"inferred": true`.

## 7. Tourner est interdit

```json
"traffic": { "restrictions": [{ "kind": "no_left_turn", "from": "main_street", "via": { "lat": 39.9998649, "lon": -29.9999532 }, "to": "church_lane" }] }
```

`no_…` interdit une direction. `only_…` n'en laisse qu'une.

## 8. La vitesse

La première réponse trouvée est la bonne :

1. **Le panneau** : `maxspeed`, avec `"maxspeedFrom": "sign"`.
2. **La règle du pays** pour cette classe de route, en ville ou hors agglomération : `"traffic": { "builtUp": true }`. [Le tableau](PAYS.md).
3. **Rien.** La vitesse reste vide.

`maxspeed` est **toujours en km/h** dans le fichier, même à Londres : 20 mph s'écrit 32.19, 30 mph 48.28. Les gens, eux, lisent ce qui est sur leurs panneaux : `20 mph`.

## 9. Qui passe en premier

Un conducteur qui arrive à un carrefour se demande, dans cet ordre :

1. Un feu ? Il décide.
2. Un stop ? On s'arrête complètement, puis on cède le passage. Un cédez-le-passage ? On cède.
3. Un rond-point ? Celui qui est sur l'anneau passe en premier.
4. Rien ? La règle du pays : celui qui vient de la droite presque partout, personne en particulier en Grande-Bretagne, le premier arrivé aux États-Unis.

Et toujours : on n'entre pas dans un carrefour dont on ne peut pas sortir.

## 10. Ce que personne ne sait

La largeur des voies, la ligne exacte où l'on s'arrête et beaucoup de limites de vitesse ne sont sur aucune carte libre. La règle est la même que pour un bâtiment : **ne jamais écrire une supposition comme un fait.**

| Dans les résultats | Ce que ça veut dire |
|---|---|
| `"lanesFrom": "file"` | le nombre de voies est dans le fichier |
| `"lanesFrom": "default"`, ou `≈` et `?` dans un tableau | le nombre habituel pour cette classe de route |
| `"speedFrom": "default"`, ou `*` | la règle du pays, aucun panneau connu |
| `"inferred": true` | déduit du carrefour |

C'est assez pour un jeu ou un dessin. **Pas pour conduire une vraie voiture, ni pour construire une route.**

## 11. Dans un jeu

Une commande transforme les routes en voies, en mètres :

```sh
python3 tools/places3d.py from-osm carte.json --download --bbox 48.8716,2.2917,48.8760,2.2984 --country FR --built-up yes --name "Place de l'Étoile" --repository https://github.com/vous/votre-jeu -o places3d.json
python3 tools/places3d.py roads places3d.json -o roads.json
python3 tools/places3d.py build places3d.json --cars -o monde.glb      # le monde, avec des voitures immobiles pour voir
```

`roads.json` contient trois listes. Deux sont déjà prêtes : [Paris](../../examples/9-paris-etoile/roads.json), [Londres](../../examples/10-london-trafalgar/roads.json).

| Liste | Ce qu'il y a dedans |
|---|---|
| `roads` | chaque morceau entre deux carrefours : classe, `rank` de 1 (autoroute) à 9 (chemin), largeur, vitesse |
| `lanes` | chaque voie : sa ligne **dans le sens où l'on roule**, ses `stops` avec leur distance, et `next` : les voies où l'on peut continuer, avec le virage et la courbe |
| `junctions` | où est le carrefour, et sa règle `rule` : `lights`, `signs`, `roundabout`, `circle` ou `unsigned` |

**Une voiture qui roule seule :** suivre `line`, ralentir avant chacun des `stops`, choisir un des `next`, suivre sa `curve`, recommencer. C'est tout. [traffic.js](../../loaders/three/traffic.js) le fait en un seul fichier, pour n'importe quel jeu en JavaScript : voies, distance avec la voiture de devant, feux, stops, priorités.

```js
import { Traffic } from './traffic.js';
const traffic = new Traffic(await (await fetch('roads.json')).json(), { cars: 80 });
// à chaque image
traffic.step(secondes);
for (const car of traffic.cars) { mesh.position.set(car.x, 0, car.z); mesh.rotation.y = -car.heading * Math.PI / 180; }
```

![La circulation place de l'Étoile, vue de dessus](../../examples/9-paris-etoile/traffic.svg)

*Un plan animé fait avec lui, par [traffic_picture.mjs](../../tools/traffic_picture.mjs). Les traits en travers de la route sont les feux.*

Qu'est-ce que ça vaut ? Cinq fois dix minutes avec 120 voitures place de l'Étoile et 80 à Trafalgar Square : personne n'est resté bloqué, et l'attente la plus longue a été de 34 secondes à Paris, 97 à Londres. Dans les tests, aucune voiture ne grille un feu rouge ni un stop. Des voitures se frôlent encore de temps en temps, dans moins d'un contrôle sur mille. La durée des feux est inventée : aucune carte ne la donne. Il ne double pas, ne choisit pas sa file à l'avance et ne connaît pas les piétons.

**Autres moteurs** : le même fichier. Les positions sont `[est, sud]` : pour Unity et Unreal, voir [les axes](../../loaders/README.md#the-axes).

**Pour l'aspect** : les lignes peintes dépendent du pays. Celle du milieu est jaune aux États-Unis, blanche en Europe, et les traits n'ont pas la même longueur. `roads.json` donne celles de votre pays dans `lines` ; le tableau est dans [pays](PAYS.md#les-lignes-au-sol), avec le texte officiel de chacun. La ligne d'arrêt traverse les voies qu'elle concerne, les feux sont côté trottoir. `build` dessine déjà tout ça.

Dans la [version de travail](VERSIONS.md), une route peut aussi dire ce qui est vraiment peint : `centerLine` au milieu, `kerbLine` le long du trottoir.

## Sources

Le côté de la route, les unités et les limites : [pays](PAYS.md#sources). Les routes des exemples : © [contributeurs OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0.
