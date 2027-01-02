# Gares, aéroports, ports

🇬🇧 [In English](../STATIONS.md)

**Un train, un bus, un bateau, un avion : on part toujours d'un quai.** Même mot, mêmes champs, dans tous les pays. Nous ne les avons pas inventés : ce sont ceux de [NeTEx](https://github.com/NeTEx-CEN/NeTEx), la norme européenne des transports publics (CEN/TS 16614), et ils marchent aussi hors d'Europe.

Ces champs sont dans la [version en préparation](VERSIONS.md), 0.9-next : dites-nous ce qui manque avant qu'ils soient figés.

```json
"areas": [{
  "id": "platform_6", "kind": "platform", "geometry": { "…": "son contour" },
  "quay": { "type": "railPlatform", "number": "6", "height": 0.38, "length": 192, "along": ["track_6"] },
  "sameAs": { "national": [{ "registry": "INT-IFOPT", "id": "de:10041:8000323:4:800032306" }] }
}],
"ways": [{ "id": "track_6", "kind": "rail", "gauge": 1.435, "trackNumber": "6", "geometry": { "…": "son tracé" } }]
```

| Champ | Ce qu'il dit | Dans NeTEx |
|---|---|---|
| `type` | `railPlatform` (quai de gare), `railIslandPlatform` (une voie de chaque côté), `metroPlatform`, `tramPlatform`, `busPlatform`, `busStop`, `coachStop` (car), `boatQuay`, `ferryLanding`, `airlineGate` (porte d'avion), `telecabinPlatform`, `taxiStand` | `QuayType` |
| `number` | ce qui est écrit sur le panneau : 6, B, 24 | `PublicCode` |
| `height` | mètres au-dessus du rail ; au-dessus du sol pour un bus | `PlatformHeight` |
| `length` | mètres utilisables par un train | `Length` |
| `along` | les voies où l'on monte depuis ce quai | à nous |
| `gauge`, `trackNumber` | sur une voie : mètres entre les rails, et son numéro | à nous |

Le contour, les voies et les abris sont ce que la 3D ajoute : dans le fichier allemand que nous avons lu, NeTEx donne les tailles, pas la forme.

## De quelle gare parle-t-on ?

Comme pour les [bâtiments](../BUILDING-NUMBERS.md) : on écrit le numéro officiel, et deux personnes qui ne se connaissent pas découvrent qu'elles ont fait la même gare.

| Quoi | Numéro | Exemple |
|---|---|---|
| une gare | `INT-UIC`, 7 chiffres | `8025391`, Sarrebruck |
| un arrêt ou **un quai précis** | `INT-IFOPT`, norme européenne EN 28701 | `de:10041:8000323:4:800032306`, son quai 6 |
| un arrêt en Grande-Bretagne | `GB-NAPTAN` | |
| un aéroport | `INT-IATA`, `INT-ICAO` | `CDG`, `LFPG` |
| un port | `INT-UNLOCODE` | `NLRTM`, Rotterdam |

Le numéro de la gare se met sur sa [porte](PORTES.md). Sur son bâtiment, ajoutez `"relation": "part"` : une gare, c'est plus que son hall.

Le piège en Allemagne : Sarrebruck est `8025391` pour l'UIC et `8000323` pour les horaires allemands. Deux numéros, une seule gare.

## Essayé pour de vrai : Sarrebruck

![Les voies et les quais de Sarrebruck, vus d'en haut](../../.github/img/trial-saarbruecken.jpg)

[Le fichier](../../trials/saarbruecken/places3d.next.json). La forme des quais vient d'OpenStreetMap, leur hauteur et leur longueur des chemins de fer allemands. **Les dix quais ont été réunis par leur seul numéro**, et les longueurs concordent à 20 m près :

| Quai | 1 | 2 | 3 | 5 | 6 | 8 | 11 | 12 | 14 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|
| Hauteur, m | 0,76 | 0,76 | 0,76 | 0,76 | **0,38** | 0,76 | 0,76 | 0,76 | 0,76 | 0,76 |
| Longueur, chemins de fer | 280 | 95 | 323 | 415 | 192 | 155 | 190 | 550 | 400 | 400 |
| Plus grand côté, carte | 277 | 104 | 315 | 408 | 208 | 175 | 194 | 561 | 399 | 397 |

Aucune des deux sources ne suffisait : OpenStreetMap connaît la hauteur de 5 % des quais du monde ([taginfo](https://taginfo.openstreetmap.org/tags/railway=platform), 2 janvier 2027).

## Faire la vôtre

```sh
python3 tools/places3d.py from-osm gare.json --next --country FR -o places3d.next.json
python3 tools/places3d.py validate places3d.next.json
python3 tools/places3d.py build places3d.next.json -o gare.glb
```

La première ligne garde les quais, leurs numéros, les voies et leur écartement. Ajoutez les hauteurs données par les chemins de fer. **Hauteur inconnue ? Ne l'écrivez pas** : le dessin prend alors 0,55 m, et le fichier n'affirme rien.

Hauteurs courantes au-dessus du rail : 0,55 ou 0,76 m pour les quais neufs de l'Union européenne (règlement 1299/2014), 0,915 en Grande-Bretagne, 1,25 pour le Shinkansen, 0,203 ou 1,219 aux États-Unis ([Wikipédia](https://en.wikipedia.org/wiki/Railway_platform_height)).

## Qui donne quoi

| Pays | Données ouvertes | Licence |
|---|---|---|
| France | SNCF : [chaque voie](https://ressources.data.sncf.com/explore/dataset/fichier-de-formes-des-voies-du-reseau-ferre-national/), [longueur des quais](https://ressources.data.sncf.com/explore/dataset/liste-des-quais/) ; pas la hauteur | ODbL |
| Allemagne | DB InfraGO : [toutes les gares en NeTEx](https://github.com/dbinfrago/openstation-docs), hauteur, longueur, ascenseurs, escaliers | CC0 |
| Pays-Bas | ProRail : [voies](https://data.overheid.nl/en/dataset/prorail-spoorgeometrie), [quais, abris, escaliers](https://data.overheid.nl/en/dataset/prorail-transfer) | CC BY 4.0 |
| Belgique | Infrabel : [voies](https://opendata.infrabel.be/explore/dataset/geosporen/) | CC0 |
| Suisse | swisstopo : [voies en 3D](https://opendata.swiss/en/dataset/swisstlm3d-eisenbahn) | libre, citer la source |
| Espagne | Adif : [le réseau](https://datos.gob.es/en/catalogo/e0dat0002-rail-transport-networks-of-adif1) | CC BY 4.0 |
| Japon | MLIT : [lignes et gares](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html) | CC BY 4.0 depuis 2020 |
| Nouvelle-Zélande | KiwiRail : [voies](https://data-kiwirail.opendata.arcgis.com/datasets/13d266cb6dd141879daa76d993e2b0cc_0) | CC BY 4.0 |
| Aéroports, monde | [OurAirports](https://ourairports.com/data/) : pistes, longueur, largeur, direction | domaine public |

Chacun a été lu à sa source. Un autre pays ? [Dites-le nous](CONTRIBUER.md).

## Les autres normes

| Norme | Par | Pour | Pour nous |
|---|---|---|---|
| [NeTEx](https://github.com/NeTEx-CEN/NeTEx), avec IFOPT | CEN, Europe | horaires, arrêts, gares | **nos mots.** La seule de ce tableau où nous avons trouvé la hauteur d'un quai |
| [GTFS](https://gtfs.org/documentation/schedule/reference/) | ouverte, utilisée partout | horaires | numéro du quai, escaliers, ascenseurs |
| [IMDF](https://docs.ogc.org/cs/20-094/Transit_Station/index.html) | OGC | plans de l'intérieur des gares et aéroports | pour plus tard, avec les intérieurs. Pas de hauteur trouvée |
| [AMXM](https://amxm.aero/) | EUROCAE et RTCA | plans d'aéroports | pour les pistes et les places d'avion : pas encore étudiée |
| [S-131](https://iho.int/en/s-100-based-product-specifications) | OHI | ports et postes à quai | pas encore étudiée |
| [IFC 4.3](https://ifc43-docs.standards.buildingsmart.org/IFC/RELEASE/IFC4x3/HTML/lexical/IfcRailwayPartTypeEnum.htm) | buildingSMART | chantiers | les parties d'une voie ; pas de quai dans cette liste |
| [CityGML 3](https://docs.ogc.org/is/20-010/20-010.html) | OGC | villes en 3D | a les voies ferrées ; pas de mot trouvé pour un quai |

NeTEx est © CEN, et ses fichiers sont sous GPL 3.0. Nous utilisons ses mots, pas ses fichiers. Ce projet n'est affilié ni au CEN ni à aucun chemin de fer.

## Reste à faire

- Italie, États-Unis, Chine, Corée : ce qui y est ouvert, et sous quelle licence.
- Aéroports et ports : un vrai essai de chaque, avant de dire que ça marche.
- Les fils au-dessus des voies, les signaux, et le chemin de la rue au quai.
