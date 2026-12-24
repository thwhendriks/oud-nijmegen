# G0228 Station: boom (inhoudsopgave)

De boom volgt het gebouw: hoofddelen, dan bouwdelen en ruimten zoals op de plattegrond, dan de objecten
in een ruimte, dan de onderdelen van een object. Namen volgen de tekeningen (959-3203, 3210 en verder),
met de gewone naam erbij.

**Elk onderdeel heeft een eigen dossier en een eigen issue.**
- Het **dossier** is een map met een `README.md` (of, voor het laatste niveau, één bestand) in deze map
  `boom/`. Daarin staat wat we weten: tekeningen en uitsneden, maten, foto's, waarnemingen, interpretaties,
  het model nu en open vragen.
- Het **issue** beschrijft het werk dat moet gebeuren en verwijst naar het dossier. Een object (zoals
  het Plaatskaartenbureau) is een issue; zijn onderdelen (zoals het legblad) zijn sub-issues daaronder.

Een gelinkte regel heeft al een dossier. Een regel met alleen een korte omschrijving nog niet: de planner
maakt het dossier zodra het onderdeel aan de beurt is, en zet de omschrijving daarin.

Fase, volgorde, status en impact zijn eigenschappen van een taak, geen plek in de boom. Ze staan op het
projectbord, en zolang dat er niet is in `../VOLGORDE.md`.

**Stand: concept van 21-12-2026**, uit de vergelijking van bestek 1034 (Het Utrechts Archief) met het
model op commit cb6ec1e. Bij een korte omschrijving: [fase · impact · basis]. Fase 3 = uit de tekening,
5 = detail uit foto's, 6 = materiaal en kleur. Impact H, M, L. W-nummers zijn waarnemingen; ze staan in
het dossier van het onderdeel.

"Bronnen nodig" betekent: er is nog te weinig om op te bouwen, eerst zoeken en waarnemen.

---

## [0 Algemeen](0_algemeen/)

