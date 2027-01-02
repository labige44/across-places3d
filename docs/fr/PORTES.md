# Les portes : aller d'un lieu à un autre

🇬🇧 [In English](../GATEWAYS.md)

**Une gare, un port, un aéroport ou une route peut mener au lieu de quelqu'un d'autre.** Paris fait par une personne, Lyon par une autre : un train les relie.

```json
"gateways": [{
  "id": "metro_anvers", "name": "Anvers", "by": ["metro"], "lines": ["2"],
  "anchor": { "lat": 48.88288, "lon": 2.34406 },
  "to": ["https://raw.githubusercontent.com/labige44/across-places3d/master/examples/9-paris-etoile/places3d.json#metro_etoile"]
}]
```

*Une vraie porte : la ligne 2 relie Montmartre ([exemple 13](../../examples/13-paris-montmartre/places3d.json)) et l'Étoile ([exemple 9](../../examples/9-paris-etoile/places3d.json)).*

| Champ | Ce qu'il dit |
|---|---|
| `by` | comment on voyage : `foot` à pied, `road` par la route, `bus`, `tram`, `metro`, `train`, `cable` funiculaire ou téléphérique, `ship` bateau, `plane` avion |
| `anchor`, `facing` | où l'on arrive, et vers où l'on regarde |
| `lines`, `code` | ce que disent les panneaux : ligne 2, `CDG` |
| `sameAs` | le numéro officiel de la gare : [de laquelle parle-t-on ?](GARES.md#de-quelle-gare-parle-t-on-) |
| `to` | l'autre porte : l'adresse de leur fichier, `#`, son identifiant. Plusieurs s'il y en a plusieurs |

## Quatre règles

1. **Une porte a deux côtés.** La vôtre mène à la leur, la leur mène à la vôtre. Demandez-leur de l'ajouter.
2. **Pas de `to` ? La porte sert quand même.** Elle dit : on peut partir d'ici. Quelqu'un s'y reliera.
3. **L'identifiant ne change jamais.** D'autres l'ont écrit dans leur fichier.
4. **Seulement ce qui est vrai.** Deux villes sans train entre elles n'ont pas de porte de train. Dans un monde inventé, c'est vous qui décidez.

## Vérifier les portes

```sh
python3 tools/places3d.py gateways places3d.json
```

La commande ouvre l'autre fichier, cherche la porte, donne la distance, et dit si elle ramène ici. Rien n'est modifié.

Dans un jeu : quand le joueur prend le train, lisez l'adresse dans `to`, chargez ce lieu, et posez le joueur au point `anchor` de l'autre porte.
