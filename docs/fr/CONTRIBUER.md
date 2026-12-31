# Contribuer

🇬🇧 [In English](../CONTRIBUTING.md)

Vous pouvez écrire en français dans les tickets.

## Ajouter un projet

Ajoutez une `Feature` dans `list/places.geojson`, ou ouvrez un ticket « Add a project » et nous le faisons.

- Le lieu est réel.
- Des faits seulement : nom, lieu, lien, licence.
- Une image seulement si votre `places3d.json` la déclare, avec sa licence et son crédit.
- Aucune donnée personnelle en dehors du lien public vers le projet.
- Aucun projet qui copie le travail d'un autre : il est retiré dès qu'on nous le signale.
- Une entrée par projet, classée par nom de lieu.

## Corriger ou retirer une entrée

Ouvrez un ticket. Un retrait demandé par l'auteur est fait sans discussion, et le projet n'est pas ajouté à nouveau.

## Ajouter ou corriger un pays

Les règles des routes sont dans `rules/roads.json`. Donnez **la page officielle** qui le dit : code de la route, ministère, sécurité routière. Une limite sans source n'entre pas.

## Ajouter un mot

Ouvrez un ticket « Change the format », ou ajoutez une ligne dans `vocabulary/vocabulary.json` : le mot en anglais, son nom en anglais et en français, et l'étiquette OpenStreetMap s'il y en a une. Une chose rencontrée dans un vrai lieu, le mot général avant le mot précis, aucune marque.

## Changer le format

Ouvrez un ticket « Change the format » avec **un cas réel que la version actuelle ne sait pas décrire** : le lieu, ce que vous voulez dire, qui le lira. Il va d'abord dans la [version de travail](VERSIONS.md#comment-une-idée-entre), et entre dans le format quand il sert à deux projets différents.

## Essayer un moteur

Unity et Unreal sont écrits mais pas essayés. Chargez [l'exemple 8](../../examples/8-placement/places3d.json) avec le [chargeur](../../loaders/README.md), comparez avec [expected.json](../../examples/8-placement/expected.json), et ouvrez un ticket avec la version de votre moteur et ce que vous avez vu. Une image suffit.

## Contrôler ses changements

```sh
python3 tools/sync.py          # réécrit les pages et les skills tirés du schéma, des mots, des règles et de l'outil
python3 tools/test.py          # exemples, fichiers faux, conversions
python3 tools/test_roads.py    # routes, pays, pieds et mètres, plans
python3 tools/test_versions.py # nouvelles versions, retour en arrière, nouveautés chez l'auteur
node tools/test_traffic.mjs    # des voitures qui roulent, il faut Node.js
```

Ne modifiez pas `docs/FIELDS.md`, `docs/VOCABULARY.md`, `docs/COUNTRIES.md`, `docs/fr/PAYS.md`, ni les dossiers `assets`, `scripts` et `references` des skills : c'est `sync.py` qui les écrit. Les pages existent en anglais et en français : changez les deux.

En contribuant, vous acceptez de partager votre travail sous la licence de la partie que vous changez.
