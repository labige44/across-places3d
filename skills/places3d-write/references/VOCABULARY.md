# Every word

Written by `tools/sync.py` from [vocabulary.json](https://github.com/labige44/across-places3d/blob/master/vocabulary/vocabulary.json): do not edit by hand. 1163 words in 14 lists, in English and French.

**The lists are open.** Use the closest word. If none fits, write your own in the same style (`lower_case_with_underscores`): the file stays valid, the checker only says that other tools may not know it. Then [open an issue](https://github.com/labige44/across-places3d/blob/master/docs/CONTRIBUTING.md#add-a-word) so that it joins the list.

Search from the command line: `python3 tools/places3d.py words bench`.

Neighbour lists are accepted where it makes sense: an object may take a building or area word (a small kiosk, a flower bed), a place may take a building or area word (a castle, a park), a material may take a surface word (grass, asphalt).

The last column is the OpenStreetMap tag with the same meaning, when there is one.

- [object](#object): what a thing is (`objects[].object`), 498 words
- [building](#building): what a building is (`buildings[].kind`), 141 words
- [area](#area): what a piece of ground is (`areas[].kind`), 77 words
- [way](#way): what a way is (`ways[].kind`), 42 words
- [surface](#surface): what the ground is made of (`surface`), 26 words
- [room](#room): what a room is (`rooms[].kind`), 85 words
- [material](#material): what something is made of (`material`), 67 words
- [roof](#roof): what shape a roof has (`roof.shape`), 19 words
- [form](#form): how a building is laid out (`buildings[].form`), 17 words
- [part](#part): what a part of a building is (`buildings[].parts[].part`), 40 words
- [opening](#opening): what an opening is (`openings[].kind`), 23 words
- [species](#species): which plants grow there (`species`), 45 words
- [sport](#sport): which sport is played there (`sport`), 37 words
- [place](#place): what kind of place it is (`kind (of the place)`), 46 words

## object

What a thing is. Field: `objects[].object`.

### object: boats

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `yacht` | Yacht | Yacht |  |
| `sailboat` | Sailboat | Voilier |  |
| `catamaran` | Catamaran | Catamaran |  |
| `motorboat` | Motorboat | Bateau à moteur |  |
| `fishing_boat` | Fishing boat | Bateau de pêche |  |
| `rowboat` | Rowboat | Barque |  |
| `dinghy` | Dinghy | Annexe |  |
| `jet_ski` | Jet ski | Jet-ski |  |
| `ferry` | Ferry | Ferry |  |
| `cargo_ship` | Cargo ship | Cargo |  |
| `pirate_ship` | Pirate ship | Bateau pirate |  |
| `shipwreck` | Shipwreck | Épave | `historic=wreck` |
| `barge` | Barge | Péniche |  |
| `canoe` | Canoe | Canoë |  |
| `kayak` | Kayak | Kayak |  |
| `paddle_board` | Paddle board | Planche à pagaie |  |
| `tugboat` | Tugboat | Remorqueur |  |
| `cruise_ship` | Cruise ship | Paquebot |  |

### object: harbour and seafront

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `pier` | Pontoon | Ponton | `man_made=pier` |
| `breakwater` | Breakwater | Digue | `man_made=breakwater` |
| `jetty` | Jetty | Jetée |  |
| `quay` | Quay | Quai | `man_made=quay` |
| `slipway` | Slipway | Cale de mise à l'eau | `leisure=slipway` |
| `gangway` | Gangway | Passerelle d'accès aux bateaux |  |
| `lighthouse` | Lighthouse | Phare | `man_made=lighthouse` |
| `harbour_light` | Harbour light | Feu de port | `man_made=beacon` |
| `buoy` | Buoy | Bouée | `seamark:type=buoy_lateral` |
| `mooring_post` | Mooring post | Borne d'amarrage | `mooring=bollard` |
| `boat_crane` | Boat crane | Grue à bateaux |  |
| `lifeguard_tower` | Lifeguard tower | Poste de secours | `emergency=lifeguard` |
| `groyne` | Groyne | Épi | `man_made=groyne` |
| `lock_gate` | Lock gate | Porte d'écluse | `waterway=lock_gate` |
| `dam` | Dam | Barrage | `waterway=dam` |
| `weir` | Weir | Seuil | `waterway=weir` |
| `lifebuoy` | Lifebuoy | Bouée de sauvetage | `emergency=life_ring` |

### object: vehicles

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `car` | Car | Voiture |  |
| `pickup` | Pickup | Pick-up |  |
| `hatchback` | Hatchback | Voiture compacte |  |
| `suv` | SUV | SUV |  |
| `sedan` | Sedan | Berline |  |
| `taxi` | Taxi | Taxi |  |
| `film_car` | Film car | Voiture de film |  |
| `police_car` | Police car | Voiture de police |  |
| `ambulance` | Ambulance | Ambulance |  |
| `fire_engine` | Fire engine | Camion de pompiers |  |
| `bus` | Bus | Bus |  |
| `semi_trailer` | Semi-trailer | Semi-remorque |  |
| `tanker_truck` | Tanker truck | Camion-citerne |  |
| `broadcast_truck` | Broadcast truck | Camion régie |  |
| `bin_lorry` | Bin lorry | Camion-poubelle |  |
| `food_truck` | Food truck | Camion-restaurant |  |
| `truck` | Truck | Camion |  |
| `van` | Van | Camionnette |  |
| `camper` | Camper | Camping-car |  |
| `caravan` | Caravan | Caravane |  |
| `trailer` | Trailer | Remorque |  |
| `motorcycle` | Motorcycle | Moto |  |
| `scooter` | Scooter | Scooter |  |
| `kick_scooter` | Kick scooter | Trottinette |  |
| `bicycle` | Bicycle | Vélo |  |
| `cargo_bike` | Cargo bike | Vélo cargo |  |
| `golf_cart` | Golf cart | Voiturette de golf |  |
| `forklift` | Forklift | Chariot élévateur |  |
| `horse_carriage` | Horse carriage | Calèche |  |

### object: aircraft

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `airliner` | Airliner | Avion de ligne |  |
| `light_aircraft` | Light aircraft | Avion léger |  |
| `private_jet` | Private jet | Jet privé |  |
| `fighter_jet` | Fighter jet | Avion de chasse |  |
| `helicopter` | Helicopter | Hélicoptère |  |
| `glider` | Glider | Planeur |  |
| `hot_air_balloon` | Hot-air balloon | Montgolfière |  |
| `jet_bridge` | Jet bridge | Passerelle d'embarquement |  |

### object: trains

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `locomotive` | Locomotive | Locomotive | `railway=locomotive` |
| `train` | Train | Train |  |
| `tram` | Tram | Tramway |  |
| `railcar` | Railcar | Wagon |  |
| `metro_train` | Metro train | Rame de métro |  |
| `cable_car` | Cable car | Cabine de téléphérique |  |
| `rail_signal` | Rail signal | Signal ferroviaire | `railway=signal` |
| `level_crossing_gate` | Level crossing gate | Barrière de passage à niveau | `railway=level_crossing` |
| `rail_buffer` | Buffer stop | Heurtoir | `railway=buffer_stop` |
| `overhead_line_mast` | Overhead line mast | Poteau de caténaire | `power=catenary_mast` |

### object: street furniture

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `terrace` | Terrace | Terrasse | `leisure=outdoor_seating` |
| `bench` | Bench | Banc | `amenity=bench` |
| `parasol` | Parasol | Parasol |  |
| `deck_chair` | Deck chair | Transat |  |
| `picnic_table` | Picnic table | Table de pique-nique | `leisure=picnic_table` |
| `street_lamp` | Street lamp | Lampadaire | `highway=street_lamp` |
| `bin` | Bin | Poubelle | `amenity=waste_basket` |
| `recycling_container` | Recycling container | Conteneur de tri | `amenity=recycling` |
| `stairs` | Stairs | Escalier |  |
| `footbridge` | Footbridge | Passerelle |  |
| `bridge` | Bridge | Pont | `man_made=bridge` |
| `gate` | Gate | Portail | `barrier=gate` |
| `fence` | Fence | Clôture | `barrier=fence` |
| `wall` | Wall | Mur | `barrier=wall` |
| `city_wall` | City wall | Rempart | `barrier=city_wall` |
| `retaining_wall` | Retaining wall | Mur de soutènement | `barrier=retaining_wall` |
| `handrail` | Handrail | Garde-corps | `barrier=handrail` |
| `bollard` | Bollard | Potelet | `barrier=bollard` |
| `kerb` | Kerb | Bordure | `barrier=kerb` |
| `guard_rail` | Guard rail | Glissière de sécurité | `barrier=guard_rail` |
| `car_park_barrier` | Car park barrier | Barrière de parking | `barrier=lift_gate` |
| `bus_shelter` | Bus shelter | Abribus | `amenity=shelter` |
| `tram_shelter` | Tram shelter | Abri de tram |  |
| `bus_bay` | Bus bay | Quai de bus |  |
| `subway_entrance` | Subway entrance | Bouche de métro | `railway=subway_entrance` |
| `truck_bay` | Truck bay | Place de poids lourd |  |
| `solar_canopy` | Solar canopy | Ombrière solaire |  |
| `market_stall` | Market stall | Étal de marché |  |
| `playground` | Playground | Aire de jeux | `leisure=playground` |
| `flagpole` | Flagpole | Mât à drapeau | `man_made=flagpole` |
| `flag` | Flag | Drapeau |  |
| `billboard` | Billboard | Panneau d'affichage | `advertising=billboard` |
| `advertising_column` | Advertising column | Colonne d'affichage | `advertising=column` |
| `outdoor_stage` | Outdoor stage | Scène en plein air |  |
| `bike_rack` | Bike rack | Arceau à vélos | `amenity=bicycle_parking` |
| `bike_sharing_station` | Bike sharing station | Station de vélos partagés | `amenity=bicycle_rental` |
| `bike_repair_station` | Bike repair station | Station de réparation de vélos | `amenity=bicycle_repair_station` |
| `charging_station` | Charging station | Borne de recharge | `amenity=charging_station` |
| `fuel_pump` | Fuel pump | Pompe à essence | `amenity=fuel` |
| `parking_meter` | Parking meter | Horodateur | `amenity=parking_tickets` |
| `post_box` | Post box | Boîte aux lettres | `amenity=post_box` |
| `phone_box` | Phone box | Cabine téléphonique | `amenity=telephone` |
| `drinking_fountain` | Drinking fountain | Fontaine à boire | `amenity=drinking_water` |
| `fire_hydrant` | Fire hydrant | Borne d'incendie | `emergency=fire_hydrant` |
| `defibrillator` | Defibrillator | Défibrillateur | `emergency=defibrillator` |
| `public_toilet` | Public toilet | Toilettes publiques | `amenity=toilets` |
| `manhole_cover` | Manhole cover | Plaque d'égout | `manhole=drain` |
| `drain_grate` | Drain grate | Grille d'évacuation | `man_made=drain` |
| `tree_grate` | Tree grate | Grille d'arbre |  |
| `clock` | Clock | Horloge | `amenity=clock` |
| `pergola` | Pergola | Pergola |  |
| `gazebo` | Gazebo | Kiosque de jardin |  |
| `awning` | Awning | Store banne |  |
| `canopy` | Canopy | Auvent |  |
| `turnstile` | Turnstile | Tourniquet | `barrier=turnstile` |
| `ticket_machine` | Ticket machine | Distributeur de billets de transport | `amenity=vending_machine` |
| `cash_machine` | Cash machine | Distributeur de billets | `amenity=atm` |
| `security_camera` | Security camera | Caméra de surveillance | `man_made=surveillance` |

### object: signs

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `road_sign` | Road sign | Panneau routier | `traffic_sign=*` |
| `traffic_light` | Traffic light | Feu tricolore | `highway=traffic_signals` |
| `street_name_sign` | Street name sign | Plaque de rue |  |
| `direction_sign` | Direction sign | Panneau de direction | `information=guidepost` |
| `info_board` | Information board | Panneau d'information | `tourism=information` |
| `map_board` | Map board | Plan affiché | `information=map` |
| `shop_sign` | Shop sign | Enseigne |  |
| `neon_sign` | Neon sign | Enseigne lumineuse |  |
| `plaque` | Plaque | Plaque commémorative | `memorial=plaque` |
| `poster` | Poster | Affiche |  |
| `banner` | Banner | Banderole |  |
| `milestone` | Milestone | Borne kilométrique | `highway=milestone` |
| `boundary_stone` | Boundary stone | Borne frontière | `historic=boundary_stone` |
| `exit_sign` | Exit sign | Panneau de sortie |  |
| `departure_board` | Departure board | Tableau des départs |  |

### object: road markings

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `crossing` | Pedestrian crossing | Passage piéton | `highway=crossing` |
| `stop_line` | Stop line | Ligne de stop |  |
| `lane_line` | Lane line | Ligne de voie |  |
| `direction_arrow` | Direction arrow | Flèche au sol |  |
| `parking_bay` | Parking bay | Place de parking | `amenity=parking_space` |
| `disabled_parking_bay` | Disabled parking bay | Place réservée aux personnes handicapées |  |
| `cycle_symbol` | Cycle symbol | Symbole vélo au sol |  |
| `start_line` | Start line | Ligne de départ |  |
| `finish_line` | Finish line | Ligne d'arrivée |  |
| `speed_bump` | Speed bump | Ralentisseur | `traffic_calming=bump` |
| `traffic_island` | Traffic island | Îlot | `traffic_calming=island` |
| `pitch_lines` | Pitch lines | Lignes de terrain |  |

### object: landmarks

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `monument` | Monument | Monument | `historic=monument` |
| `memorial` | Memorial | Mémorial | `historic=memorial` |
| `statue` | Statue | Statue | `memorial=statue` |
| `sculpture` | Sculpture | Sculpture | `artwork_type=sculpture` |
| `mural` | Mural | Fresque | `artwork_type=mural` |
| `fountain` | Fountain | Fontaine | `amenity=fountain` |
| `tomb` | Tomb | Tombe | `historic=tomb` |
| `wayside_cross` | Wayside cross | Calvaire | `historic=wayside_cross` |
| `obelisk` | Obelisk | Obélisque | `man_made=obelisk` |
| `column` | Column | Colonne |  |
| `triumphal_arch` | Triumphal arch | Arc de triomphe |  |
| `standing_stone` | Standing stone | Menhir | `historic=megalith` |
| `ruins` | Ruins | Ruines | `historic=ruins` |
| `cannon` | Cannon | Canon | `historic=cannon` |
| `well` | Well | Puits | `man_made=water_well` |
| `ferris_wheel` | Ferris wheel | Grande roue | `attraction=big_wheel` |
| `carousel` | Carousel | Manège | `attraction=carousel` |
| `roller_coaster` | Roller coaster | Montagnes russes | `attraction=roller_coaster` |
| `water_tower` | Water tower | Château d'eau | `man_made=water_tower` |
| `race_track` | Race track | Circuit | `leisure=track` |
| `observation_deck` | Observation deck | Belvédère | `tourism=viewpoint` |

### object: nature

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `tree` | Tree | Arbre | `natural=tree` |
| `tree_row` | Row of trees | Alignement d'arbres | `natural=tree_row` |
| `tree_stump` | Tree stump | Souche | `natural=tree_stump` |
| `shrub` | Shrub | Arbuste | `natural=shrub` |
| `hedge` | Hedge | Haie | `barrier=hedge` |
| `flower_bed` | Flower bed | Massif de fleurs | `landuse=flowerbed` |
| `rock` | Rock | Rocher | `natural=stone` |
| `mountain` | Mountain | Montagne | `natural=peak` |
| `cliff` | Cliff | Falaise | `natural=cliff` |
| `cave_entrance` | Cave entrance | Entrée de grotte | `natural=cave_entrance` |
| `waterfall` | Waterfall | Cascade | `waterway=waterfall` |
| `spring` | Spring | Source | `natural=spring` |
| `geyser` | Geyser | Geyser | `natural=geyser` |
| `log` | Log | Tronc couché |  |
| `reed` | Reeds | Roseaux |  |

### object: furniture

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `chair` | Chair | Chaise |  |
| `office_chair` | Office chair | Fauteuil de bureau |  |
| `stool` | Stool | Tabouret |  |
| `bar_stool` | Bar stool | Tabouret haut |  |
| `armchair` | Armchair | Fauteuil |  |
| `sofa` | Sofa | Canapé |  |
| `theatre_seat` | Theatre seat | Fauteuil de salle |  |
| `pew` | Pew | Banc d'église |  |
| `table` | Table | Table |  |
| `dining_table` | Dining table | Table à manger |  |
| `meeting_table` | Meeting table | Table de réunion |  |
| `coffee_table` | Coffee table | Table basse |  |
| `bedside_table` | Bedside table | Table de chevet |  |
| `desk` | Desk | Bureau |  |
| `bike_desk` | Bike desk | Bureau-vélo |  |
| `lab_bench` | Lab bench | Paillasse |  |
| `workbench` | Workbench | Établi |  |
| `reception_desk` | Reception desk | Accueil |  |
| `counter` | Counter | Comptoir |  |
| `display_case` | Display case | Vitrine |  |
| `shelf` | Shelf | Étagère |  |
| `bookcase` | Bookcase | Bibliothèque |  |
| `cabinet` | Cabinet | Armoire basse |  |
| `filing_cabinet` | Filing cabinet | Classeur |  |
| `wardrobe` | Wardrobe | Penderie |  |
| `chest_of_drawers` | Chest of drawers | Commode |  |
| `locker` | Locker | Casier |  |
| `coat_rack` | Coat rack | Portemanteau |  |
| `bed` | Bed | Lit |  |
| `bunk_bed` | Bunk bed | Lits superposés |  |
| `cot` | Cot | Lit de bébé |  |
| `divider` | Divider | Cloison basse |  |
| `acoustic_baffle` | Acoustic baffle | Panneau acoustique |  |
| `lectern` | Lectern | Pupitre |  |
| `fireplace` | Fireplace | Cheminée |  |

### object: lighting

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `lamp` | Lamp | Lampe |  |
| `desk_lamp` | Desk lamp | Lampe de bureau |  |
| `floor_lamp` | Floor lamp | Lampadaire de salon |  |
| `ceiling_light` | Ceiling light | Plafonnier |  |
| `chandelier` | Chandelier | Lustre |  |
| `wall_light` | Wall light | Applique |  |
| `spotlight` | Spotlight | Projecteur |  |
| `floodlight` | Floodlight | Projecteur de stade | `man_made=floodlight` |
| `light_string` | Light string | Guirlande lumineuse |  |
| `candle` | Candle | Bougie |  |

### object: decoration

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `plant` | Plant | Plante |  |
| `planter` | Planter | Jardinière | `man_made=planter` |
| `vase` | Vase | Vase |  |
| `picture_frame` | Picture frame | Cadre au mur |  |
| `mirror` | Mirror | Miroir |  |
| `curtain` | Curtain | Rideau |  |
| `blind` | Blind | Store |  |
| `rug` | Rug | Tapis |  |
| `cushion` | Cushion | Coussin |  |
| `globe` | Globe | Globe |  |
| `wall_clock` | Wall clock | Horloge murale |  |
| `stained_glass` | Stained glass | Vitrail |  |
| `trophy` | Trophy | Trophée |  |

### object: screens and devices

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `screen` | Screen | Écran |  |
| `television` | Television | Télévision |  |
| `computer` | Computer | Ordinateur |  |
| `laptop` | Laptop | Ordinateur portable |  |
| `tablet` | Tablet | Tablette |  |
| `smartphone` | Smartphone | Smartphone |  |
| `printer` | Printer | Imprimante |  |
| `projector` | Projector | Vidéoprojecteur |  |
| `loudspeaker` | Loudspeaker | Haut-parleur |  |
| `microphone` | Microphone | Micro |  |
| `camera` | Camera | Appareil photo ou caméra |  |
| `server_rack` | Server rack | Baie informatique |  |
| `control_panel` | Control panel | Tableau de commande |  |
| `arcade_cabinet` | Arcade cabinet | Borne d'arcade |  |
| `vending_machine` | Vending machine | Distributeur automatique | `amenity=vending_machine` |
| `cash_register` | Cash register | Caisse |  |

### object: kitchen and tableware

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `kitchen_unit` | Kitchen unit | Meuble de cuisine |  |
| `kitchen_island` | Kitchen island | Îlot de cuisine |  |
| `sink` | Sink | Évier |  |
| `cooker` | Cooker | Cuisinière |  |
| `oven` | Oven | Four |  |
| `extractor_hood` | Extractor hood | Hotte |  |
| `fridge` | Fridge | Réfrigérateur |  |
| `freezer` | Freezer | Congélateur |  |
| `dishwasher` | Dishwasher | Lave-vaisselle |  |
| `microwave` | Microwave | Micro-ondes |  |
| `coffee_machine` | Coffee machine | Machine à café |  |
| `plate` | Plate | Assiette |  |
| `cup` | Cup | Gobelet |  |
| `bottle` | Bottle | Bouteille |  |
| `glassware` | Glassware | Verrerie |  |
| `pan` | Pan | Casserole |  |
| `food` | Food | Nourriture |  |
| `barbecue` | Barbecue | Barbecue | `amenity=bbq` |

### object: bathroom and laundry

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `toilet` | Toilet | Toilettes |  |
| `urinal` | Urinal | Urinoir |  |
| `washbasin` | Washbasin | Lavabo |  |
| `shower` | Shower | Douche | `amenity=shower` |
| `bathtub` | Bathtub | Baignoire |  |
| `hand_dryer` | Hand dryer | Sèche-mains |  |
| `towel_rail` | Towel rail | Porte-serviettes |  |
| `washing_machine` | Washing machine | Lave-linge |  |
| `tumble_dryer` | Tumble dryer | Sèche-linge |  |

### object: building equipment

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `chimney` | Chimney | Cheminée de toit | `man_made=chimney` |
| `antenna` | Antenna | Antenne | `man_made=antenna` |
| `satellite_dish` | Satellite dish | Parabole |  |
| `solar_panel` | Solar panel | Panneau solaire | `generator:source=solar` |
| `air_conditioner` | Air conditioner | Climatiseur |  |
| `ventilation_duct` | Ventilation duct | Gaine de ventilation |  |
| `radiator` | Radiator | Radiateur |  |
| `water_heater` | Water heater | Chauffe-eau |  |
| `water_tank` | Water tank | Citerne d'eau |  |
| `gutter` | Gutter | Gouttière |  |
| `pipe` | Pipe | Tuyau |  |
| `fire_escape` | Fire escape | Escalier de secours |  |
| `fire_extinguisher` | Fire extinguisher | Extincteur | `emergency=fire_extinguisher` |
| `fire_hose` | Fire hose | Lance à incendie | `emergency=fire_hose` |
| `smoke_detector` | Smoke detector | Détecteur de fumée |  |
| `switchboard` | Switchboard | Tableau électrique |  |
| `socket` | Socket | Prise de courant |  |
| `light_switch` | Light switch | Interrupteur |  |
| `doorbell` | Doorbell | Sonnette |  |
| `letterbox` | Letterbox | Boîte aux lettres d'immeuble |  |
| `bell` | Bell | Cloche |  |
| `weather_vane` | Weather vane | Girouette |  |

### object: containers and storage

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `box` | Box | Boîte |  |
| `crate` | Crate | Caisse en bois |  |
| `barrel` | Barrel | Tonneau |  |
| `pallet` | Pallet | Palette |  |
| `pallet_rack` | Pallet rack | Rayonnage à palettes |  |
| `shipping_container` | Shipping container | Conteneur maritime | `building=container` |
| `basket` | Basket | Panier |  |
| `bucket` | Bucket | Seau |  |
| `bag` | Bag | Sac |  |
| `sack` | Sack | Sac de vrac |  |
| `trolley` | Trolley | Chariot |  |
| `storage_tank` | Storage tank | Réservoir | `man_made=storage_tank` |
| `silo` | Silo | Silo | `man_made=silo` |
| `safe` | Safe | Coffre-fort |  |

### object: carried and personal things

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `suitcase` | Suitcase | Valise |  |
| `briefcase` | Briefcase | Mallette |  |
| `backpack` | Backpack | Sac à dos |  |
| `handbag` | Handbag | Sac à main |  |
| `tote_bag` | Tote bag | Cabas |  |
| `umbrella` | Umbrella | Parapluie |  |
| `book` | Book | Livre |  |
| `newspaper` | Newspaper | Journal |  |
| `notebook` | Notebook | Carnet |  |
| `pen` | Pen | Stylo |  |
| `keys` | Keys | Clés |  |
| `hat` | Hat | Chapeau |  |
| `helmet` | Helmet | Casque |  |
| `glasses` | Glasses | Lunettes |  |
| `clothes` | Clothes | Vêtements |  |
| `shoes` | Shoes | Chaussures |  |
| `towel` | Towel | Serviette |  |
| `toy` | Toy | Jouet |  |
| `wheelchair` | Wheelchair | Fauteuil roulant |  |
| `pushchair` | Pushchair | Poussette |  |
| `walking_stick` | Walking stick | Canne |  |

### object: school and office

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `whiteboard` | Whiteboard | Tableau blanc |  |
| `menu_board` | Menu board | Ardoise de menu |  |
| `blackboard` | Blackboard | Tableau noir |  |
| `flip_chart` | Flip chart | Tableau de papier |  |
| `notice_board` | Notice board | Panneau d'affichage intérieur |  |
| `school_desk` | School desk | Table d'écolier |  |
| `photocopier` | Photocopier | Photocopieur |  |
| `paper_stack` | Stack of paper | Pile de papiers |  |

### object: shop fittings

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `gondola_shelf` | Shop shelf | Gondole |  |
| `clothes_rail` | Clothes rail | Portant |  |
| `mannequin` | Mannequin | Mannequin |  |
| `fitting_room` | Fitting room | Cabine d'essayage |  |
| `shopping_trolley` | Shopping trolley | Caddie |  |
| `shopping_basket` | Shopping basket | Panier de courses |  |
| `self_checkout` | Self-checkout | Caisse automatique |  |
| `rope_barrier` | Rope barrier | Poteau à corde |  |

### object: sports equipment

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `football_goal` | Football goal | But de football |  |
| `basketball_hoop` | Basketball hoop | Panier de basket |  |
| `rugby_posts` | Rugby posts | Poteaux de rugby |  |
| `tennis_net` | Tennis net | Filet de tennis |  |
| `volleyball_net` | Volleyball net | Filet de volley |  |
| `table_tennis_table` | Table tennis table | Table de ping-pong |  |
| `scoreboard` | Scoreboard | Tableau de score |  |
| `grandstand` | Grandstand | Tribune | `building=grandstand` |
| `bleachers` | Bleachers | Gradins | `leisure=bleachers` |
| `dugout` | Dugout | Banc de touche |  |
| `hurdle` | Hurdle | Haie d'athlétisme |  |
| `high_jump_mat` | High jump mat | Tapis de saut en hauteur |  |
| `climbing_wall` | Climbing wall | Mur d'escalade |  |
| `climbing_hold` | Climbing hold | Prise d'escalade |  |
| `diving_board` | Diving board | Plongeoir |  |
| `starting_block` | Starting block | Plot de départ |  |
| `pool_ladder` | Pool ladder | Échelle de piscine |  |
| `treadmill` | Treadmill | Tapis de course |  |
| `exercise_bike` | Exercise bike | Vélo d'appartement |  |
| `home_trainer` | Bike trainer | Home trainer |  |
| `rowing_machine` | Rowing machine | Rameur |  |
| `weights` | Weights | Haltères |  |
| `gym_mat` | Gym mat | Tapis de gymnastique |  |
| `outdoor_gym` | Outdoor gym | Appareil de sport en plein air | `leisure=fitness_station` |
| `skate_ramp` | Skate ramp | Rampe de skate |  |
| `ski_lift_pylon` | Ski lift pylon | Pylône de remontée | `aerialway=pylon` |
| `ball` | Ball | Ballon |  |

### object: races and events

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `start_arch` | Start arch | Arche de départ |  |
| `finish_arch` | Finish arch | Arche d'arrivée |  |
| `crowd_barrier` | Crowd barrier | Barrière de course |  |
| `podium` | Podium | Podium |  |
| `timing_mat` | Timing mat | Tapis de chronométrage |  |
| `race_clock` | Race clock | Chronomètre de course |  |
| `kilometre_marker` | Kilometre marker | Panneau de kilomètre |  |
| `feed_zone_table` | Feed zone table | Table de ravitaillement |  |
| `team_tent` | Team tent | Tente d'équipe |  |
| `marquee` | Marquee | Chapiteau |  |
| `stage` | Stage | Scène |  |
| `sound_desk` | Sound desk | Console de son |  |
| `lighting_truss` | Lighting truss | Structure d'éclairage |  |
| `portable_toilet` | Portable toilet | Toilettes mobiles |  |
| `inflatable` | Inflatable | Structure gonflable |  |
| `hay_bale_protection` | Hay bale protection | Protection en paille |  |

### object: play equipment

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `swing` | Swing | Balançoire | `playground=swing` |
| `slide` | Slide | Toboggan | `playground=slide` |
| `seesaw` | Seesaw | Balançoire à bascule | `playground=seesaw` |
| `sandpit` | Sandpit | Bac à sable | `playground=sandpit` |
| `climbing_frame` | Climbing frame | Cage à grimper | `playground=climbingframe` |
| `spring_rider` | Spring rider | Jeu à ressort | `playground=springy` |
| `play_tower` | Play tower | Tour de jeu | `playground=structure` |
| `trampoline` | Trampoline | Trampoline | `playground=trampoline` |
| `zip_line` | Zip line | Tyrolienne | `playground=zipwire` |

### object: building site

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `scaffolding` | Scaffolding | Échafaudage |  |
| `tower_crane` | Tower crane | Grue à tour | `man_made=crane` |
| `excavator` | Excavator | Pelleteuse |  |
| `bulldozer` | Bulldozer | Bulldozer |  |
| `concrete_mixer` | Concrete mixer | Bétonnière |  |
| `site_cabin` | Site cabin | Bungalow de chantier |  |
| `site_fence` | Site fence | Clôture de chantier |  |
| `traffic_cone` | Traffic cone | Cône |  |
| `road_barrier` | Road barrier | Barrière de chantier | `barrier=jersey_barrier` |
| `skip` | Skip | Benne | `amenity=waste_disposal` |
| `ladder` | Ladder | Échelle |  |
| `tool` | Tool | Outil |  |
| `wheelbarrow` | Wheelbarrow | Brouette |  |
| `brick_stack` | Stack of bricks | Pile de briques |  |

### object: farm

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `tractor` | Tractor | Tracteur |  |
| `combine_harvester` | Combine harvester | Moissonneuse |  |
| `plough` | Plough | Charrue |  |
| `hay_bale` | Hay bale | Botte de foin |  |
| `feeding_trough` | Feeding trough | Mangeoire | `amenity=feeding_place` |
| `drinking_trough` | Drinking trough | Abreuvoir | `amenity=watering_place` |
| `beehive` | Beehive | Ruche | `man_made=beehive` |
| `scarecrow` | Scarecrow | Épouvantail |  |
| `polytunnel` | Polytunnel | Serre tunnel |  |

### object: energy and networks

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `power_pylon` | Power pylon | Pylône électrique | `power=tower` |
| `power_pole` | Power pole | Poteau électrique | `power=pole` |
| `power_cable` | Power cable | Câble électrique | `power=line` |
| `transformer` | Transformer | Transformateur | `power=transformer` |
| `street_cabinet` | Street cabinet | Armoire de rue | `man_made=street_cabinet` |
| `wind_turbine` | Wind turbine | Éolienne | `generator:source=wind` |
| `generator` | Generator | Groupe électrogène | `power=generator` |
| `windmill` | Windmill | Moulin à vent | `man_made=windmill` |
| `water_wheel` | Water wheel | Roue à eau | `man_made=watermill` |
| `communication_mast` | Communication mast | Pylône de télécommunication | `man_made=mast` |
| `pipeline` | Pipeline | Canalisation | `man_made=pipeline` |
| `gasometer` | Gasometer | Gazomètre | `man_made=gasometer` |

### object: machines

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `machine` | Machine | Machine |  |
| `machine_tool` | Machine tool | Machine-outil |  |
| `conveyor_belt` | Conveyor belt | Tapis roulant industriel |  |
| `robot_arm` | Robot arm | Bras robotisé |  |
| `overhead_crane` | Overhead crane | Pont roulant |  |
| `gantry_crane` | Gantry crane | Portique | `man_made=gantry_crane` |
| `furnace` | Furnace | Fourneau |  |
| `baggage_carousel` | Baggage carousel | Tapis à bagages |  |
| `security_gate` | Security gate | Portique de sécurité |  |
| `xray_scanner` | X-ray scanner | Scanner à rayons X |  |

### object: health and laboratory

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `hospital_bed` | Hospital bed | Lit d'hôpital |  |
| `examination_table` | Examination table | Table d'examen |  |
| `stretcher` | Stretcher | Brancard |  |
| `medical_monitor` | Medical monitor | Moniteur médical |  |
| `drip_stand` | Drip stand | Pied à perfusion |  |
| `first_aid_kit` | First aid kit | Trousse de secours |  |
| `microscope` | Microscope | Microscope |  |
| `fume_hood` | Fume hood | Hotte de laboratoire |  |
| `telescope` | Telescope | Télescope | `man_made=telescope` |

### object: worship

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `altar` | Altar | Autel |  |
| `pulpit` | Pulpit | Chaire |  |
| `baptismal_font` | Baptismal font | Fonts baptismaux |  |
| `pipe_organ` | Pipe organ | Orgue |  |
| `crucifix` | Crucifix | Crucifix |  |
| `shrine` | Shrine | Petit sanctuaire | `historic=wayside_shrine` |
| `minbar` | Minbar | Minbar |  |

### object: music and museum

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `piano` | Piano | Piano |  |
| `drum_kit` | Drum kit | Batterie |  |
| `guitar` | Guitar | Guitare |  |
| `painting` | Painting | Tableau peint |  |
| `exhibit` | Exhibit | Pièce exposée |  |
| `pedestal` | Pedestal | Socle |  |
| `audio_guide` | Audio guide | Audioguide |  |
| `skeleton` | Skeleton | Squelette |  |

## building

What a building is. Field: `buildings[].kind`.

### building: everyday buildings

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `building` | Building | Bâtiment | `building=yes` |
| `house` | House | Maison | `building=house` |
| `hotel` | Hotel | Hôtel | `building=hotel` |
| `restaurant` | Restaurant | Restaurant | `amenity=restaurant` |
| `cafe` | Café | Café | `amenity=cafe` |
| `bar` | Bar | Bar | `amenity=bar` |
| `shop` | Shop | Boutique | `building=retail` |
| `kiosk` | Kiosk | Kiosque | `building=kiosk` |
| `harbour_office` | Harbour office | Capitainerie | `seamark:building:function=harbour_master` |
| `boathouse` | Boathouse | Hangar à bateaux | `building=boathouse` |
| `beach_club` | Beach club | Club de plage | `leisure=beach_resort` |
| `hut` | Hut | Cabane | `building=hut` |
| `rental_office` | Rental office | Agence de location |  |
| `ticket_office` | Ticket office | Billetterie |  |
| `hangar` | Hangar | Hangar | `building=hangar` |
| `film_stage` | Film stage | Plateau de tournage |  |
| `warehouse` | Warehouse | Entrepôt | `building=warehouse` |
| `parking_garage` | Parking garage | Parking à étages | `building=parking` |
| `tower` | Tower | Tour | `building=tower` |
| `airport_terminal` | Airport terminal | Terminal d'aéroport | `aeroway=terminal` |
| `control_tower` | Control tower | Tour de contrôle | `aeroway=control_tower` |
| `church` | Church | Église | `building=church` |
| `saloon` | Saloon | Saloon |  |
| `building_group` | Group of buildings | Groupe de bâtiments |  |
| `film_set` | Film set | Décor de façades |  |
| `triumphal_arch` | Triumphal arch | Arc de triomphe | `building=triumphal_arch` |
| `archway` | Archway | Passage voûté |  |

### building: housing

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `apartments` | Apartment building | Immeuble de logements | `building=apartments` |
| `detached_house` | Detached house | Maison individuelle | `building=detached` |
| `semi_detached_house` | Semi-detached house | Maison jumelée | `building=semidetached_house` |
| `terraced_house` | Terraced house | Maison mitoyenne | `building=terrace` |
| `villa` | Villa | Villa | `building=villa` |
| `bungalow` | Bungalow | Maison de plain-pied | `building=bungalow` |
| `farmhouse` | Farmhouse | Maison de ferme | `building=farm` |
| `cabin` | Cabin | Chalet | `building=cabin` |
| `houseboat` | Houseboat | Maison flottante | `building=houseboat` |
| `dormitory` | Student residence | Résidence étudiante | `building=dormitory` |
| `retirement_home` | Retirement home | Maison de retraite | `social_facility=nursing_home` |
| `garage` | Garage | Garage | `building=garage` |
| `shed` | Shed | Abri de jardin | `building=shed` |
| `hostel` | Hostel | Auberge de jeunesse | `tourism=hostel` |

### building: work and trade

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `office_building` | Office building | Immeuble de bureaux | `building=office` |
| `skyscraper` | Skyscraper | Gratte-ciel |  |
| `shopping_centre` | Shopping centre | Centre commercial | `shop=mall` |
| `supermarket` | Supermarket | Supermarché | `building=supermarket` |
| `department_store` | Department store | Grand magasin | `shop=department_store` |
| `market_hall` | Market hall | Halle de marché | `amenity=marketplace` |
| `bakery` | Bakery | Boulangerie | `shop=bakery` |
| `bank` | Bank | Banque | `amenity=bank` |
| `fuel_station` | Fuel station | Station-service | `amenity=fuel` |
| `car_repair` | Car repair | Garage automobile | `shop=car_repair` |
| `bike_shop` | Bike shop | Magasin de vélos | `shop=bicycle` |
| `nightclub` | Nightclub | Boîte de nuit | `amenity=nightclub` |
| `workshop` | Workshop | Atelier | `building=industrial` |
| `factory` | Factory | Usine | `building=manufacture` |
| `data_centre` | Data centre | Centre de données | `telecom=data_center` |
| `logistics_centre` | Logistics centre | Plateforme logistique |  |

### building: public services

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `town_hall` | Town hall | Mairie | `amenity=townhall` |
| `government_building` | Government building | Bâtiment administratif | `building=government` |
| `courthouse` | Courthouse | Tribunal | `amenity=courthouse` |
| `police_station` | Police station | Commissariat | `amenity=police` |
| `fire_station` | Fire station | Caserne de pompiers | `amenity=fire_station` |
| `prison` | Prison | Prison | `amenity=prison` |
| `post_office` | Post office | Bureau de poste | `amenity=post_office` |
| `community_centre` | Community centre | Salle communale | `amenity=community_centre` |
| `embassy` | Embassy | Ambassade | `office=diplomatic` |
| `tourist_office` | Tourist office | Office de tourisme | `information=office` |
| `customs_post` | Customs post | Poste de douane | `barrier=border_control` |
| `barracks` | Barracks | Caserne | `building=barracks` |
| `hospital` | Hospital | Hôpital | `building=hospital` |
| `clinic` | Clinic | Clinique | `amenity=clinic` |
| `pharmacy` | Pharmacy | Pharmacie | `amenity=pharmacy` |
| `nursery` | Nursery | Crèche | `amenity=childcare` |
| `school` | School | École | `building=school` |
| `university` | University | Université | `building=university` |
| `library` | Library | Bibliothèque | `amenity=library` |
| `laboratory` | Laboratory | Laboratoire |  |

### building: culture and leisure

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `museum` | Museum | Musée | `tourism=museum` |
| `gallery` | Gallery | Galerie | `tourism=gallery` |
| `theatre` | Theatre | Théâtre | `amenity=theatre` |
| `opera_house` | Opera house | Opéra | `theatre:type=opera_house` |
| `cinema` | Cinema | Cinéma | `amenity=cinema` |
| `concert_hall` | Concert hall | Salle de concert | `theatre:type=concert_hall` |
| `exhibition_centre` | Exhibition centre | Parc des expositions | `amenity=exhibition_centre` |
| `casino` | Casino | Casino | `amenity=casino` |
| `aquarium` | Aquarium | Aquarium | `tourism=aquarium` |
| `planetarium` | Planetarium | Planétarium | `amenity=planetarium` |
| `observatory` | Observatory | Observatoire | `man_made=observatory` |
| `greenhouse` | Greenhouse | Serre | `building=greenhouse` |
| `bandstand` | Bandstand | Kiosque à musique | `building=bandstand` |
| `pavilion` | Pavilion | Pavillon | `building=pavilion` |

### building: sport

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `stadium` | Stadium | Stade | `building=stadium` |
| `arena` | Arena | Salle omnisports |  |
| `sports_hall` | Sports hall | Gymnase | `building=sports_hall` |
| `velodrome` | Velodrome | Vélodrome |  |
| `indoor_pool` | Indoor pool | Piscine couverte | `building=sports_centre` |
| `ice_rink` | Ice rink | Patinoire | `leisure=ice_rink` |
| `gym` | Gym | Salle de sport | `leisure=fitness_centre` |
| `clubhouse` | Clubhouse | Club-house | `building=clubhouse` |
| `bullring` | Bullring | Arènes | `leisure=bullring` |
| `riding_hall` | Riding hall | Manège équestre | `building=riding_hall` |

### building: religion

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `cathedral` | Cathedral | Cathédrale | `building=cathedral` |
| `basilica` | Basilica | Basilique | `building=basilica` |
| `chapel` | Chapel | Chapelle | `building=chapel` |
| `monastery` | Monastery | Monastère | `building=monastery` |
| `mosque` | Mosque | Mosquée | `building=mosque` |
| `synagogue` | Synagogue | Synagogue | `building=synagogue` |
| `temple` | Temple | Temple | `building=temple` |
| `shrine` | Shrine | Sanctuaire | `building=shrine` |
| `crematorium` | Crematorium | Crématorium | `amenity=crematorium` |

### building: transport

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `railway_station` | Railway station | Gare | `building=train_station` |
| `metro_station` | Metro station | Station de métro | `station=subway` |
| `bus_station` | Bus station | Gare routière | `amenity=bus_station` |
| `ferry_terminal` | Ferry terminal | Gare maritime | `amenity=ferry_terminal` |
| `train_shed` | Train shed | Halle de gare |  |
| `depot` | Depot | Dépôt de véhicules | `building=transportation` |
| `toll_booth` | Toll booth | Péage | `barrier=toll_booth` |
| `signal_box` | Signal box | Poste d'aiguillage | `railway=signal_box` |
| `cable_car_station` | Cable car station | Gare de téléphérique | `aerialway=station` |

### building: industry and farm

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `power_plant` | Power plant | Centrale électrique | `power=plant` |
| `substation` | Substation | Poste électrique | `power=substation` |
| `water_works` | Water works | Usine d'eau potable | `man_made=water_works` |
| `pumping_station` | Pumping station | Station de pompage | `man_made=pumping_station` |
| `brewery` | Brewery | Brasserie (fabrique) | `craft=brewery` |
| `winery` | Winery | Cave viticole | `craft=winery` |
| `mill` | Mill | Moulin | `man_made=watermill` |
| `barn` | Barn | Grange | `building=barn` |
| `stable` | Stable | Écurie | `building=stable` |
| `cowshed` | Cowshed | Étable | `building=cowshed` |
| `farm_shed` | Farm shed | Hangar agricole | `building=farm_auxiliary` |

### building: historic

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `castle` | Castle | Château fort | `historic=castle` |
| `memorial` | Memorial one can walk in | Mémorial où l'on entre |  |
| `palace` | Palace | Palais | `building=palace` |
| `manor` | Manor | Manoir | `historic=manor` |
| `fort` | Fort | Fort | `historic=fort` |
| `city_gate` | City gate | Porte de ville | `historic=city_gate` |
| `belfry` | Belfry | Beffroi |  |
| `bunker` | Bunker | Bunker | `building=bunker` |
| `ruined_building` | Ruined building | Bâtiment en ruine | `building=ruins` |
| `roman_theatre` | Roman theatre | Théâtre antique |  |
| `pyramid` | Pyramid | Pyramide |  |

## area

What a piece of ground is. Field: `areas[].kind`.

### area: laid-out ground

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `beach` | Beach | Plage | `natural=beach` |
| `sand` | Sand | Étendue de sable | `natural=sand` |
| `promenade` | Promenade | Promenade |  |
| `square` | Square | Place | `place=square` |
| `park` | Park | Parc | `leisure=park` |
| `garden` | Garden | Jardin | `leisure=garden` |
| `car_park` | Car park | Parking | `amenity=parking` |
| `sports_pitch` | Sports pitch | Terrain de sport | `leisure=pitch` |
| `golf_course` | Golf course | Golf | `leisure=golf_course` |
| `swimming_pool` | Swimming pool | Piscine | `leisure=swimming_pool` |
| `cemetery` | Cemetery | Cimetière | `landuse=cemetery` |
| `runway` | Runway | Piste d'aéroport | `aeroway=runway` |
| `apron` | Apron | Tarmac | `aeroway=apron` |
| `taxiway` | Taxiway | Voie de circulation d'avions | `aeroway=taxiway` |
| `helipad` | Helipad | Hélisurface | `aeroway=helipad` |
| `pedestrian_area` | Pedestrian area | Zone piétonne | `highway=pedestrian` |
| `sidewalk` | Sidewalk | Trottoir | `area:highway=footway` |
| `road` | Road surface | Chaussée | `area:highway=*` |
| `courtyard` | Courtyard | Cour |  |
| `playground` | Playground | Aire de jeux | `leisure=playground` |
| `schoolyard` | Schoolyard | Cour d'école |  |
| `running_track` | Running track | Piste d'athlétisme | `leisure=track` |
| `skatepark` | Skatepark | Skatepark | `sport=skateboard` |
| `dog_park` | Dog park | Parc à chiens | `leisure=dog_park` |
| `camp_site` | Camp site | Camping | `tourism=camp_site` |
| `fairground` | Fairground | Champ de foire | `landuse=fairground` |
| `platform` | Platform | Quai de gare | `railway=platform` |
| `marina` | Marina | Port de plaisance | `leisure=marina` |
| `festival_ground` | Festival ground | Terrain d'événement |  |

### area: land use

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `block` | City block | Îlot de ville |  |
| `residential_area` | Residential area | Zone d'habitation | `landuse=residential` |
| `commercial_area` | Commercial area | Zone commerciale | `landuse=retail` |
| `industrial_area` | Industrial area | Zone industrielle | `landuse=industrial` |
| `yard` | Yard | Cour de service |  |
| `railway_yard` | Railway yard | Emprise ferroviaire | `landuse=railway` |
| `construction_site` | Construction site | Chantier | `landuse=construction` |
| `wasteland` | Wasteland | Friche | `landuse=brownfield` |
| `quarry` | Quarry | Carrière | `landuse=quarry` |
| `landfill` | Landfill | Décharge | `landuse=landfill` |
| `military_area` | Military area | Zone militaire | `landuse=military` |
| `farmyard` | Farmyard | Cour de ferme | `landuse=farmyard` |
| `orchard` | Orchard | Verger | `landuse=orchard` |
| `vineyard` | Vineyard | Vigne | `landuse=vineyard` |
| `allotments` | Allotments | Jardins familiaux | `landuse=allotments` |
| `solar_farm` | Solar farm | Parc solaire | `plant:source=solar` |
| `underground_area` | Underground area | Zone souterraine |  |

### area: natural ground

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `forest` | Forest | Forêt | `landuse=forest` |
| `wood` | Wood | Bois | `natural=wood` |
| `meadow` | Meadow | Prairie | `landuse=meadow` |
| `grass` | Grass | Pelouse | `landuse=grass` |
| `field` | Field | Champ | `landuse=farmland` |
| `scrub` | Scrub | Broussailles | `natural=scrub` |
| `heath` | Heath | Lande | `natural=heath` |
| `rocky_ground` | Rocky ground | Sol rocheux | `natural=bare_rock` |
| `scree` | Scree | Éboulis | `natural=scree` |
| `gravel_ground` | Gravel ground | Étendue de gravier | `natural=shingle` |
| `desert` | Desert | Désert | `natural=desert` |
| `dune` | Dune | Dune | `natural=dune` |
| `snow` | Snow | Étendue de neige | `natural=snow` |
| `glacier` | Glacier | Glacier | `natural=glacier` |
| `lava` | Lava | Lave |  |
| `canyon` | Canyon | Canyon | `natural=gorge` |
| `crater` | Crater | Cratère | `natural=crater` |
| `plateau` | Plateau | Plateau | `natural=plateau` |

### area: water

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `water` | Body of water | Plan d'eau | `natural=water` |
| `sea` | Sea | Mer |  |
| `ocean` | Ocean | Océan |  |
| `lake` | Lake | Lac | `water=lake` |
| `pond` | Pond | Étang | `water=pond` |
| `river` | River | Rivière | `water=river` |
| `canal` | Canal | Canal | `water=canal` |
| `basin` | Basin | Bassin | `landuse=basin` |
| `reservoir` | Reservoir | Retenue d'eau | `water=reservoir` |
| `swamp` | Swamp | Marais | `natural=wetland` |
| `mudflat` | Mudflat | Vasière | `wetland=tidalflat` |
| `harbour_basin` | Harbour basin | Bassin de port | `water=harbour` |
| `fountain_basin` | Fountain basin | Bassin de fontaine |  |

## way

What a way is. Field: `ways[].kind`.

### way: streets and roads

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `motorway` | Motorway | Autoroute | `highway=motorway` |
| `main_road` | Main road | Grande route | `highway=primary` |
| `avenue` | Avenue | Avenue |  |
| `street` | Street | Rue | `highway=residential` |
| `lane` | Lane | Petite rue | `highway=living_street` |
| `alley` | Alley | Ruelle | `service=alley` |
| `service_road` | Service road | Voie de service | `highway=service` |
| `driveway` | Driveway | Allée carrossable | `service=driveway` |
| `roundabout` | Roundabout | Rond-point | `junction=roundabout` |
| `pedestrian_street` | Pedestrian street | Rue piétonne | `highway=pedestrian` |
| `track` | Track | Chemin d'exploitation | `highway=track` |

### way: paths

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `path` | Path | Chemin | `highway=path` |
| `footway` | Footway | Allée piétonne | `highway=footway` |
| `sidewalk` | Sidewalk | Trottoir | `footway=sidewalk` |
| `crosswalk` | Crosswalk | Traversée piétonne | `footway=crossing` |
| `cycle_path` | Cycle path | Piste cyclable | `highway=cycleway` |
| `bridleway` | Bridleway | Piste cavalière | `highway=bridleway` |
| `steps` | Steps | Marches | `highway=steps` |
| `boardwalk` | Boardwalk | Chemin en planches | `bridge=boardwalk` |
| `mountain_bike_trail` | Mountain bike trail | Sentier de VTT | `route=mtb` |
| `hiking_trail` | Hiking trail | Sentier de randonnée | `route=hiking` |
| `corridor` | Corridor | Couloir public | `highway=corridor` |

### way: rails and cables

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `rail` | Railway | Voie ferrée | `railway=rail` |
| `tram_line` | Tram line | Ligne de tram | `railway=tram` |
| `metro_line` | Metro line | Ligne de métro | `railway=subway` |
| `light_rail` | Light rail | Métro léger | `railway=light_rail` |
| `funicular` | Funicular | Funiculaire | `railway=funicular` |
| `monorail` | Monorail | Monorail | `railway=monorail` |
| `cable` | Aerial cable | Téléphérique | `aerialway=cable_car` |
| `chairlift` | Chairlift | Télésiège | `aerialway=chair_lift` |
| `tube` | Tube | Tube de transport |  |
| `bus_line` | Bus line | Ligne de bus | `route=bus` |

### way: waterways

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `river` | River | Rivière | `waterway=river` |
| `stream` | Stream | Ruisseau | `waterway=stream` |
| `canal` | Canal | Canal | `waterway=canal` |
| `ditch` | Ditch | Fossé | `waterway=ditch` |
| `ferry_line` | Ferry line | Ligne de ferry | `route=ferry` |

### way: sport

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `racetrack` | Race track | Piste de course | `highway=raceway` |
| `ski_run` | Ski run | Piste de ski | `piste:type=downhill` |
| `cross_country_ski_track` | Cross-country ski track | Piste de ski de fond | `piste:type=nordic` |
| `pump_track` | Pump track | Pumptrack | `cycling=pump_track` |
| `taxiway` | Taxiway | Voie de circulation d'avions | `aeroway=taxiway` |

## surface

What the ground is made of. Field: `surface`.

### surface: paved

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `asphalt` | Asphalt | Bitume | `surface=asphalt` |
| `concrete` | Concrete | Béton | `surface=concrete` |
| `paving_stones` | Paving stones | Dalles | `surface=paving_stones` |
| `cobble` | Cobblestones | Pavés | `surface=sett` |
| `stone_slab` | Stone slabs | Dalles de pierre |  |
| `brick` | Brick paving | Briques au sol | `surface=bricks` |
| `tiles` | Tiles | Carrelage | `surface=tiles` |
| `wood` | Wooden deck | Plancher extérieur | `surface=wood` |
| `metal_grid` | Metal grid | Caillebotis | `surface=metal_grid` |
| `rubber` | Rubber | Sol souple | `surface=rubber` |

### surface: unpaved

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `gravel` | Gravel | Gravier | `surface=gravel` |
| `fine_gravel` | Fine gravel | Gravillon | `surface=fine_gravel` |
| `compacted` | Compacted ground | Stabilisé | `surface=compacted` |
| `dirt` | Dirt | Terre | `surface=dirt` |
| `mud` | Mud | Boue | `surface=mud` |
| `sand` | Sand | Sable | `surface=sand` |
| `grass` | Grass | Herbe | `surface=grass` |
| `woodchips` | Wood chips | Copeaux de bois | `surface=woodchips` |
| `rock` | Rock | Roche | `surface=rock` |
| `snow` | Snow | Neige | `surface=snow` |
| `ice` | Ice | Glace | `surface=ice` |

### surface: sport

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `artificial_turf` | Artificial turf | Gazon synthétique | `surface=artificial_turf` |
| `clay` | Clay | Terre battue | `surface=clay` |
| `hard_court` | Hard court | Court en dur | `surface=acrylic` |
| `tartan` | Athletics track | Piste synthétique | `surface=tartan` |
| `parquet` | Parquet | Parquet |  |

## room

What a room is. Field: `rooms[].kind`.

### room: moving around

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `entrance_hall` | Entrance hall | Hall d'entrée |  |
| `lobby` | Lobby | Hall |  |
| `corridor` | Corridor | Couloir | `indoor=corridor` |
| `landing` | Landing | Palier |  |
| `stairwell` | Stairwell | Cage d'escalier | `stairs=yes` |
| `lift_shaft` | Lift shaft | Gaine d'ascenseur | `highway=elevator` |
| `airlock` | Airlock | Sas |  |
| `atrium` | Atrium | Atrium |  |
| `concourse` | Concourse | Grand hall de gare |  |

### room: home

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `room` | Room | Pièce | `indoor=room` |
| `living_room` | Living room | Salon |  |
| `dining_room` | Dining room | Salle à manger |  |
| `kitchen` | Kitchen | Cuisine | `room=kitchen` |
| `bedroom` | Bedroom | Chambre |  |
| `bathroom` | Bathroom | Salle de bain | `room=bathroom` |
| `toilets` | Toilets | Toilettes | `amenity=toilets` |
| `dressing_room` | Dressing room | Dressing |  |
| `laundry_room` | Laundry room | Buanderie |  |
| `cellar` | Cellar | Cave |  |
| `attic` | Attic | Grenier |  |
| `garage` | Garage | Garage |  |
| `balcony` | Balcony | Balcon |  |
| `terrace` | Terrace | Terrasse |  |
| `veranda` | Veranda | Véranda |  |

### room: work and study

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `office` | Office | Bureau | `room=office` |
| `open_space` | Open-plan office | Plateau de bureaux |  |
| `meeting_room` | Meeting room | Salle de réunion | `room=conference` |
| `classroom` | Classroom | Salle de cours | `room=class` |
| `lecture_hall` | Lecture hall | Amphithéâtre | `room=auditorium` |
| `computer_room` | Computer room | Salle informatique | `room=computer` |
| `laboratory` | Laboratory | Laboratoire | `room=laboratory` |
| `library` | Library | Bibliothèque | `room=library` |
| `workshop` | Workshop | Atelier | `room=workshop` |
| `print_room` | Print room | Local copieur | `room=printer` |
| `staff_room` | Staff room | Salle du personnel |  |
| `break_room` | Break room | Salle de pause |  |
| `control_room` | Control room | Salle de contrôle |  |
| `server_room` | Server room | Salle des serveurs |  |

### room: public rooms

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `reception` | Reception | Accueil | `room=reception` |
| `waiting_room` | Waiting room | Salle d'attente | `room=waiting` |
| `shop` | Shop | Boutique | `room=shop` |
| `restaurant` | Restaurant | Salle de restaurant | `room=restaurant` |
| `cafe` | Café | Café |  |
| `bar` | Bar | Bar | `room=bar` |
| `canteen` | Canteen | Cantine |  |
| `exhibition_room` | Exhibition room | Salle d'exposition | `room=exhibition` |
| `auditorium` | Auditorium | Auditorium |  |
| `stage` | Stage | Scène |  |
| `backstage` | Backstage | Coulisses |  |
| `cinema` | Cinema room | Salle de cinéma |  |
| `ballroom` | Ballroom | Salle de bal |  |
| `hotel_room` | Hotel room | Chambre d'hôtel |  |
| `prayer_room` | Prayer room | Salle de prière |  |
| `nave` | Nave | Nef |  |
| `choir` | Choir | Chœur |  |
| `aisle` | Aisle | Bas-côté |  |
| `side_chapel` | Side chapel | Chapelle latérale |  |
| `crypt` | Crypt | Crypte |  |
| `sacristy` | Sacristy | Sacristie |  |
| `courtroom` | Courtroom | Salle d'audience |  |
| `cell` | Cell | Cellule |  |

### room: health and sport

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `consulting_room` | Consulting room | Cabinet de consultation |  |
| `ward` | Ward | Chambre d'hôpital |  |
| `operating_theatre` | Operating theatre | Bloc opératoire |  |
| `changing_room` | Changing room | Vestiaire | `amenity=dressing_room` |
| `showers` | Showers | Douches | `amenity=shower` |
| `sports_room` | Sports room | Salle de sport | `room=gym` |
| `pool_hall` | Pool hall | Bassin couvert |  |
| `sauna` | Sauna | Sauna | `leisure=sauna` |

### room: service

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `storage_room` | Storage room | Réserve | `room=storage` |
| `technical_room` | Technical room | Local technique | `room=technical` |
| `electrical_room` | Electrical room | Local électrique |  |
| `boiler_room` | Boiler room | Chaufferie |  |
| `bin_room` | Bin room | Local poubelles |  |
| `bike_room` | Bike room | Local à vélos |  |
| `cleaning_room` | Cleaning room | Local d'entretien |  |
| `loading_dock` | Loading dock | Quai de chargement |  |
| `cold_room` | Cold room | Chambre froide |  |
| `locker_room` | Locker room | Consigne |  |
| `car_park_level` | Car park level | Niveau de parking |  |
| `station_platform` | Platform | Quai | `railway=platform` |
| `departure_lounge` | Departure lounge | Salle d'embarquement |  |
| `security_check` | Security check | Contrôle de sécurité |  |
| `baggage_hall` | Baggage hall | Salle des bagages |  |
| `film_stage` | Film stage | Plateau de tournage |  |

## material

What something is made of. Field: `material`.

### material: masonry

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `brick` | Brick | Brique | `building:material=brick` |
| `concrete` | Concrete | Béton | `building:material=concrete` |
| `stone` | Stone | Pierre | `building:material=stone` |
| `marble` | Marble | Marbre |  |
| `granite` | Granite | Granit |  |
| `limestone` | Limestone | Calcaire | `building:material=limestone` |
| `sandstone` | Sandstone | Grès | `building:material=sandstone` |
| `plaster` | Plaster | Enduit | `building:material=plaster` |
| `stucco` | Stucco | Stuc |  |
| `adobe` | Adobe | Terre crue | `building:material=adobe` |
| `half_timbered` | Half-timbered | Colombage | `building:material=timber_framing` |
| `terracotta` | Terracotta | Terre cuite |  |
| `ceramic` | Ceramic | Céramique |  |
| `terrazzo` | Terrazzo | Granito |  |

### material: metals

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `metal` | Metal | Métal | `building:material=metal` |
| `steel` | Steel | Acier | `building:material=steel` |
| `stainless_steel` | Stainless steel | Inox |  |
| `cast_iron` | Cast iron | Fonte |  |
| `corten` | Weathering steel | Acier patiné |  |
| `aluminium` | Aluminium | Aluminium |  |
| `copper` | Copper | Cuivre | `roof:material=copper` |
| `bronze` | Bronze | Bronze |  |
| `brass` | Brass | Laiton |  |
| `zinc` | Zinc | Zinc | `roof:material=zinc` |
| `lead` | Lead | Plomb |  |
| `gold` | Gold | Or |  |

### material: glass and plastics

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `glass` | Glass | Verre | `building:material=glass` |
| `frosted_glass` | Frosted glass | Verre dépoli |  |
| `mirror_glass` | Mirror glass | Verre miroir | `building:material=mirror` |
| `plastic` | Plastic | Plastique | `building:material=plastic` |
| `polycarbonate` | Polycarbonate | Polycarbonate |  |
| `acrylic` | Acrylic | Acrylique |  |
| `fibreglass` | Fibreglass | Fibre de verre |  |
| `rubber` | Rubber | Caoutchouc |  |

### material: wood and plants

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `wood` | Wood | Bois | `building:material=wood` |
| `plywood` | Plywood | Contreplaqué |  |
| `bamboo` | Bamboo | Bambou | `building:material=bamboo` |
| `cork` | Cork | Liège |  |
| `wicker` | Wicker | Osier |  |
| `thatch` | Thatch | Chaume | `roof:material=thatch` |
| `moss` | Moss | Mousse |  |
| `green_wall` | Plants | Végétal | `roof:material=grass` |
| `rice_paper` | Rice paper | Papier de riz |  |
| `paper` | Paper | Papier |  |
| `cardboard` | Cardboard | Carton |  |

### material: roofing

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `roof_tiles` | Roof tiles | Tuiles | `roof:material=roof_tiles` |
| `slate` | Slate | Ardoise | `roof:material=slate` |
| `bitumen` | Roofing felt | Bitume de toit | `roof:material=tar_paper` |
| `solar_roof` | Solar tiles | Tuiles solaires | `roof:material=solar_panels` |

### material: textiles and soft

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `fabric` | Fabric | Tissu |  |
| `canvas` | Canvas | Toile | `building:material=canvas` |
| `leather` | Leather | Cuir |  |
| `velvet` | Velvet | Velours |  |
| `felt` | Felt | Feutre |  |
| `carpet` | Carpet | Moquette |  |
| `linoleum` | Linoleum | Linoléum |  |
| `foam` | Foam | Mousse synthétique |  |

### material: finishes and light

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `paint` | Paint | Peinture |  |
| `wallpaper` | Wallpaper | Papier peint |  |
| `neon` | Neon | Néon |  |
| `light_panel` | Light panel | Surface lumineuse |  |
| `screen` | Screen | Surface d'écran |  |
| `water` | Water | Eau |  |
| `ice` | Ice | Glace |  |
| `earth` | Earth | Terre |  |
| `sand` | Sand | Sable |  |
| `gravel` | Gravel | Gravier |  |

## roof

What shape a roof has. Field: `roof.shape`.

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `flat` | Flat | Plat | `roof:shape=flat` |
| `gabled` | Gabled | À deux pans | `roof:shape=gabled` |
| `hipped` | Hipped | À quatre pans | `roof:shape=hipped` |
| `half_hipped` | Half-hipped | À demi-croupes | `roof:shape=half-hipped` |
| `skillion` | Single slope | À un pan | `roof:shape=skillion` |
| `pyramidal` | Pyramidal | En pyramide | `roof:shape=pyramidal` |
| `mansard` | Mansard | Mansardé | `roof:shape=mansard` |
| `gambrel` | Gambrel | À pans brisés | `roof:shape=gambrel` |
| `saltbox` | Saltbox | À pans inégaux | `roof:shape=saltbox` |
| `dome` | Dome | Dôme | `roof:shape=dome` |
| `onion` | Onion dome | Bulbe | `roof:shape=onion` |
| `cone` | Cone | Cône | `roof:shape=cone` |
| `vault` | Barrel vault | Voûte | `roof:shape=round` |
| `sawtooth` | Sawtooth | En dents de scie | `roof:shape=sawtooth` |
| `butterfly` | Butterfly | En papillon | `roof:shape=butterfly` |
| `tent` | Tent | Toile tendue |  |
| `crown` | Crown | Couronne |  |
| `none` | No roof | Sans toit |  |
| `many` | Several shapes | Plusieurs formes | `roof:shape=many` |

## form

How a building is laid out. Field: `buildings[].form`.

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `block` | Block | Bloc |  |
| `slab` | Slab | Barre |  |
| `tower` | Tower | Tour |  |
| `courtyard` | Around a courtyard | Autour d'une cour |  |
| `detached` | Detached | Isolé |  |
| `semi_detached` | Semi-detached | Jumelé |  |
| `terraced` | In a row | En bande |  |
| `l_shape` | L shape | En L |  |
| `u_shape` | U shape | En U |  |
| `t_shape` | T shape | En T |  |
| `cross_shape` | Cross shape | En croix |  |
| `round` | Round | Rond |  |
| `sheds` | Sheds | Halles accolées |  |
| `campus` | Campus | Campus |  |
| `podium_tower` | Tower on a base | Tour sur socle |  |
| `stepped` | Stepped | En gradins |  |
| `underground` | Underground | Enterré |  |

## part

What a part of a building is. Field: `buildings[].parts[].part`.

### part: volumes

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `main_body` | Main body | Corps principal |  |
| `wing` | Wing | Aile |  |
| `extension` | Extension | Extension |  |
| `tower` | Tower | Tour |  |
| `spire` | Spire | Flèche |  |
| `bell_tower` | Bell tower | Clocher |  |
| `turret` | Turret | Tourelle |  |
| `dome` | Dome | Dôme |  |
| `lantern` | Lantern | Lanterne |  |
| `penthouse` | Penthouse | Étage en retrait |  |
| `base` | Base | Socle |  |
| `porch` | Porch | Porche |  |
| `portico` | Portico | Portique |  |
| `arcade` | Arcade | Arcade |  |
| `nave` | Nave | Nef |  |
| `transept` | Transept | Transept |  |
| `apse` | Apse | Abside |  |
| `buttress` | Buttress | Contrefort |  |
| `flying_buttress` | Flying buttress | Arc-boutant |  |
| `cloister` | Cloister | Cloître |  |
| `skybridge` | Skybridge | Passerelle entre bâtiments |  |

### part: on the walls

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `facade` | Façade | Façade |  |
| `shopfront` | Shopfront | Devanture |  |
| `balcony` | Balcony | Balcon |  |
| `bay_window` | Bay window | Oriel |  |
| `loggia` | Loggia | Loggia |  |
| `cornice` | Cornice | Corniche |  |
| `pediment` | Pediment | Fronton |  |
| `column` | Column | Colonne |  |
| `pilaster` | Pilaster | Pilastre |  |
| `gable` | Gable | Pignon |  |
| `canopy` | Canopy | Auvent |  |
| `steps` | Entrance steps | Perron |  |

### part: on the roof

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `roof` | Roof | Toit |  |
| `dormer` | Dormer | Lucarne |  |
| `chimney` | Chimney | Cheminée |  |
| `parapet` | Parapet | Acrotère |  |
| `roof_terrace` | Roof terrace | Toit-terrasse |  |
| `skylight` | Skylight | Verrière |  |
| `technical_floor` | Technical floor | Étage technique |  |

## opening

What an opening is. Field: `openings[].kind`.

### opening: doors

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `door` | Door | Porte | `door=hinged` |
| `double_door` | Double door | Porte double |  |
| `sliding_door` | Sliding door | Porte coulissante | `door=sliding` |
| `automatic_door` | Automatic door | Porte automatique |  |
| `revolving_door` | Revolving door | Porte à tambour | `door=revolving` |
| `glass_door` | Glass door | Porte vitrée |  |
| `fire_door` | Fire door | Porte coupe-feu |  |
| `folding_door` | Folding door | Porte pliante | `door=folding` |
| `garage_door` | Garage door | Porte de garage | `entrance=garage` |
| `roller_shutter` | Roller shutter | Rideau métallique | `door=overhead` |
| `lift_door` | Lift door | Porte d'ascenseur |  |
| `arch` | Archway | Passage en arc |  |
| `doorway` | Opening without door | Passage sans porte | `door=no` |
| `hatch` | Hatch | Trappe |  |

### opening: windows

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `window` | Window | Fenêtre |  |
| `french_window` | French window | Porte-fenêtre |  |
| `bay` | Large glazing | Baie vitrée |  |
| `shop_window` | Shop window | Vitrine |  |
| `skylight` | Skylight | Fenêtre de toit |  |
| `rose_window` | Rose window | Rosace |  |
| `porthole` | Porthole | Hublot |  |
| `stained_glass_window` | Stained-glass window | Vitrail |  |
| `counter_window` | Counter window | Guichet |  |

## species

Which plants grow there. Field: `species`.

### species: broadleaf trees

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `broadleaf` | Broadleaf tree | Feuillu | `leaf_type=broadleaved` |
| `oak` | Oak | Chêne | `genus=Quercus` |
| `beech` | Beech | Hêtre | `genus=Fagus` |
| `birch` | Birch | Bouleau | `genus=Betula` |
| `poplar` | Poplar | Peuplier | `genus=Populus` |
| `plane` | Plane tree | Platane | `genus=Platanus` |
| `lime` | Lime tree | Tilleul | `genus=Tilia` |
| `maple` | Maple | Érable | `genus=Acer` |
| `ash` | Ash | Frêne | `genus=Fraxinus` |
| `chestnut` | Horse chestnut | Marronnier | `genus=Aesculus` |
| `sweet_chestnut` | Sweet chestnut | Châtaignier | `genus=Castanea` |
| `elm` | Elm | Orme | `genus=Ulmus` |
| `willow` | Willow | Saule | `genus=Salix` |
| `cherry` | Cherry | Cerisier | `genus=Prunus` |
| `magnolia` | Magnolia | Magnolia | `genus=Magnolia` |
| `olive` | Olive tree | Olivier | `genus=Olea` |
| `fig` | Fig tree | Figuier | `genus=Ficus` |
| `citrus` | Citrus tree | Agrume | `genus=Citrus` |
| `apple` | Apple tree | Pommier | `genus=Malus` |
| `eucalyptus` | Eucalyptus | Eucalyptus | `genus=Eucalyptus` |
| `ginkgo` | Ginkgo | Ginkgo | `genus=Ginkgo` |
| `robinia` | Robinia | Robinier | `genus=Robinia` |

### species: conifers and palms

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `conifer` | Conifer | Conifère | `leaf_type=needleleaved` |
| `pine` | Pine | Pin | `genus=Pinus` |
| `umbrella_pine` | Umbrella pine | Pin parasol | `species=Pinus pinea` |
| `spruce` | Spruce | Épicéa | `genus=Picea` |
| `fir` | Fir | Sapin | `genus=Abies` |
| `larch` | Larch | Mélèze | `genus=Larix` |
| `cedar` | Cedar | Cèdre | `genus=Cedrus` |
| `cypress` | Cypress | Cyprès | `genus=Cupressus` |
| `yew` | Yew | If | `genus=Taxus` |
| `palm` | Palm | Palmier | `leaf_type=palm` |
| `date_palm` | Date palm | Dattier | `genus=Phoenix` |
| `fan_palm` | Fan palm | Palmier éventail | `genus=Washingtonia` |

### species: low plants

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `shrub` | Shrub | Arbuste |  |
| `box_hedge` | Box | Buis | `genus=Buxus` |
| `laurel` | Laurel | Laurier | `genus=Laurus` |
| `lavender` | Lavender | Lavande | `genus=Lavandula` |
| `vine` | Vine | Vigne | `genus=Vitis` |
| `ivy` | Ivy | Lierre | `genus=Hedera` |
| `fern` | Fern | Fougère |  |
| `flowers` | Flowers | Fleurs |  |
| `cactus` | Cactus | Cactus |  |
| `wheat` | Wheat | Blé | `crop=wheat` |
| `maize` | Maize | Maïs | `crop=maize` |

## sport

Which sport is played there. Field: `sport`.

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `football` | Football | Football | `sport=soccer` |
| `rugby` | Rugby | Rugby | `sport=rugby_union` |
| `american_football` | American football | Football américain | `sport=american_football` |
| `basketball` | Basketball | Basket | `sport=basketball` |
| `handball` | Handball | Handball | `sport=handball` |
| `volleyball` | Volleyball | Volley | `sport=volleyball` |
| `beach_volleyball` | Beach volleyball | Beach-volley | `sport=beachvolleyball` |
| `tennis` | Tennis | Tennis | `sport=tennis` |
| `padel` | Padel | Padel | `sport=padel` |
| `badminton` | Badminton | Badminton | `sport=badminton` |
| `table_tennis` | Table tennis | Tennis de table | `sport=table_tennis` |
| `hockey` | Hockey | Hockey | `sport=field_hockey` |
| `ice_hockey` | Ice hockey | Hockey sur glace | `sport=ice_hockey` |
| `baseball` | Baseball | Baseball | `sport=baseball` |
| `cricket` | Cricket | Cricket | `sport=cricket` |
| `athletics` | Athletics | Athlétisme | `sport=athletics` |
| `running` | Running | Course à pied | `sport=running` |
| `road_cycling` | Road cycling | Cyclisme sur route | `sport=cycling` |
| `track_cycling` | Track cycling | Cyclisme sur piste |  |
| `mountain_biking` | Mountain biking | VTT | `sport=mtb` |
| `bmx` | BMX | BMX | `sport=bmx` |
| `cyclo_cross` | Cyclo-cross | Cyclo-cross |  |
| `triathlon` | Triathlon | Triathlon |  |
| `swimming` | Swimming | Natation | `sport=swimming` |
| `rowing` | Rowing | Aviron | `sport=rowing` |
| `sailing` | Sailing | Voile | `sport=sailing` |
| `climbing` | Climbing | Escalade | `sport=climbing` |
| `gymnastics` | Gymnastics | Gymnastique | `sport=gymnastics` |
| `skateboarding` | Skateboarding | Skateboard | `sport=skateboard` |
| `ice_skating` | Ice skating | Patinage | `sport=ice_skating` |
| `skiing` | Skiing | Ski | `sport=skiing` |
| `golf` | Golf | Golf | `sport=golf` |
| `petanque` | Pétanque | Pétanque | `sport=boules` |
| `horse_riding` | Horse riding | Équitation | `sport=equestrian` |
| `motor_racing` | Motor racing | Sport automobile | `sport=motor` |
| `fitness` | Fitness | Fitness | `sport=fitness` |
| `martial_arts` | Martial arts | Arts martiaux | `sport=martial_arts` |

## place

What kind of place it is. Field: `kind (of the place)`.

### place: towns and districts

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `city` | City | Grande ville | `place=city` |
| `town` | Town | Ville | `place=town` |
| `village` | Village | Village | `place=village` |
| `neighbourhood` | Neighbourhood | Quartier | `place=neighbourhood` |
| `old_town` | Old town | Vieille ville |  |
| `business_district` | Business district | Quartier d'affaires |  |
| `housing_estate` | Housing estate | Ensemble de logements |  |
| `campus` | Campus | Campus | `amenity=university` |
| `harbour` | Harbour | Port | `landuse=harbour` |
| `airport` | Airport | Aéroport | `aeroway=aerodrome` |
| `station` | Station | Gare | `railway=station` |
| `industrial_estate` | Industrial estate | Zone d'activité |  |

### place: open places

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `street` | Street | Rue |  |
| `square` | Square | Place | `place=square` |
| `bridge` | Bridge | Pont |  |
| `tunnel` | Tunnel | Tunnel |  |
| `quay` | Quay | Quai |  |
| `stairs` | Stairs | Escalier |  |
| `crossroads` | Crossroads | Carrefour |  |
| `park` | Park | Parc | `leisure=park` |
| `theme_park` | Theme park | Parc d'attractions | `tourism=theme_park` |
| `zoo` | Zoo | Zoo | `tourism=zoo` |
| `sport_venue` | Sports venue | Site de sport | `leisure=sports_centre` |
| `race_course` | Race course | Parcours de course |  |
| `market` | Market | Marché |  |
| `farm` | Farm | Ferme |  |
| `construction_site` | Construction site | Chantier |  |
| `cemetery` | Cemetery | Cimetière |  |
| `archaeological_site` | Archaeological site | Site archéologique | `historic=archaeological_site` |

### place: natural places

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `island` | Island | Île | `place=island` |
| `beach` | Beach | Plage |  |
| `coast` | Coast | Côte | `natural=coastline` |
| `mountain` | Mountain | Montagne |  |
| `mountain_pass` | Mountain pass | Col | `mountain_pass=yes` |
| `valley` | Valley | Vallée | `natural=valley` |
| `volcano` | Volcano | Volcan | `natural=volcano` |
| `forest` | Forest | Forêt |  |
| `desert` | Desert | Désert |  |
| `marsh` | Marsh | Marais |  |
| `lake` | Lake | Lac |  |
| `river` | River | Rivière |  |
| `cave` | Cave | Grotte |  |

### place: one building or room

| Word | English | French | OpenStreetMap |
|---|---|---|---|
| `building` | Building | Bâtiment |  |
| `vehicle` | Vehicle | Véhicule |  |
| `floor` | Floor | Étage |  |
| `room` | Room | Pièce |  |
