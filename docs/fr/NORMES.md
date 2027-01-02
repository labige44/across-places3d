# Les autres normes, et ce qu'on leur prend

🇬🇧 [In English](../STANDARDS.md)

**Une grande partie de ce qu'on décrit a déjà des mots ailleurs.** Cette page garde la liste, par organisme, pour ne pas réinventer ce qui existe. On les a lues à leur source les 1er et 2 janvier 2027 ; quand on n'en a lu qu'une partie, c'est écrit. « Pas trouvé » veut dire qu'on ne l'a pas trouvé, pas que ça n'existe pas.

## En bref

| Sujet | Déjà décrit par | Donc on |
|---|---|---|
| Bâtiments, toits, hauteurs | CityGML, CityJSON, INSPIRE, OpenStreetMap, Overture | garde les mots d'OpenStreetMap, ceux de la plupart des cartes libres |
| [**Intérieur**](#dans-un-bâtiment--la-même-chose-en-six-langues) : étages, pièces, portes, escaliers | IMDF, IndoorGML, CityGML, IFC, OpenStreetMap | prend les mots d'IMDF, le mieux adapté aux lieux publics, et ajoute les hauteurs qu'il n'a pas |
| Routes, voies, lignes au sol, priorités | OpenDRIVE, Lanelet2, OpenStreetMap | garde notre fichier court, et vérifie qu'il n'oublie rien d'important |
| Gares, quais | NeTEx, GTFS | [a déjà pris les mots de NeTEx](GARES.md) |
| Aéroports, ports | AMXM, X-Plane, S-131 | les prendra au premier essai réel |
| Une ville entière en 3D, en morceaux | 3D Tiles | fait déjà le lien, dans `tiles` |
| Le fichier 3D lui-même | glTF, OpenUSD | utilise déjà glTF (`.glb`) |

**Ce qu'on n'a trouvé dans aucune**, et qui est la raison de notre fichier : l'auteur et la licence de chaque modèle, plusieurs versions du même bâtiment faites par des gens différents, et ce qui est mesuré ou deviné. Le tout dans un seul fichier court, qu'on peut écrire à la main.

## OGC, l'organisation mondiale des cartes

| Norme | Licence | Ce qu'elle couvre | Pour nous |
|---|---|---|---|
| [CityGML 3.0](https://docs.ogc.org/is/20-010/20-010.html), 2021 | libre d'usage | une ville entière : bâtiments, pièces, étages, meubles, routes jusqu'à la voie, rails, arbres, ponts, et son histoire. Quatre niveaux de détail, dehors et dedans : LOD0 à LOD3 | la plus complète. De gros fichiers, faits pour les villes et les logiciels |
| [CityJSON 2.0](https://github.com/cityjson/specs), 2026 | texte en CC0 | l'essentiel de CityGML en JSON | la première à **savoir lire** : des villes entières sont données comme ça |
| [3D Tiles 1.1](https://docs.ogc.org/cs/22-025r4/22-025r4.html), 2023, de Cesium | gratuite | une très grande scène 3D, coupée en morceaux | `tiles` |
| [IMDF 1.0](https://docs.ogc.org/cs/20-094/index.html), 2021, d'Apple | gratuite ; Apple a sa propre page de conditions, plus stricte, à lire avant d'utiliser les fichiers | le plan de l'intérieur d'un aéroport, d'une gare, d'un centre commercial : étages, pièces, portes, ascenseurs, boutiques | **nos mots pour l'intérieur.** Aucune hauteur dedans |
| [IndoorGML 2.0](https://docs.ogc.org/is/22-045r5/22-045r5.html), 2025 | libre d'usage | trouver son chemin à l'intérieur : quelle pièce mène à quelle autre | pour guider les gens. On n'a lu que son introduction |

## CEN, ISO et Union européenne

| Norme | Licence | Ce qu'elle couvre | Pour nous |
|---|---|---|---|
| [NeTEx](https://github.com/NeTEx-CEN/NeTEx), avec IFOPT (EN 28701) | fichiers en GPL 3.0 | arrêts, gares, quais, horaires | nos mots pour les [gares](GARES.md). La seule où on a trouvé la hauteur d'un quai |
| [INSPIRE, bâtiments](https://inspire-mif.github.io/technical-guidelines/data/bu/dataspecification_bu.html) et [transports](https://inspire-mif.github.io/technical-guidelines/data/tn/dataspecification_tn.html), 2024 | CC BY 4.0 | ce que les services publics doivent partager : bâtiments, routes, rails, pistes, ports | où chercher en premier les données officielles en Europe |

## buildingSMART, pour les chantiers

| Norme | Licence | Ce qu'elle couvre | Pour nous |
|---|---|---|---|
| [IFC 4.3](https://ifc43-docs.standards.buildingsmart.org/) | CC BY-ND 4.0 | tout ce qu'il faut pour construire : pièces, portes, fenêtres, escaliers, tuyaux, et depuis la 4.3 routes et rails | quand un architecte donne un fichier : en faire un `.glb`, et mettre le lien de l'original dans `downloads` |

## OpenStreetMap et Overture

| Norme | Licence | Ce qu'elle couvre | Pour nous |
|---|---|---|---|
| [Simple 3D Buildings](https://wiki.openstreetmap.org/wiki/Simple_3D_Buildings) | données en ODbL | morceaux d'un bâtiment, hauteur, forme et couleur du toit | lu par `from-osm` |
| [Simple Indoor Tagging](https://wiki.openstreetmap.org/wiki/Simple_Indoor_Tagging) | données en ODbL | étages, pièces, couloirs, murs, portes, ascenseurs | lu par `from-osm` |
| [Voies de circulation](https://wiki.openstreetmap.org/wiki/Key:lanes) | données en ODbL | nombre de voies, largeur, flèches, vitesse | lu par `from-osm` |
| [Overture](https://docs.overturemaps.org/schema/), chaque mois | données en ODbL pour les bâtiments et les routes | les bâtiments du monde, avec hauteur, toit, couleur de façade, nombre d'étages | une autre source de contours, là où OpenStreetMap a peu de choses |

## Routes et voitures autonomes

| Norme | De | Licence | Ce qu'elle couvre | Pour nous |
|---|---|---|---|---|
| [OpenDRIVE 1.9](https://publications.pages.asam.net/standards/ASAM_OpenDRIVE/ASAM_OpenDRIVE_Specification/v1.9.0/specification/index.html), 2026 | ASAM | gratuite | la plus proche de nos [routes](ROUTES.md) : voies, lignes peintes, côté de la route, vitesse, priorités, carrefours, ponts, parkings, et rails | à comparer champ par champ. Elle écrit une route comme une courbe, nous comme des points |
| [Lanelet2](https://github.com/fzi-forschungszentrum-informatik/Lanelet2) | FZI | BSD-3 | les voies une par une, et qui passe en premier | la même idée que notre `traffic` |

## Trains et transports publics

| Norme | De | Licence | Ce qu'elle couvre | Pour nous |
|---|---|---|---|---|
| [GTFS](https://gtfs.org/documentation/schedule/reference/), 2026 | ouvert, utilisé dans le monde entier | ouverte | horaires, et le chemin dans une gare : escaliers, ascenseurs, tapis roulants, portillons, avec largeur et nombre de marches | comment aller de la rue au quai |
| [railML 3.4](https://www.railml.org/), 2026 | railML.org | gratuite | voies, signaux, horaires pour les compagnies de train. On n'a lu que sa présentation | pas utile pour dessiner une gare |
| [RailTopoModel](https://en.wikipedia.org/wiki/RailTopoModel) | UIC | à vérifier | quelle voie mène à quelle autre. Lu seulement sur Wikipédia | pas utile pour dessiner une gare |

## Aéroports et ports

| Norme | De | Ce qu'elle couvre | Pour nous |
|---|---|---|---|
| [AMXM](https://amxm.aero/) | EUROCAE et RTCA | pistes, voies de circulation, places des avions. On n'a lu que sa présentation | pour le jour où on essaie un aéroport |
| [apt.dat](https://developer.x-plane.com/article/airport-data-apt-dat-12-00-file-format-specification/) | X-Plane | la même chose, dans un fichier texte lisible par tous | la plus facile à lire |
| [S-131](https://iho.int/en/s-100-based-product-specifications) | IHO | le plan d'un port et ses services | on n'a pas lu comment elle décrit un poste à quai |

## Le fichier 3D

| Norme | De | Pour nous |
|---|---|---|
| [glTF 2.0](https://github.com/KhronosGroup/glTF), aussi ISO/IEC 12113 | Khronos | les modèles vers lesquels on fait le lien, en `.glb` |
| [OpenUSD](https://openusd.org/release/index.html) | Alliance for OpenUSD | de grandes scènes, pour le cinéma. Utile pour envoyer un lieu à un studio |

## Dans un bâtiment : la même chose en six langues

| Ici | IMDF | CityGML 3 | IFC 4.3 | OpenStreetMap | GTFS |
|---|---|---|---|---|---|
| un étage : `index`, `y`, `height` | `Level` : `ordinal`, sans hauteur | `Storey` | `IfcBuildingStorey` | `level` | `level_index` |
| `rooms`, les pièces | `Unit`, et sa `category` | `BuildingRoom` | `IfcSpace` | `indoor=room`, `area`, `corridor` | |
| `openings` : porte, fenêtre | `Opening`, avec `door` | `Door`, `Window` | `IfcDoor`, `IfcWindow` | `door`, `window` | |
| `walls`, les murs | | `InteriorWallSurface` | `IfcWall` | `indoor=wall` | |
| `circulation` : escalier | `stairs`, `steps` | | `IfcStair` | `stairs` | `pathway_mode` 2 |
| ascenseur, escalator | `elevator`, `escalator` | | `ELEVATOR`, `ESCALATOR` | `highway=elevator` | 5 et 4 |
| `moving_walkway`, tapis roulant | `movingwalkway` | | `MOVINGWALKWAY` | | 3 |
| `objects`, les meubles | `Fixture`, `Amenity` | `BuildingFurniture` | `IfcFurniture` | | |
| qui occupe la pièce | `Occupant` : boutique, horaires | | | `shop`, `opening_hours` | |

Une case vide veut dire : pas cherché, ou pas trouvé.

**Ce que la comparaison a déjà donné.** Le tapis roulant manquait ici, et trois normes l'ont : il est dans la [version en préparation](VERSIONS.md).

**Les mots qu'IMDF a et que nous n'avons pas encore** : contrôle des passeports, comptoir d'enregistrement, porte d'embarquement, portillon, comptoir d'information, hall des arrivées, infirmerie, table à langer. Ils viendront avec la première gare ou le premier aéroport dont on décrira l'intérieur.

## À faire

- **Lire un fichier CityJSON**, et en tirer un bâtiment chez nous. Ça ouvrirait beaucoup de villes d'un coup.
- **Lire et écrire l'IMDF**, pour l'intérieur des gares.
- Comparer avec OpenDRIVE, champ par champ.
- Lire : l'intérieur d'IndoorGML, les postes à quai de S-131, les plans intérieurs de l'État japonais (GSI), dont le site a refusé notre programme.

Vous en connaissez une autre, ou quelque chose est faux ? [Dites-le-nous](CONTRIBUER.md). Ces noms appartiennent à leurs propriétaires. Ce projet n'est affilié à aucun d'eux, et ne copie aucun de leurs fichiers.
