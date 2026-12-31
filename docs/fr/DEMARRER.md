# Démarrer

🇬🇧 [In English](../GETTING-STARTED.md)

Il faut [Python](https://www.python.org/downloads/) 3.9 ou plus récent. Rien d'autre à installer. Sous Windows, écrivez `py` au lieu de `python3`.

```sh
git clone https://github.com/labige44/across-places3d
cd across-places3d
```

**Vous travaillez avec une IA ?** Installez les [skills](../../skills/README.md) et dites-lui : « décris la place de mon village dans un places3d.json ». Elle fait ce qui suit.

## 1. Un lieu à partir de la carte : 1 minute

OpenStreetMap connaît déjà les contours, les rues, les arbres, souvent les stops et les limites.

```sh
python3 tools/places3d.py from-osm place.osm.json --download --bbox 48.6927,6.1818,48.6947,6.1846 --country FR --built-up yes --name "Place Stanislas" --repository https://github.com/vous/votre-projet -o places3d.json
python3 tools/places3d.py draw places3d.json --lang fr -o plan.svg
python3 tools/places3d.py measure places3d.json --lang fr -o mesures.md
python3 tools/places3d.py build places3d.json --cars -o place.glb
```

On obtient une description, un plan avec ses mesures, un état des lieux et des volumes simples en 3D. Le cadre est sud, ouest, nord, est ; restez sous un kilomètre.

`--country` donne le côté de la route et les unités. `--built-up yes` dit qu'on est en agglomération.

![La place Stanislas, dessinée à partir de son fichier](../../examples/4-square/plan.fr.svg)

C'est pour un jeu ? Ajoutez les voies, les stops et les vitesses :

```sh
python3 tools/places3d.py roads places3d.json -o roads.json
```

La suite : [refaire le monde extérieur](MONDE-EXTERIEUR.md) et [les règles des routes](ROUTES.md).

## 2. Mettre son projet sur la carte : 2 minutes

Copiez ceci dans un fichier `places3d.json`, à la racine de votre dépôt, et changez les valeurs.

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [2.1744, 41.4036] },
  "properties": {
    "places3d": "0.8",
    "name": "Ma ville en 3D",
    "level": "city",
    "url": "https://example.org",
    "license": { "code": "MIT", "models": "CC-BY-4.0" }
  }
}
```

`coordinates`, c'est la longitude puis la latitude. Sur la plupart des cartes, un clic droit donne la latitude d'abord : il faut les inverser.

On contrôle :

```sh
python3 tools/places3d.py validate chemin/vers/places3d.json
```

Puis on [ajoute le projet à la liste](CONTRIBUER.md#ajouter-un-projet).

## 3. Partager un bâtiment : 10 minutes

Exportez un bâtiment en `.glb` : 1 unité = 1 mètre, +Y en haut, +X à l'est, +Z au sud, son centre à zéro, y = 0 au sol. Ajoutez-le dans `properties` :

```json
"buildings": [
  {
    "id": "town_hall",
    "name": "Mairie",
    "anchor": { "lat": 41.4036, "lon": 2.1744 },
    "sameAs": { "osm": "way/123456" },
    "model": { "url": "models/town_hall.glb", "license": "CC-BY-4.0", "credits": ["Votre nom"] }
  }
]
```

`validate` ouvre le `.glb` et vous dit s'il est couché, s'il flotte, ou s'il est en centimètres. Impossible de l'exporter à nouveau ? Voir [`adjust`](GUIDE-AUTEURS.md#mes-fichiers-ne-suivent-pas-les-règles).

## Ensuite

- Vous faites des lieux : [guide des auteurs](GUIDE-AUTEURS.md)
- Vous voulez les utiliser dans un jeu ou un site : [guide des utilisateurs](GUIDE-UTILISATEURS.md)
- Vous voulez toutes les règles : [spécification](../SPEC.md), en anglais
