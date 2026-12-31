# Countries

🇫🇷 [En français](https://github.com/labige44/across-places3d/blob/master/docs/fr/PAYS.md)

On which side one drives, in which unit, how fast. Written by `tools/sync.py` from [rules/roads.json](https://github.com/labige44/across-places3d/blob/master/rules/roads.json), 2026-12-31: do not edit by hand.

**The sign always wins.** These are the limits where no sign says otherwise. For a map, a 3D world or a game, not to drive by: laws change, and each country has its exceptions.

## Limits

In km/h, in mph for Great Britain and the United States. A dash: no single number, read the note. "Who goes first": at a junction with no light and no sign.

| Country | Side | In town | Outside | Expressway | Motorway | Shared street | Who goes first | Note |
|---|---|---|---|---|---|---|---|---|
| Australia `AU` | left | 50 | 100 | – | – | – | who comes from the right | 110 outside towns in Western Australia and the Northern Territory. |
| Austria `AT` | right | 50 | 100 | 100 | 130 | – | who comes from the right | Shared streets at walking pace. |
| Belgium `BE` | right | – | – | – | 120 | 20 | who comes from the right | In town 30 in Brussels, 50 in Flanders and Wallonia. Outside 70 in Flanders and Brussels, 90 in Wallonia. |
| Canada `CA` | right | 50 | – | – | – | – | who arrives first | Outside towns 80 to 100, by province. |
| France `FR` | right | 50 | 80 | 110 | 130 | 20 | who comes from the right | 90 outside towns on some roads, chiefly with two lanes each way. In the rain 100 on expressways and 110 on motorways. |
| Germany `DE` | right | 50 | 100 | – | – | – | who comes from the right | No general limit on motorways: 130 is advised. Shared streets at walking pace. |
| Great Britain `GB` | left | 30 mph | 60 mph | 70 mph | 70 mph | – | nobody | In mph. 20 in built-up Wales. 60 with one carriageway, 70 with two. |
| Hungary `HU` | right | 50 | 90 | 110 | 130 | 20 | who comes from the right |  |
| Ireland `IE` | left | 50 | – | 100 | 120 | – | not checked | Outside towns the default was 80 and is being lowered: read the sign. |
| Italy `IT` | right | 50 | 90 | 110 | 130 | – | who comes from the right | 110 on motorways in bad weather. |
| Japan `JP` | left | 60 | 60 | – | 100 | – | not checked | 30 on residential roads without a centre line. |
| Luxembourg `LU` | right | 50 | 90 | – | 130 | 20 | who comes from the right | 110 on motorways in the rain. |
| Netherlands `NL` | right | 50 | 80 | 100 | – | 15 | who comes from the right | Motorways: 100 to 130, by section and by hour. Many streets are signed 30. |
| New Zealand `NZ` | left | 50 | 100 | – | – | 10 | who comes from the right | Motorways are signed, 100 to 110. |
| Norway `NO` | right | 50 | 80 | – | – | – | who comes from the right | Motorways are signed, 100 to 110. |
| Poland `PL` | right | 50 | 90 | – | 140 | 20 | who comes from the right | Expressways: 100 with one carriageway, 120 with two. 100 outside towns with two lanes each way. |
| Portugal `PT` | right | 50 | 90 | 100 | 120 | 20 | who comes from the right |  |
| Spain `ES` | right | 30 | 90 | 120 | 120 | – | not checked | 50 in town with two lanes or more each way, 20 where the pavement is at road level. |
| Sweden `SE` | right | 50 | – | – | – | – | who comes from the right | Outside towns, signed from 70 to 120. |
| Switzerland `CH` | right | 50 | 80 | 100 | 120 | 20 | who comes from the right |  |
| United States `US` | right | – | – | – | – | – | who arrives first | In mph, set by each state: 20 to 35 in town, 55 to 80 on motorways. |

## Where one drives on the left

70 countries and territories. Everywhere else, on the right.

Anguilla (`AI`), Antigua and Barbuda (`AG`), Australia (`AU`), Bahamas (`BS`), Bangladesh (`BD`), Barbados (`BB`), Bermuda (`BM`), Bhutan (`BT`), Botswana (`BW`), British Virgin Islands (`VG`), Brunei (`BN`), Cayman Islands (`KY`), Cyprus (`CY`), Dominica (`DM`), Eswatini (`SZ`), Falkland Islands (`FK`), Fiji (`FJ`), Great Britain (`GB`), Grenada (`GD`), Guernsey (`GG`), Guyana (`GY`), Hong Kong (`HK`), India (`IN`), Indonesia (`ID`), Ireland (`IE`), Isle of Man (`IM`), Jamaica (`JM`), Japan (`JP`), Jersey (`JE`), Kenya (`KE`), Kiribati (`KI`), Lesotho (`LS`), Macao (`MO`), Malawi (`MW`), Malaysia (`MY`), Maldives (`MV`), Malta (`MT`), Mauritius (`MU`), Montserrat (`MS`), Mozambique (`MZ`), Namibia (`NA`), Nauru (`NR`), Nepal (`NP`), New Zealand (`NZ`), Pakistan (`PK`), Papua New Guinea (`PG`), Pitcairn Islands (`PN`), Saint Helena (`SH`), Saint Kitts and Nevis (`KN`), Saint Lucia (`LC`), Saint Vincent and the Grenadines (`VC`), Samoa (`WS`), Seychelles (`SC`), Singapore (`SG`), Solomon Islands (`SB`), South Africa (`ZA`), South Georgia and the South Sandwich Islands (`GS`), Sri Lanka (`LK`), Suriname (`SR`), Tanzania (`TZ`), Thailand (`TH`), Timor-Leste (`TL`), Tonga (`TO`), Trinidad and Tobago (`TT`), Turks and Caicos Islands (`TC`), Tuvalu (`TV`), U.S. Virgin Islands (`VI`), Uganda (`UG`), Zambia (`ZM`), Zimbabwe (`ZW`).

Not sure, so the tool asks you: Christmas Island (`CX`), Cocos (Keeling) Islands (`CC`), Cook Islands (`CK`), Niue (`NU`), Norfolk Island (`NF`), Tokelau (`TK`).

## Where signs are in miles per hour

28 countries and territories: American Samoa (`AS`), Anguilla (`AI`), Antigua and Barbuda (`AG`), Bahamas (`BS`), Belize (`BZ`), British Virgin Islands (`VG`), Cayman Islands (`KY`), Dominica (`DM`), Falkland Islands (`FK`), Great Britain (`GB`), Grenada (`GD`), Guam (`GU`), Guernsey (`GG`), Isle of Man (`IM`), Jersey (`JE`), Marshall Islands (`MH`), Micronesia (`FM`), Montserrat (`MS`), Northern Mariana Islands (`MP`), Palau (`PW`), Puerto Rico (`PR`), Saint Helena (`SH`), Saint Kitts and Nevis (`KN`), Saint Lucia (`LC`), Saint Vincent and the Grenadines (`VC`), Turks and Caicos Islands (`TC`), U.S. Virgin Islands (`VI`), United States (`US`).

1 mph = 1.609344 km/h.

## Sources

- [Left- and right-hand traffic, Wikipedia](https://en.wikipedia.org/wiki/Left-_and_right-hand_traffic)
- [Miles per hour, Wikipedia](https://en.wikipedia.org/wiki/Miles_per_hour)
- [Default speed limits, OpenStreetMap wiki](https://wiki.openstreetmap.org/wiki/Default_speed_limits)
- [Speed limits by country, Wikipedia](https://en.wikipedia.org/wiki/Speed_limits_by_country)
- [Priority to the right, Wikipedia](https://en.wikipedia.org/wiki/Priority_to_the_right)
- [Vienna Convention on Road Traffic, article 18, Wikipedia](https://en.wikipedia.org/wiki/Vienna_Convention_on_Road_Traffic)
- [The Highway Code, rule 146](https://www.gov.uk/guidance/the-highway-code/general-rules-techniques-and-advice-for-all-drivers-and-riders-103-to-158)
- [StVO, paragraph 8](https://www.gesetze-im-internet.de/stvo_2013/__8.html)

Your country is missing, or a number is wrong? [Tell us](https://github.com/labige44/across-places3d/blob/master/docs/CONTRIBUTING.md#add-or-correct-a-country), with the official page that says it.
