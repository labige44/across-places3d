# Les pays

🇬🇧 [In English](../COUNTRIES.md)

De quel côté on roule, dans quelle unité, à quelle vitesse. Écrit par `tools/sync.py` à partir de [rules/roads.json](../../rules/roads.json), 2026-12-31 : ne pas modifier à la main.

**Le panneau gagne toujours.** Voici les limites quand aucun panneau ne dit autre chose. Pour une carte, un monde en 3D ou un jeu, pas pour conduire : les lois changent, et chaque pays a ses exceptions.

## Les limites

En km/h, en mph pour la Grande-Bretagne et les États-Unis. Un tiret : pas de nombre unique, lire la note. « Qui passe » : à un carrefour sans feu ni panneau.

| Pays | Côté | En ville | Hors agglomération | Voie rapide | Autoroute | Zone de rencontre | Qui passe | Note |
|---|---|---|---|---|---|---|---|---|
| Allemagne `DE` | droite | 50 | 100 | – | – | – | priorité à droite | Pas de limite générale sur autoroute : 130 conseillé. Zone de rencontre au pas. |
| Australie `AU` | gauche | 50 | 100 | – | – | – | priorité à droite | 110 hors agglomération en Australie-Occidentale et dans le Territoire du Nord. |
| Autriche `AT` | droite | 50 | 100 | 100 | 130 | – | priorité à droite | Zone de rencontre au pas. |
| Belgique `BE` | droite | – | – | – | 120 | 20 | priorité à droite | En ville 30 à Bruxelles, 50 en Flandre et en Wallonie. Hors agglomération 70 en Flandre et à Bruxelles, 90 en Wallonie. |
| Canada `CA` | droite | 50 | – | – | – | – | le premier arrivé | Hors agglomération 80 à 100, selon la province. |
| Espagne `ES` | droite | 30 | 90 | 120 | 120 | – | non vérifié | 50 en ville avec deux voies ou plus par sens, 20 quand le trottoir est au niveau de la chaussée. |
| États-Unis `US` | droite | – | – | – | – | – | le premier arrivé | En mph, fixé par chaque État : 20 à 35 en ville, 55 à 80 sur autoroute. |
| France `FR` | droite | 50 | 80 | 110 | 130 | 20 | priorité à droite | 90 hors agglomération sur certaines routes, surtout à deux voies par sens. Sous la pluie : 100 sur voie rapide et 110 sur autoroute. |
| Grande-Bretagne `GB` | gauche | 30 mph | 60 mph | 70 mph | 70 mph | – | personne | En mph. 20 en ville au pays de Galles. 60 à une chaussée, 70 à deux. |
| Hongrie `HU` | droite | 50 | 90 | 110 | 130 | 20 | priorité à droite |  |
| Irlande `IE` | gauche | 50 | – | 100 | 120 | – | non vérifié | Hors agglomération, la limite par défaut était 80 et elle baisse : lire le panneau. |
| Italie `IT` | droite | 50 | 90 | 110 | 130 | – | priorité à droite | 110 sur autoroute par mauvais temps. |
| Japon `JP` | gauche | 60 | 60 | – | 100 | – | non vérifié | 30 dans les rues d’habitation sans ligne centrale. |
| Luxembourg `LU` | droite | 50 | 90 | – | 130 | 20 | priorité à droite | 110 sur autoroute sous la pluie. |
| Norvège `NO` | droite | 50 | 80 | – | – | – | priorité à droite | Les autoroutes sont signalées, 100 à 110. |
| Nouvelle-Zélande `NZ` | gauche | 50 | 100 | – | – | 10 | priorité à droite | Les autoroutes sont signalées, 100 à 110. |
| Pays-Bas `NL` | droite | 50 | 80 | 100 | – | 15 | priorité à droite | Autoroutes : 100 à 130 selon la section et l’heure. Beaucoup de rues sont signalées à 30. |
| Pologne `PL` | droite | 50 | 90 | – | 140 | 20 | priorité à droite | Voies rapides : 100 à une chaussée, 120 à deux. 100 hors agglomération avec deux voies par sens. |
| Portugal `PT` | droite | 50 | 90 | 100 | 120 | 20 | priorité à droite |  |
| Suisse `CH` | droite | 50 | 80 | 100 | 120 | 20 | priorité à droite |  |
| Suède `SE` | droite | 50 | – | – | – | – | priorité à droite | Hors agglomération, signalé de 70 à 120. |

## Où l'on roule à gauche

70 pays et territoires. Partout ailleurs, à droite.