- **[0.1 Beslispunten](0_algemeen/0.1_beslispunten.md)** (0.1.1 tot en met 0.1.8)
  - 0.1.1 Lengte hoofdgebouw: 111,9 m (959-3203) of 112,9 m (959-3205)?
  - 0.1.2 Traptoren rond of achtkant? (3203, 3205, KLM 809779)
  - 0.1.3 Links naast het risaliet één deur of twee? (3203, 3205, GN11218)
  - 0.1.4 Peil: is +1,25 op 959-3221 de bovenkant van de spoorstaaf? (3221, 3209)
  - 0.1.5 Laatste as linkervleugel: venster (3203, 3201) of deur (3205)?
  - 0.1.6 Diepte van het risaliet: 3,0 m (kapplan) of 2,3 m (GH)?
  - 0.1.7 Spantafstand perronkap: 10,00 m (constructiebladen en foto's; uitgezocht in #28)
  - 0.1.8 Ruimtenamen: 959-3203 en 959-3201 verschillen soms
- **[0.2 Bronnen](0_algemeen/0.2_bronnen.md)**
  - 0.2.1 `tekeningen.json` en leeswijzer bijwerken: 959-3207 op 80,8 px/m, 959-3201 0,93 graden gedraaid, regel "de tekening is de basis"
  - 0.2.2 Bestektekst aanvragen: Het Utrechts Archief, toegang 915, inv. 1034 (studiezaal)
  - 0.2.3 RD-punt in `gebouw.toml`: ligt in het midden van het gebouw, niet op de voorgevel
- **0.3 Materiaal en kleur**
  - 0.3.1 Bestektekst lezen en per materiaal vastleggen [6 · H · na 0.2.2]
  - 0.3.2 Atlas van C.H. Peters: bewaarde gebouwen met kleurfoto's, per materiaal [6 · H]

## [A Hoofdgebouw, buitenkant](A_buitenkant/)

- **[A1 Middenbouw](A_buitenkant/A1_middenbouw/)**
  - [A1.1 Dwarsdak met dakkapellen](A_buitenkant/A1_middenbouw/A1.1_dwarsdak_dakkapellen.md)
  - [A1.2 Zijschilden: stenen dakkapellen met puntfront](A_buitenkant/A1_middenbouw/A1.2_zijschilden_dakkapellen.md)
  - [A1.3 Zijvakken van de voorgevel: halvensters en benedenzone](A_buitenkant/A1_middenbouw/A1.3_zijvakken_voorgevel.md)
- **[A2 Middenrisaliet (de ingangspartij)](A_buitenkant/A2_middenrisaliet/)**
  - [A2.1 Diepte en penanten](A_buitenkant/A2_middenrisaliet/A2.1_diepte_en_penanten.md)
  - [A2.2 Topgevel aan het plein](A_buitenkant/A2_middenrisaliet/A2.2_topgevel_plein/)
    - [A2.2.1 Bekroning](A_buitenkant/A2_middenrisaliet/A2.2_topgevel_plein/A2.2.1_bekroning.md)
    - [A2.2.2 Dierfiguren op de schouders](A_buitenkant/A2_middenrisaliet/A2.2_topgevel_plein/A2.2.2_dierfiguren.md)
  - [A2.3 Topgevel aan het perron](A_buitenkant/A2_middenrisaliet/A2.3_topgevel_perron.md)
  - [A2.4 Rond venster met wijzerplaat](A_buitenkant/A2_middenrisaliet/A2.4_rond_venster.md)
  - [A2.5 Tochtportaal, deuren en bordessen](A_buitenkant/A2_middenrisaliet/A2.5_tochtportaal_en_bordessen.md)
- **[A3 Luifel](A_buitenkant/A3_luifel/)**
- **[A4 Traptoren](A_buitenkant/A4_traptoren/)**
  - [A4.1 Schacht met trapvensters](A_buitenkant/A4_traptoren/A4.1_schacht.md)
  - [A4.2 Klokverdieping met boogjesrand](A_buitenkant/A4_traptoren/A4.2_klokverdieping.md)
  - [A4.3 Spits](A_buitenkant/A4_traptoren/A4.3_spits.md)
  - [A4.4 Bekroning en windvaan](A_buitenkant/A4_traptoren/A4.4_bekroning.md)
- **[A5 Linkervleugel](A_buitenkant/A5_linkervleugel/)**
  - [A5.1 Vensters en deur](A_buitenkant/A5_linkervleugel/A5.1_vensters.md)
  - [A5.2 Vleugelrisaliet met topgeveltje](A_buitenkant/A5_linkervleugel/A5.2_vleugelrisaliet.md)
  - [A5.3 Dak van de linkervleugel](A_buitenkant/A5_linkervleugel/A5.3_dak.md)
- **[A6 Rechtervleugel](A_buitenkant/A6_rechtervleugel/)**
  - [A6.1 Vensters](A_buitenkant/A6_rechtervleugel/A6.1_vensters.md)
  - [A6.2 Vleugelrisaliet met topgeveltje](A_buitenkant/A6_rechtervleugel/A6.2_vleugelrisaliet.md)
  - [A6.3 Dak van de rechtervleugel](A_buitenkant/A6_rechtervleugel/A6.3_dak.md)
  - [A6.4 Postingang](A_buitenkant/A6_rechtervleugel/A6.4_postingang.md)
  - [A6.5 Brievenbus](A_buitenkant/A6_rechtervleugel/A6.5_brievenbus.md)
- **[A7 Zuidelijk hoekgebouw (het linkerpaviljoen)](A_buitenkant/A7_zuidelijk_hoekgebouw/)**
  - [A7.1 Dakhuis met topgevel](A_buitenkant/A7_zuidelijk_hoekgebouw/A7.1_dakhuis.md)
  - [A7.2 Zuidtoren](A_buitenkant/A7_zuidelijk_hoekgebouw/A7.2_zuidtoren.md)
  - [A7.3 Maaswerkvenster op de verdieping](A_buitenkant/A7_zuidelijk_hoekgebouw/A7.3_maaswerkvenster.md)
  - [A7.4 Keldertrap met hek](A_buitenkant/A7_zuidelijk_hoekgebouw/A7.4_keldertrap.md)
  - [A7.5 Zuidelijke eindgevel](A_buitenkant/A7_zuidelijk_hoekgebouw/A7.5_eindgevel_zuid.md)
  - [A7.6 Dak van het zuidelijke hoekgebouw](A_buitenkant/A7_zuidelijk_hoekgebouw/A7.6_dak.md)
- **[A8 Noordelijk hoekgebouw (het rechterpaviljoen)](A_buitenkant/A8_noordelijk_hoekgebouw/)**
  - [A8.1 Dakhuis met topgevel](A_buitenkant/A8_noordelijk_hoekgebouw/A8.1_dakhuis.md)
  - [A8.2 Noordtoren](A_buitenkant/A8_noordelijk_hoekgebouw/A8.2_noordtoren.md)
  - [A8.3 Schoorsteen op de nok](A_buitenkant/A8_noordelijk_hoekgebouw/A8.3_schoorsteen.md)
  - [A8.4 Noordelijke eindgevel](A_buitenkant/A8_noordelijk_hoekgebouw/A8.4_eindgevel_noord.md)
  - [A8.5 Dak van het noordelijke hoekgebouw](A_buitenkant/A8_noordelijk_hoekgebouw/A8.5_dak.md)
- **[A9 Perrongevel](A_buitenkant/A9_perrongevel/)**
  - [A9.1 Benedenzone van de perrongevel](A_buitenkant/A9_perrongevel/A9.1_benedenzone.md)
  - [A9.2 Borden aan de perrongevel](A_buitenkant/A9_perrongevel/A9.2_borden.md)

## [B Hoofdgebouw, binnen](B_binnen/)

Ruimten volgens 959-3203, van zuid naar noord, daarna de verdieping (namen nog na te lopen op het blad).

- **[B1 Vestibule (de hal)](B_binnen/B1_vestibule/)**
  - [B1.1 Wanden en wandpijlers](B_binnen/B1_vestibule/B1.1_wanden/): kruisvormig, met nissen, dragers van de gaanderij [3 · H · 3210, 3211]
  - [B1.2 Kopwanden](B_binnen/B1_vestibule/B1.2_kopwanden/): vier traveeën; zuid zonder openingen, noord twee aan de pleinzijde [3 · H · 3210, 3203]
    - [B1.2.1 Schilderingen in de bovenzone](B_binnen/B1_vestibule/B1.2_kopwanden/B1.2.1_schilderingen.md) [5 · M · W10]
  - [B1.3 Gaanderij met balustrades en loopbruggen op de zuillijnen](B_binnen/B1_vestibule/B1.3_gaanderij/) [3 · M · 3211]
  - [B1.4 Gewelf](B_binnen/B1_vestibule/B1.4_gewelf/): ruitnet zonder lengteribben, gordels, rozetten [3 · M-H · 3211]
  - [B1.5 Zuilen en kapitelen](B_binnen/B1_vestibule/B1.5_zuilen/)
    - [B1.5.1 Voet en schacht, afwisseling van materiaal](B_binnen/B1_vestibule/B1.5_zuilen/B1.5.1_voet_en_schacht.md) [5 · L-M · W13]
    - [B1.5.2 Leeuwenkoppen en voluten (bestaan; voor de web als instantie met normal map)](B_binnen/B1_vestibule/B1.5_zuilen/B1.5.2_kapitelen.md)
  - [B1.6 Vloer](B_binnen/B1_vestibule/B1.6_vloer/): velden per beuk, band van 0,92 m langs elke zuilas, randstroken, nisplaten, lokettenzone [3 · H · 3210, W14]
  - [B1.7 Plaatskaartenbureau (het ticketloket)](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/)
    - B1.7.0 Code opsplitsen per onderdeel, zodat B1.7.1 tot en met B1.7.8 tegelijk kunnen [orchestrator]
    - [B1.7.1 Hoofdvorm](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/B1.7.1_hoofdvorm.md): zeven loketten, glazen zijschotten met deur, werkbank, achterwand [3 · M · 3210, 3211]
    - [B1.7.2 Kap](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/B1.7.2_kap.md): gebogen en geribd; vlak dak met twee lichtkappen [3 + 5 · M · 3211, W4]
    - [B1.7.3 Kast en betimmering](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/B1.7.3_kast.md): stijlen, panelen, lijsten, deuren [5 · H · W5]
    - [B1.7.4 Glaswerk en loketopeningen](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/B1.7.4_loketopeningen.md): boogruitjes, doorgeefgaten, oud vervormd glas [5 · M · W6]
    - [B1.7.5 Kuif (snijwerk of brons; één ornament, herhaald)](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/B1.7.5_kuif.md) [5 · H · W4]
    - [B1.7.6 Legblad van marmer](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/B1.7.6_legblad.md)
    - [B1.7.7 Wachtrijhekken (de poortjes)](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/B1.7.7_wachtrijhekken.md) [3 + 5 · M · 3210, W9]
    - [B1.7.8 Mededelingen en affiches achter het glas, naar het peiljaar](B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/B1.7.8_mededelingen.md) [5 · L-M · W8]
  - [B1.8 Tochtportaal (windvang) met drie deuren](B_binnen/B1_vestibule/B1.8_tochtportaal/) [3 · L · 3210, 3211]
  - [B1.9 Verlichting](B_binnen/B1_vestibule/B1.9_verlichting/): hanglantaarns met katrol en contragewicht, lantaarn met platte schijf [5 · M · W1, W2]
  - [B1.10 Aanplakborden, dienstregelingen en affiches, naar het peiljaar](B_binnen/B1_vestibule/B1.10_aanplakborden/) [5 · M · W11]
  - [B1.11 Inrichting](B_binnen/B1_vestibule/B1.11_inrichting/): bagageweegschaal, bank, verwarmingskasten [5 · L-M · W3]
  - [B1.12 Wanden en bogen in twee tinten, tegellambrisering](B_binnen/B1_vestibule/B1.12_twee_tinten/) [5 + 6 · H · W12; na 0.3]
- **[B2 Wachtkamer 3e klasse](B_binnen/B2_wachtkamer_3e_klasse/)** (zuidelijk hoekgebouw, vier zuilen; foto F33162) · 3203
- **[B3 Buffetten](B_binnen/B3_buffetten/)** met kamer aan perron en plein, traptoren en keldertrap · 3203, 3201 · bronnen nodig
- **[B4 Restauratie](B_binnen/B4_restauratie/)** · 3203 · bronnen nodig
- **[B5 Wachtkamer 1e en 2e klasse](B_binnen/B5_wachtkamer_1e_en_2e_klasse/)** · 3203 · bronnen nodig
- **[B6 Damessalon en toiletten](B_binnen/B6_damessalon_en_toiletten/)** · 3203 · bronnen nodig
- **[B7 Garderobe en gang](B_binnen/B7_garderobe_en_gang/)** · 3203 · bronnen nodig
- **[B8 Dienstruimten](B_binnen/B8_dienstruimten/)**: telegrafie, gang, souschefs, conducteurs, treinsmid, chef · 3203, 3201 · bronnen nodig
- **[B9 Postvestibule, wachtkamer en bijkantoor](B_binnen/B9_postvestibule_wachtkamer_bijkantoor/)** · 3203 · bronnen nodig
- **[B10 Sorteerlokaal en eindbouw](B_binnen/B10_sorteerlokaal_en_eindbouw/)** (noordelijk hoekgebouw) · 3203, 3208 · bronnen nodig
- **[B11 Verdieping](B_binnen/B11_verdieping/)**: woning van de restaurateur, woning van de spoorwegbeambte, zolders · 3208 · bronnen nodig

## [C Perron](C_perron/)

- **[C1 Overkapping hoofdperron](C_perron/C1_overkapping_hoofdperron/)**: hoge kap in de hal, lage kap en luifel over ca. 350 m [3 · H · 3221, 3224-1, 3217]
  - [C1.1 Hoge kap](C_perron/C1_overkapping_hoofdperron/C1.1_hoge_kap/): 1,25 m lager, spanten om de 10 m, golfplaat zonder glas [3 · H]
    - [C1.1.1 Kapspant (vakwerkboog)](C_perron/C1_overkapping_hoofdperron/C1.1_hoge_kap/C1.1.1_kapspant.md)
    - [C1.1.2 Knie en kast](C_perron/C1_overkapping_hoofdperron/C1.1_hoge_kap/C1.1.2_knie_en_kast.md)
    - [C1.1.3 Trekstang en hangstangen](C_perron/C1_overkapping_hoofdperron/C1.1_hoge_kap/C1.1.3_trekstang_en_hangstangen.md)
    - [C1.1.4 Gordingen](C_perron/C1_overkapping_hoofdperron/C1.1_hoge_kap/C1.1.4_gordingen.md)
    - [C1.1.5 Beschot en dakbedekking](C_perron/C1_overkapping_hoofdperron/C1.1_hoge_kap/C1.1.5_beschot_en_dakbedekking.md)
  - [C1.2 Consoles met leeuwenkop](C_perron/C1_overkapping_hoofdperron/C1.2_consoles_leeuwenkop.md) [3 · M]
  - [C1.3 Lichtband (langsligger met glasramen)](C_perron/C1_overkapping_hoofdperron/C1.3_lichtband.md): vier ramen per vak, ruiten van 440 mm [3 · H]
  - [C1.4 Lage kap en luifel](C_perron/C1_overkapping_hoofdperron/C1.4_lage_kap_en_luifel/): 350 m golfplaat zonder spanten, wand van golfplaat aan de noordkant [3 · H]
    - [C1.4.1 Lage boogkap](C_perron/C1_overkapping_hoofdperron/C1.4_lage_kap_en_luifel/C1.4.1_lage_boogkap.md)
    - [C1.4.2 Luifel](C_perron/C1_overkapping_hoofdperron/C1.4_lage_kap_en_luifel/C1.4.2_luifel.md)
    - [C1.4.3 Stijlen noordoostzijde en wandbekleding](C_perron/C1_overkapping_hoofdperron/C1.4_lage_kap_en_luifel/C1.4.3_stijlen_en_wandbekleding.md)
  - [C1.5 Kolommen](C_perron/C1_overkapping_hoofdperron/C1.5_kolommen.md) [3 · M]
  - [C1.6 Ornament](C_perron/C1_overkapping_hoofdperron/C1.6_ornament.md) [3 · M-L]
  - [C1.7 Verlichting](C_perron/C1_overkapping_hoofdperron/C1.7_verlichting.md) [5 · L-M]
  - [C1.8 Kleur van ijzer en beschot](C_perron/C1_overkapping_hoofdperron/C1.8_kleur.md) [6 · M · na 0.3]
- **[C2 Hoofdperron](C_perron/C2_hoofdperron/)**: hoogte, rand op 21,87 m van de gevel, afschot, bestrating [3 · H-M · 3216-3218, 3221]
  - C2.1 Perronrand en perronmuur · C2.2 Vloer, afschot en bestrating · C2.3 Inrichting (in het dossier van C2)
- **[C3 Sporen](C_perron/C3_sporen/)** [3 · M · 3216, 3217] · C3.1 Waterkranen (in het dossier van C3)
- **[C4 Tunnel en toegang](C_perron/C4_tunnel_en_toegang/)** [3 · H · 3219, 3220, 3195]
  - [C4.1 Helling en trappen](C_perron/C4_tunnel_en_toegang/C4.1_helling_en_trappen.md)
  - [C4.2 Borstwering en balustrade](C_perron/C4_tunnel_en_toegang/C4.2_borstwering_en_balustrade.md)
  - C4.3 Wanden: tegels en gegoten ijzeren ramen · C4.4 Tunnel onder de sporen en bagagetunnel met liften (in het dossier van C4)
- **[C5 Middenperron](C_perron/C5_middenperron/)** [3 · M · 3217, 3348-1]
  - [C5.1 Ligging en perron](C_perron/C5_middenperron/C5.1_ligging_en_perron.md)
  - [C5.2 Overkapping](C_perron/C5_middenperron/C5.2_overkapping.md)
  - [C5.3 Gebouwtjes en toegangen](C_perron/C5_middenperron/C5.3_gebouwtjes.md) · detail: bronnen nodig
- **[C6 Keermuren en hekken](C_perron/C6_keermuren_en_hekken/)** [3 · L-M · 3222-3224]
  - [C6.1 Keermuur zuid met sierhek](C_perron/C6_keermuren_en_hekken/C6.1_sierhek_zuid.md)
  - [C6.2 Keermuur noord met spijlenhek](C_perron/C6_keermuren_en_hekken/C6.2_spijlenhek_noord.md)

## [D Bijgebouwen](D_bijgebouwen/)

- **[D1 Douanegebouw](D_bijgebouwen/D1_douanegebouw/)**
  - [D1.1 Visitatiezaal (hoofdvolume)](D_bijgebouwen/D1_douanegebouw/D1.1_visitatiezaal.md)
  - [D1.2 Pakketpost](D_bijgebouwen/D1_douanegebouw/D1.2_pakketpost.md)
  - [D1.3 Aanbouw (Bergplaats, Kommiezen, Controleur)](D_bijgebouwen/D1_douanegebouw/D1.3_aanbouw_kantoren.md)
  - [D1.4 Zuidkop: lage strook en trapgevel](D_bijgebouwen/D1_douanegebouw/D1.4_zuidkop.md)
  - [D1.5 Noordkop: Hoofdportaal met glasgevel](D_bijgebouwen/D1_douanegebouw/D1.5_noordkop.md)
- **[D2 Bestelgoederengebouw](D_bijgebouwen/D2_bestelgoederengebouw/)**
  - [D2.1 Zaal (hoofdvolume)](D_bijgebouwen/D2_bestelgoederengebouw/D2.1_zaal.md)
  - [D2.2 Uitbouw met de woning van de machinist](D_bijgebouwen/D2_bestelgoederengebouw/D2.2_uitbouw_woning_machinist.md)
  - [D2.3 Laadplankier met luifel](D_bijgebouwen/D2_bestelgoederengebouw/D2.3_laadplankier_met_luifel.md)
  - [D2.4 Zuidkop: glasgevel naar de kap](D_bijgebouwen/D2_bestelgoederengebouw/D2.4_zuidkop.md)
  - [D2.5 Noordkop: trapgevel](D_bijgebouwen/D2_bestelgoederengebouw/D2.5_noordkop.md)
- **[D3 Machine- en ketelgebouw](D_bijgebouwen/D3_machine_en_ketelgebouw/)**
  - [D3.1 Gebouw: ketelhuis en machinelokaal](D_bijgebouwen/D3_machine_en_ketelgebouw/D3.1_gebouw.md)
  - [D3.2 Fabrieksschoorsteen](D_bijgebouwen/D3_machine_en_ketelgebouw/D3.2_schoorsteen.md)
  - [D3.3 Kolenpark](D_bijgebouwen/D3_machine_en_ketelgebouw/D3.3_kolenpark.md)
  - [D3.4 Aanbouw en doorgang](D_bijgebouwen/D3_machine_en_ketelgebouw/D3.4_aanbouw_en_doorgang.md)

## [E Omgeving](E_omgeving/)

- **[E1 Stationsplein (voorplein, trottoir, rijbanen)](E_omgeving/E1_stationsplein/)**
  - [E1.1 Voorplein (jaren dertig)](E_omgeving/E1_stationsplein/E1.1_voorplein.md)
  - [E1.2 Trottoir en banden langs de gevel](E_omgeving/E1_stationsplein/E1.2_trottoir_langs_de_gevel.md)
  - [E1.3 Rijbanen en bestrating](E_omgeving/E1_stationsplein/E1.3_rijbanen_en_bestrating.md)
- **[E2 Plantsoenen](E_omgeving/E2_plantsoenen/)**
  - [E2.1 Zuidplantsoen](E_omgeving/E2_plantsoenen/E2.1_zuidplantsoen.md)
  - [E2.2 Middenplantsoen Stationsweg](E_omgeving/E2_plantsoenen/E2.2_middenplantsoen_stationsweg.md)
  - [E2.3 Plantsoen voor het Oranje Hotel](E_omgeving/E2_plantsoenen/E2.3_plantsoen_oranje_hotel.md)
- **[E3 Noordeiland](E_omgeving/E3_noordeiland/)**
  - [E3.1 Eiland](E_omgeving/E3_noordeiland/E3.1_eiland.md)
  - [E3.2 Gebouw op het noordeiland](E_omgeving/E3_noordeiland/E3.2_gebouw.md)
- **[E4 Tram](E_omgeving/E4_tram/)**
  - [E4.1 Sporen en bovenleiding](E_omgeving/E4_tram/E4.1_sporen_en_bovenleiding.md)
  - [E4.2 Tramhuisje (wachthuis met klokhuisje)](E_omgeving/E4_tram/E4.2_tramhuisje.md)
  - [E4.3 Remise en bureau van de stoomtram (1892)](E_omgeving/E4_tram/E4.3_remise_stoomtram.md)
  - [E4.4 Tramlijnen en halte in 1935-1939](E_omgeving/E4_tram/E4.4_tramlijnen_en_halte.md)
- **[E5 Straatmeubilair](E_omgeving/E5_straatmeubilair/)**
  - [E5.1 Kiosken](E_omgeving/E5_straatmeubilair/E5.1_kiosk.md)
  - [E5.2 Lichtmast en lantaarns](E_omgeving/E5_straatmeubilair/E5.2_lichtmast.md)
  - [E5.3 Telefooncel, vlaggenmast en gedenkteken](E_omgeving/E5_straatmeubilair/E5.3_telefooncel_vlaggenmast_gedenkteken.md)
- **[E6 Straten en rooilijnen](E_omgeving/E6_straten_en_rooilijnen/)**

## [F Terugkerende elementen](F_terugkerend/)

- [F1 Venster van vleugel en hoekgebouw](F_terugkerend/F1_venster_vleugel_paviljoen.md)
- [F2 Dakkapel met spitsdakje](F_terugkerend/F2_dakkapel.md)
- [F3 Nokkam met makelaars](F_terugkerend/F3_nokkam.md)
- [F4 Boogjesfries onder de goot](F_terugkerend/F4_boogjesfries.md)
- [F5 Topgevel met rechte deklijst](F_terugkerend/F5_topgevel.md)
- [F6 Sierankers](F_terugkerend/F6_sierankers.md)
- [F7 Ingezwenkte torenspits](F_terugkerend/F7_torenspits.md)
- [F8 Speklagen, boogstenen en hoekblokken](F_terugkerend/F8_speklagen.md)
- [F9 Gebeeldhouwde ornamenten](F_terugkerend/F9_ornamenten.md)
