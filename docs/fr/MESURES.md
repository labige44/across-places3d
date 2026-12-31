# Tailles et distances

🇬🇧 [In English](../MEASURES.md)

Un plan sans mesures est un dessin. Chaque plan d'Across Places 3D dit quelle taille font les choses : en mètres pour nous, en pieds pour ceux qui pensent en pieds. C'est un état des lieux.

![La place de l'Étoile, avec ses mesures](../../examples/9-paris-etoile/plan.fr.svg)

## Un seul fichier, deux façons de le lire

- **Dans le fichier, toujours des mètres et des km/h.** Un seul nombre, aucun doute, quel que soit le pays.
- **Pour les gens, leurs propres unités.** L'outil convertit au moment d'écrire.

| | `--lang fr` | `--lang en` | Choisir soi-même |
|---|---|---|---|
| Longueurs | mètres : `49 m` | pieds, puis mètres : `162 ft (49 m)` | `--units metric`, `imperial` ou `both` |
| Grandes distances | km | miles et km | |
| Surfaces | m² ou ha | pieds carrés ou acres, puis m² ou ha | |
| Limites de vitesse | comme sur les panneaux du pays | comme sur les panneaux du pays | |

Arrondi : un chiffre après la virgule sous 20 m, aucun au-dessus. Un nombre plus précis prétendrait en savoir plus que la carte.

| Pour convertir | |
|---|---|
| 1 pied (ft) | 0,3048 m, exactement |
| 1 mile (mi) | 1,609344 km, exactement |
| 1 m | 3,281 pieds |
| 1 km | 0,6214 mile |
| 1 acre | 0,4047 ha |
| 20, 30, 40, 50, 60, 70 mph | 32, 48, 64, 80, 97, 113 km/h |

## Ce qu'un plan doit montrer

1. Son nom, et d'où viennent les données.
2. **Sa largeur et sa profondeur totales**, sur deux côtés du dessin.
3. Une échelle et le nord.
4. La taille de chaque bâtiment qui a un nom, longueur × largeur, et sa hauteur `h` si on la connaît.
5. La largeur de chaque route qui a un nom, de bordure à bordure.
6. **« Tracé d'après la carte, non mesuré sur place »**, sauf si quelqu'un a vraiment mesuré.

```sh
python3 tools/places3d.py draw places3d.json --lang fr -o plan.fr.svg       # en mètres, en français
python3 tools/places3d.py draw places3d.json -o plan.svg                    # en pieds et en mètres, en anglais
```

## L'état des lieux

La même chose en tableaux, à lire ou à imprimer : routes, ronds-points, feux, bâtiments, sols et pièces.

```sh
python3 tools/places3d.py measure places3d.json --lang fr -o mesures.md
```

Voir [la place de l'Étoile](../../examples/9-paris-etoile/measures.fr.md) et [Trafalgar Square](../../examples/10-london-trafalgar/measures.fr.md).

**Comment une taille est prise** : la longueur et la largeur de la plus petite boîte qui contient le contour, tournée au mieux. La surface est celle du contour lui-même, pas de la boîte.

## Les plans d'intérieur

- **Les murs sont droits sur la page** : le plan tourne jusqu'à ce que ses plus longs murs soient d'aplomb, et la flèche montre où est passé le nord. `--north-up` garde le nord en haut.
- Chaque pièce a son nom, sa longueur × largeur et sa surface.
- Les portes sont en orange, les fenêtres en bleu, les entrées en rose.

![Le rez-de-chaussée du château de Chenonceau](../../examples/5-interior/level-l0.fr.svg)

**D'où sort ce plan ?** D'[OpenStreetMap](https://www.openstreetmap.org/way/694211490). Des bénévoles y ont dessiné le château pièce par pièce, d'après leur visite. Ce n'est pas un plan d'architecte et personne n'a sorti de mètre : les murs sont un peu de travers et certaines pièces n'ont pas de nom. La galerie montre ce que ça vaut : 64 × 8,1 m sur ce plan, 60 × 6 m d'après [Wikipédia](https://fr.wikipedia.org/wiki/Ch%C3%A2teau_de_Chenonceau). Il montre ce que le format sait contenir, pas ce que le château est exactement.

## Vraiment mesuré ?

On l'écrit, et la note sous le plan disparaît :

```json
"measured": ["outline", "height", "interior"]
```

Seulement pour un relevé, un scan ou un document officiel. La [spécification](../SPEC.md#7-buildings) donne la liste complète.