Afrique du Sud (`ZA`), Anguilla (`AI`), Antigua-et-Barbuda (`AG`), Australie (`AU`), Bahamas (`BS`), Bangladesh (`BD`), Barbade (`BB`), Bermudes (`BM`), Bhoutan (`BT`), Botswana (`BW`), Brunei (`BN`), Chypre (`CY`), Dominique (`DM`), Eswatini (`SZ`), Fidji (`FJ`), Grande-Bretagne (`GB`), Grenade (`GD`), Guernesey (`GG`), Guyana (`GY`), Géorgie du Sud-et-les Îles Sandwich du Sud (`GS`), Hong Kong (`HK`), Île de Man (`IM`), Îles Caïmans (`KY`), Îles Malouines (`FK`), Îles Pitcairn (`PN`), Îles Salomon (`SB`), Îles Turques-et-Caïques (`TC`), Îles Vierges britanniques (`VG`), Îles Vierges des États-Unis (`VI`), Inde (`IN`), Indonésie (`ID`), Irlande (`IE`), Jamaïque (`JM`), Japon (`JP`), Jersey (`JE`), Kenya (`KE`), Kiribati (`KI`), Lesotho (`LS`), Macao (`MO`), Malaisie (`MY`), Malawi (`MW`), Maldives (`MV`), Malte (`MT`), Maurice (`MU`), Montserrat (`MS`), Mozambique (`MZ`), Namibie (`NA`), Nauru (`NR`), Nouvelle-Zélande (`NZ`), Népal (`NP`), Ouganda (`UG`), Pakistan (`PK`), Papouasie-Nouvelle-Guinée (`PG`), Saint-Christophe-et-Niévès (`KN`), Saint-Vincent-et-les Grenadines (`VC`), Sainte-Hélène (`SH`), Sainte-Lucie (`LC`), Samoa (`WS`), Seychelles (`SC`), Singapour (`SG`), Sri Lanka (`LK`), Suriname (`SR`), Tanzanie (`TZ`), Thaïlande (`TH`), Timor oriental (`TL`), Tonga (`TO`), Trinité-et-Tobago (`TT`), Tuvalu (`TV`), Zambie (`ZM`), Zimbabwe (`ZW`).

Pas sûr, alors l'outil vous le demande : Île Christmas (`CX`), Île Norfolk (`NF`), Îles Cocos (`CC`), Îles Cook (`CK`), Niue (`NU`), Tokelau (`TK`).

## Où les panneaux sont en miles par heure

28 pays et territoires : Anguilla (`AI`), Antigua-et-Barbuda (`AG`), Bahamas (`BS`), Belize (`BZ`), Dominique (`DM`), États-Unis (`US`), Grande-Bretagne (`GB`), Grenade (`GD`), Guam (`GU`), Guernesey (`GG`), Île de Man (`IM`), Îles Caïmans (`KY`), Îles Malouines (`FK`), Îles Mariannes du Nord (`MP`), Îles Marshall (`MH`), Îles Turques-et-Caïques (`TC`), Îles Vierges britanniques (`VG`), Îles Vierges des États-Unis (`VI`), Jersey (`JE`), Micronésie (`FM`), Montserrat (`MS`), Palaos (`PW`), Porto Rico (`PR`), Saint-Christophe-et-Niévès (`KN`), Saint-Vincent-et-les Grenadines (`VC`), Sainte-Hélène (`SH`), Sainte-Lucie (`LC`), Samoa américaines (`AS`).

1 mph = 1,609344 km/h.

## Sources

- [Left- and right-hand traffic, Wikipedia](https://en.wikipedia.org/wiki/Left-_and_right-hand_traffic)
- [Miles per hour, Wikipedia](https://en.wikipedia.org/wiki/Miles_per_hour)
- [Default speed limits, OpenStreetMap wiki](https://wiki.openstreetmap.org/wiki/Default_speed_limits)
- [Speed limits by country, Wikipedia](https://en.wikipedia.org/wiki/Speed_limits_by_country)
- [Priority to the right, Wikipedia](https://en.wikipedia.org/wiki/Priority_to_the_right)
- [Vienna Convention on Road Traffic, article 18, Wikipedia](https://en.wikipedia.org/wiki/Vienna_Convention_on_Road_Traffic)
- [The Highway Code, rule 146](https://www.gov.uk/guidance/the-highway-code/general-rules-techniques-and-advice-for-all-drivers-and-riders-103-to-158)
- [StVO, paragraph 8](https://www.gesetze-im-internet.de/stvo_2013/__8.html)

Votre pays manque, ou un nombre est faux ? [Dites-le-nous](CONTRIBUER.md#ajouter-ou-corriger-un-pays), avec la page officielle qui le dit.
