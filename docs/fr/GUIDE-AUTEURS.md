# Guide des auteurs

🇬🇧 [In English](../GUIDE-AUTHORS.md)

Vous avez refait un vrai lieu en 3D et vous voulez que d'autres le trouvent, le réutilisent et vous citent. Commencez par [démarrer](DEMARRER.md).

## Qu'est-ce que j'y gagne ?

- Votre projet a son point sur la carte d'Across Places 3D, avec votre lien.
- Ceux qui reprennent votre bâtiment gardent votre nom : le crédit est dans le fichier.
- Vous pouvez prendre ce que d'autres ont fait à côté de chez vous, au lieu de le modéliser.

Vous gardez tous vos droits, et vous décidez bâtiment par bâtiment de ce qui est partagé.

## Choisir une licence

| Vous voulez | Écrivez |
|---|---|
| Être cité, et rien d'autre | `CC-BY-4.0` |
| Laisser tout faire | `CC0-1.0` |
| Que les améliorations restent ouvertes | `CC-BY-SA-4.0` |
| Aucun usage commercial | `CC-BY-NC-4.0` : beaucoup de projets ne pourront pas l'utiliser |
| Montrer, sans partager | pas de `model` : le bâtiment est dans la liste, pas offert |

**Vous avez utilisé les données de quelqu'un ?** Leur licence décide avec vous. Des contours ou des hauteurs pris dans OpenStreetMap sont sous `ODbL-1.0`, avec « OpenStreetMap contributors » dans les crédits. Un modèle acheté ou téléchargé ne se partage que si sa licence le permet. Ce qui est décalqué de Google Maps, Google Earth ou Street View ne peut pas être partagé ici.

**Plusieurs sources ?** Écrivez-les toutes : `CC-BY-4.0 AND ODbL-1.0`, et citez chacune dans `credits`, avec sa propre licence.

**Et l'architecte ?** Votre licence couvre votre fichier 3D. L'aspect d'un bâtiment récent, ou d'une statue, peut appartenir à la personne qui l'a dessiné. Dites ce que vous savez :

```json
"design": { "by": [{ "name": "Paul Abadie", "died": 1884 }], "rights": "unknown", "note": "D'autres l'ont terminé : personne n'a regardé leurs droits." }
```

`free` libre, `protected` protégé, `unknown` on ne sait pas. Ce qu'on peut montrer dépend du pays : [Wikimedia Commons tient une liste](https://commons.wikimedia.org/wiki/Commons:Freedom_of_panorama). Ce n'est pas un avis juridique ; dans le doute, demandez.

## Exporter un bâtiment

1. Seul, sans le sol ni les voisins.
2. Le centre du bâtiment à zéro, y = 0 au sol.
3. Le nord vers -Z. Dans Blender, le nord est +Y : l'export glTF avec « +Y Up » fait le reste.
4. En mètres, échelle et rotation appliquées.
5. En `.glb`, images incluses.
6. Des murs qui descendent de 2 à 6 m sous zéro, pour tenir sur [une pente](PENTES.md#5-exporter-un-bâtiment-pour-une-pente).

Donnez ensuite son `anchor` : le point sur Terre où se trouve le zéro du fichier. Prenez-le sur la carte, avec sept décimales.

### Mes fichiers ne suivent pas les règles

N'exportez pas tout à nouveau : dites comment les corriger. [L'exemple 3](../../examples/3-shared-models/places3d.json) le fait pour sept bâtiments de Barcelone.

- Tout est en centimètres : `"adjust": { "scale": 0.01 }`
- Le bâtiment est tourné : `"adjust": { "heading": 45 }` le tourne de 45° dans le sens des aiguilles d'une montre, vu de dessus
- Il flotte 3 m trop haut : `"adjust": { "offset": [0, -3, 0] }`
- Tous vos bâtiments sont dans un seul fichier : `"node": "TownHall"` en prend un, là où ses parents le placent
- Vos fichiers gardent le zéro de toute la scène : `"origin": "place"`, et donnez `origin` au lieu

