# Les essais : le format sur les mondes des autres

🇬🇧 [In English](../../trials/README.md)

Le format s'améliore quand il rencontre des bâtiments que nous n'avons pas faits. Nous avons pris **onze monuments dans cinq projets publics**, posé chacun dans un quartier que notre outil a construit depuis la carte, et regardé.

| | |
|---|---|
| ![Big Ben et la grande roue de Londres](../../.github/img/trial-london.jpg) | ![La grande roue de Seattle](../../.github/img/trial-seattle.jpg) |
| **Londres.** Big Ben et le London Eye, par [Open 3D London](https://github.com/maxharrison/open-3d-london), CC BY-SA 4.0. [Fichier](../../trials/london/places3d.json) | **Seattle.** La grande roue, par [Open Seattle](https://github.com/mjspeck/open-seattle), MIT. [Fichier](../../trials/seattle/places3d.json) |
| ![Le mémorial de Jefferson](../../.github/img/trial-washington.jpg) | ![La cathédrale de l'Ascension](../../.github/img/trial-almaty.jpg) |
| **Washington.** Le mémorial de Jefferson, par [Open DC](https://github.com/gregmiller00/open-dc), MIT. [Fichier](../../trials/washington/places3d.json) | **Almaty.** La cathédrale de l'Ascension, par [Almaty 3D](https://github.com/Talentless-Studio/almaty-3d), MIT. [Fichier](../../trials/almaty/places3d.json) |
| ![La cathédrale de Puebla](../../.github/img/trial-puebla.jpg) | |
| **Puebla.** La cathédrale et la mairie, par [Puebla Centro 3D](https://github.com/zach-is-my-name/puebla-centro-3d), MIT. [Fichier](../../trials/puebla/places3d.json) | |

Les monuments sont à eux. Les immeubles simples, les rues et les arbres autour viennent de notre outil, d'après © [les contributeurs d'OpenStreetMap](https://www.openstreetmap.org/copyright). Ces projets ne sont pas liés au nôtre.

## Une gare

![La gare de Sarrebruck](../../.github/img/trial-saarbruecken.jpg)

**Sarrebruck, Allemagne.** Dix quais : leur forme vient de la carte, leur hauteur et leur longueur de [DB InfraGO](https://github.com/dbinfrago/openstation-docs) (CC0), réunies par leur numéro officiel. [Fichier](../../trials/saarbruecken/places3d.json), [version en préparation](../../trials/saarbruecken/places3d.next.json), [ce qu'on a appris](GARES.md#essay%C3%A9-pour-de-vrai--sarrebruck).

![La gare de Couëron](../../.github/img/trial-coueron.jpg)

**Couëron, France.** Une petite gare, dont personne ne publie la hauteur des quais : mesurée dans le relevé laser de l'[IGN](https://geoservices.ign.fr/lidarhd) (etalab-2.0), avec les voies de la [SNCF](https://ressources.data.sncf.com/explore/dataset/liste-des-quais/) (ODbL). [Fichier](../../trials/coueron/places3d.json), [version en préparation](../../trials/coueron/places3d.next.json), [ce qu'on a appris](GARES.md#essay%C3%A9-pour-de-vrai--cou%C3%ABron-une-petite-gare).

## Ce qui a été fait

- **Londres, Almaty, Puebla** : rien n'est copié ici. Le fichier mène aux modèles des auteurs, dans une version précise, avec leur empreinte.
- **Seattle** : la roue est dessinée par un programme. Nous l'avons redessinée d'après ses chiffres, dans un [`.glb`](../../trials/seattle/models/great_wheel.glb) de 0,3 Mo.
- **Washington** : le mémorial est gardé sous forme de données, en trois qualités. Nous en avons tiré deux [`.glb`](../../trials/washington/models/jefferson.glb), avec le zéro au niveau du sol : chez les auteurs, il est au niveau du plancher, 7 m plus haut.

Dix tombent sur le contour du vrai bâtiment dans OpenStreetMap. La grande roue de Seattle est à 7 m du contour dessiné là-bas, et à 2,5 m de son point : ses auteurs l'ont placée d'après des mesures laser, nous avons gardé leur position. Aucun programme de ces projets n'a été lancé.

## Ce que les essais ont appris

| Vu | Réponse |
|---|---|
| Chaque projet a son propre nord : tourné à la main à Almaty, grille anglaise à Londres (1,5° d'écart), grille de l'État à Seattle (1,1° d'écart) | `adjust.heading` suffit |
| Deux ou trois fichiers pour le même bâtiment, de près et de loin | `model.qualities` suffit |
| À Londres, le code est en MIT mais les modèles en CC BY-SA | `model.license`, un par modèle |
| Une tour prend la place de 83 morceaux de la carte | `replaces` suffit |
| **Une grande roue est un objet, et elle aussi cache des choses de la carte** : 439 morceaux à Londres, l'auvent à Seattle | il manquait. Deux projets en ont besoin : `replaces` sur un objet est dans la [version de travail](VERSIONS.md), essayé à [Londres](../../trials/london/places3d.next.json) et à [Seattle](../../trials/seattle/places3d.next.json) |
| À Puebla, tous les modèles s'appellent `lod1.glb` | notre outil les confondait. Réparé |
| Pas de mot pour un mémorial où l'on entre | `memorial` ajouté |
| La baie de Seattle est dessinée comme de la terre | notre outil ne dessine pas encore la mer |
| Sept projets du Mexique écrivent la même petite fiche pour chaque monument, 223 en tout | rien ne la lit encore : un convertisseur serait utile |

Les licences sont dans [la page en anglais](../../trials/README.md#licences).
