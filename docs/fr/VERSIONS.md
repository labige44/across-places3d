# Les versions : sur quoi vous pouvez compter

🇬🇧 [In English](../VERSIONS.md)

**Le format continue de s'améliorer, et votre fichier continue de marcher.** Deux fichiers rendent cela possible.

| Fichier | Pour qui | Peut-il changer ? |
|---|---|---|
| `places3d.json` | tout le monde | pas de surprise : sa version est finie |
| `places3d.next.json` | ceux qui veulent essayer la suite | oui, à tout moment |

La plupart des projets n'ont besoin que du premier.

## Aujourd'hui

| Version | Ce que c'est | Lue au moins jusqu'au |
|---|---|---|
| **0.8** | la version actuelle | pas de fin prévue |
| 0.9-next | celle sur laquelle nous travaillons | jour où 0.9 sort |
| 0.1 à 0.7 | anciennes, sous l'ancien nom `place3d.json` | 31 décembre 2027 |

**0.8 ne bouge plus** tant que deux projets ne l'ont pas essayée avec un vrai bâtiment. Nous avons commencé de notre côté, avec [onze monuments de cinq projets](ESSAIS.md). Si un essai montre une erreur, elle passe en premier.

Les programmes lisent le même tableau dans [versions.json](../../schema/versions.json).

## Les trois promesses

1. **Une ancienne version est lue pendant au moins un an** après son remplacement. La date est écrite le jour où elle est remplacée.
2. **Nos outils ne refusent jamais votre fichier à cause de son âge.** Ils donnent la date, et la façon de le mettre à jour. Après la date, la note devient un avertissement.
3. **Rien ne disparaît sans un mot.** Un nom qui n'est plus conseillé est dit *deprecated* (déconseillé) : il marche encore, avec une date.

## Vous voyez « old version » ou « old name »

Une seule commande. Votre contenu ne change pas :

```sh
python3 tools/places3d.py upgrade place3d.json -o places3d.json
```

Supprimez ensuite l'ancien fichier. Si d'autres projets y mènent, gardez les deux quelque temps.

## Essayer la suite

```sh
python3 tools/places3d.py upgrade places3d.json --next -o places3d.next.json
python3 tools/places3d.py validate places3d.next.json
```

Gardez `places3d.json` à côté : c'est celui que lisent les autres. La même commande sans `--next` vous ramène en arrière, et dit quels champs ne sont pas encore prêts.

**Dans 0.9-next aujourd'hui :**

| Champ | Où | Ce qu'il dit |
|---|---|---|
| `paidUse` | un modèle | la page où une entreprise que votre licence ne couvre pas peut demander, ou payer |
| `replaces` | un objet | ce qu'il cache sur la carte |
| `estimated` | un bâtiment, ou tout le lieu | les parties estimées d'après quelque chose de réel, comme une photo ou la maison voisine : `["roof"]`. Entre `measured` et `illustrated` |
| `parking` | une rue | les places le long du trottoir, côté par côté : `{"right": {"layout": "parallel", "width": 2}}` |
| `shoulder` | une route | la bande d'arrêt d'urgence d'une autoroute : `{"right": 3}` |
| `centerLine` | une route | la ligne entre les deux sens : `"none"` (aucune), `"broken"` (discontinue), `"solid"` (continue), `"double"`, ou deux différentes côte à côte, celle de gauche d'abord : `"broken_solid"`, `"solid_broken"` |
| `kerbLine` | une rue | la ligne le long du trottoir, côté par côté : `{"right": "no_stopping"}` (arrêt interdit) ou `"no_parking"` (stationnement interdit) |
| `quay` | un quai, un arrêt, une porte d'avion | son genre, son numéro, sa hauteur, sa longueur et ses voies, avec les mots de la norme européenne : [les gares](GARES.md) |
| `moving_walkway` | `circulation`, avec les escaliers et les ascenseurs | le tapis roulant d'un aéroport ou d'une gare : trouvé dans [trois autres normes](NORMES.md), il manquait ici |
| `gauge`, `trackNumber` | une voie ferrée | les mètres entre les rails, et le numéro de la voie dans la gare |
| `bikesOnRed` | un feu | où un vélo peut aller au rouge, en cédant le passage à tous : `["right"]` |

Notre outil les vérifie, et recopie `parking`, `shoulder`, `centerLine`, `kerbLine` et `bikesOnRed` dans `roads.json` pour un jeu. Il dessine les quais à leur hauteur et les rails à leur écartement. Il dessine aussi les deux lignes, aux [couleurs du pays](PAYS.md#les-lignes-au-sol), et pas encore les autres. La liste exacte : [changes.json](../../schema/next/changes.json).

## Comment une idée entre

1. Quelqu'un montre un cas réel que la version actuelle ne sait pas décrire. [Dites-le-nous](CONTRIBUER.md#changer-le-format).
2. Elle entre dans `next`, et des gens l'essaient.
3. **Deux projets différents s'en servent** : elle entre dans la version suivante. Personne ne s'en sert : elle s'en va.

Vos propres champs peuvent commencer aujourd'hui, sans rien demander : tout nom qui commence par `x-` est accepté, et gardé.

## Pourquoi il y a un S maintenant

Jusqu'à 0.7, le fichier s'appelait `place3d.json`. Le projet s'appelle Across Places 3D : un seul nom se trouve plus facilement que deux. Seul le nom a changé, celui du fichier et son premier mot. Le contenu est celui de 0.7.