## J'ai toute une ville, sans modèle pour chaque bâtiment

Des contours et des hauteurs suffisent. Si vous les avez en GeoJSON :

```sh
python3 tools/places3d.py from-geojson batiments.geojson --name "Ma ville" --height hauteur --floors etages --title nom --license "CC-BY-4.0 AND ODbL-1.0" --credit "Ville d'Exemple, OpenStreetMap contributors" -o places3d.json
```

`--height`, `--floors` et `--title` sont les noms des colonnes de votre fichier.

## Dire quel bâtiment c'est

Deux projets doivent pouvoir découvrir qu'ils ont fait le même. Donnez au moins un numéro public :

- **OpenStreetMap** : sur [openstreetmap.org](https://www.openstreetmap.org), « Interroger les objets » sur le bâtiment : `"osm": "way/123456"`
- **Wikidata**, pour un bâtiment connu : `"wikidata": "Q48435"`
- **Un numéro national** : en France, l'identifiant RNB. 20 registres sont [dans la liste](../../sources/registers.csv)

## Décrire plus qu'un fichier

Un fichier 3D montre une porte. Il ne dit pas que c'est une porte. Décrire, c'est ce qui permet à un autre monde de l'ouvrir, à une voiture de s'arrêter au stop, ou à un programme de dessiner un plan.

**Dehors, en premier** : `ways`, `areas`, `objects`. Partez d'OpenStreetMap avec `from-osm`, puis corrigez. [Dans quel ordre](MONDE-EXTERIEUR.md), [les routes](ROUTES.md).

**Dedans, si on peut entrer** : niveau par niveau, sur un plan avec le nord en haut, en mètres depuis l'ancre.

1. Les niveaux : `index` et `y`.
2. Les pièces : faites le tour des murs par l'intérieur et notez `[x, z]`.
3. Les portes, avec les deux pièces que chacune relie.
4. Les escaliers, avec tous les niveaux qu'ils desservent.
5. Les meubles : décrivez une chaise, répétez-la avec `repeat`.

Dessinez au fur et à mesure : une erreur se voit tout de suite.

```sh
python3 tools/places3d.py draw places3d.json --lang fr -o plan.svg
python3 tools/places3d.py draw places3d.json --level ground --lang fr -o rez-de-chaussee.svg
```

**Quel mot ?** Demandez, en français ou en anglais :

```sh
python3 tools/places3d.py words fauteuil
```

**Et si je ne connais pas une taille ?** Ne l'écrivez pas, ou écrivez votre estimation avec `"basis": "estimated"`. Une estimation est utile ; une estimation qui a l'air mesurée ne l'est pas.

**Vous avez inventé les fenêtres ou les couleurs ?** Aucun problème, si vous le dites : `"measured": ["outline", "height"], "illustrated": ["windows", "colors"]`.

## Avant de publier

- [ ] `validate` ne trouve aucune erreur, et vous avez lu ses avertissements
- [ ] Chaque modèle a sa licence et ses crédits, et chaque source a sa propre licence
- [ ] Le plan ressemble au vrai lieu, et ses mesures sont crédibles
- [ ] La rue est juste à hauteur d'yeux, à côté d'une photo
- [ ] Aucun logement privé, aucune personne, aucune adresse e-mail
- [ ] Les adresses marchent encore une fois le fichier en ligne

## Le garder en vie

Ne changez pas un `id` : d'autres s'en servent. **Un modèle plus beau est une nouvelle version, pas un autre fichier sous le même nom** : `add` le contrôle, le numérote et garde l'ancien, et ceux qui ont pris le vôtre voient qu'il y a du nouveau. [Comment faire](AMELIORER.md). Pour un contrôle automatique à chaque changement, copiez [l'action GitHub](../GUIDE-AUTHORS.md#check-it-by-itself).
