# Ornamenten van station Nijmegen

Deze map bevat het recept en de lokale collectie. [Ramshoorn](ramshoorn.toml) is het eerste dossier.
De oorspronkelijke proef heet **B**. De letter in de naam van de proef staat los van de
betrouwbaarheidsklassen A, B en C in het [bouwdossier](../boom/B_binnen/B1_vestibule/B1.5_zuilen/B1.5.2_kapitelen.md).

## Een collectie maken

Werk vanuit `gebouwen/G0228_station`. Gebruik Python 3.11 of hoger voor de opdracht en Blender 5.3.1
via `../../scripts/blender.sh` voor de modellen, de metingen en de schaduw. De Python van Blender
bevat NumPy en OpenVDB. Voor de schaalbeelden moet Blender een grafische context kunnen openen.
Laat `--metal` weg om Cycles op de CPU te draaien.

```sh
python3 ornamenten/maak.py ramshoorn --uit "$HOME/Ornamenten" --metal
```

Open `~/Ornamenten/index.html` rechtstreeks in de browser. Je kunt twee opnamen naast elkaar
zetten, de scheidslijn verslepen, bronnen vergelijken en de sculptuur draaien. Bij het wisselen van
model blijven uitsnede, kijkhoek en licht gelijk. De 3D-weergave vraagt WebGL 2. De PNG's,
downloadbare modellen en maten werken ook zonder WebGL.

Er zijn twee snellere routes. Kies voor een import een lege doelmap voor dit ornament.
Gebruik voor een nieuwe modelronde een nieuwe collectiemap, zodat de vorige ronde bewaard blijft.

```sh
# Uit de oorspronkelijke proef, inclusief de twee lokale foto's uit referenties/
python3 ornamenten/maak.py ramshoorn --importeer /pad/naar/Proef-B-ramshoorns \
  --uit "$HOME/Studie" --met-fotos

# Alleen tekst, vormgeving of bediening bijwerken in dezelfde collectie
python3 ornamenten/maak.py ramshoorn --uit "$HOME/Studie" --met-fotos --alleen-site
```

Standaard bevat de collectie alleen links naar de archieven. Met `--met-fotos` kopieert het script
de originele JPEG's naar het privé-dossier, buiten Git. De browser toont de opgegeven rechthoek.
Houd de hele studiemap lokaal. Voor een versie zonder foto's gebruik je een lege uitvoermap
en importeer je uit `$HOME/Studie/ramshoorn` zonder die optie. In Git staan de code, bronverwijzingen,
meetmethode en instellingen. De modellen, afbeeldingen en rekencaches blijven erbuiten.

Bij een herhaald ornament kun je een overzicht naast de kaart opslaan als `<id>-plaatsen.html`.
Zie [de kop met ramshoorns](ramshoorn-plaatsen.html). Gebruik relatieve paden naar de foto's
in `bronnen/` en onderscheid de plekken in het model van de details die op de foto's leesbaar zijn.
Met `--met-fotos` verschijnt het overzicht in de collectie en onder **Bronnen**. Het blijft
bij `--alleen-site` beschikbaar. Zonder lokale foto's vervalt de verwijzing.

## Van tekening naar steen

1. **Bepaal plaats en maat.** Uit HUA 959-3210 komen de zuilas, de achtkant en de schacht.
   Controleer eerst het grondvlak met [de schaalcamera's](../hulp/ram_aanzichten.toml) en
   `../../scripts/aanzichten.py`. Op het blad ligt het hart op (4572, 2640), bij 354 px/m.
   Het nulpunt van het model is midden boven op de dekplaat. De ligging in het gebouw is
   (5,125, 10,602, 5,260) m. Lokaal zijn a, g en h in mm gericht naar +X, −Y en +Z.
2. **Leg de foto’s ernaast.** Neem voor elke foto de opgeloste camera met eigen verschuiving en
   beeldverhouding over. Gebruik F65730 voor de omtrek en de diepe schaduwen, F65731 voor
   het profiel en F33161 als globale breedtecontrole. Zet het oude model, de nieuwe vorm en
   de bron op dezelfde uitsnede. De maker van het historische beeld is onbekend. Oogleden,
   liprand, de verdeling van de ribbels en de verre gezichtshelft zijn invulling.
3. **Behoud wat vaststaat.** [ram_basis.py](../bouwlib/beelden/ram_basis.py) maakt twee velden
   uit het bestaande bladkapiteel voor de losse proef. Aan de kant van de middenboog blijft
   plaats vrij voor de kop. De andere kant behoudt in die proef de oude kop. Bij hergebruik in
   de hal kiest `bouwkwart` de console en hanger van het betreffende kapiteel. De muurzuil
   krijgt het bestaande blinde kwart tegen de muur. De vrije zuil krijgt twee nieuwe koppen.
   De cache in `cache/beelden` heeft een sleutel op basis van de bronbestanden.
4. **Snijd de vorm.** [ramshoorn.py](../bouwlib/beelden/ramshoorn.py) voegt volumes samen en
   snijdt groeven uit een afstandsveld. Werk in de volgorde blok, kaak, neus, ogen, hoorn, manen,
   lokken. Begin met de grote licht- en schaduwvlakken. In de tweede ronde zijn de hoornribben
   ondieper gemaakt, is de binnenbocht teruggebogen en volgen de sneden in de krullen het lokale
   oppervlak. Tanden en pupillen zijn op de bronnen niet te zien en zijn weggelaten.
5. **Maak het gaas.** [ram_net.py](../bouwlib/beelden/ram_net.py) bemonstert rond de kop op
   1,25 mm en daarbuiten op 2,5 mm. De lichte uitvoering gebruikt overal 2,5 mm. Spiegel met één
   middenlaag, strijk de overgangen glad en vorm één huid met OpenVDB. Kleine onregelmatigheden
   in het oppervlak zijn een schatting. Blender vereenvoudigt de huid, verwijdert ingesloten
   kleine schillen, behoudt de hangers en controleert de oriëntatie. Voeg de strakke profielen toe.
6. **Vergelijk in hetzelfde licht.** [proef_ram.py](../hulp/proef_ram.py) gebruikt dezelfde
   matte kalksteen, camera, belichting en Cycles-instellingen per paar. In de opgeslagen Blender-scène
   beginnen bewolkt, zon, strijklicht, regenlucht en avond bij beeld 1, 5, 9, 13 en 17.
   Binnen elke groep van vier geldt de tabel hieronder. F12 rendert de gekozen combinatie.
   [ram_hal.py](../hulp/ram_hal.py) zet beide versies om beurten in hetzelfde deel van de hal.
   Het oog staat 1,67 m boven de vloer, 3,35 m voor de as en 2,52 m opzij, buiten de zichtlijn van
   de kabel. Regen verandert het invallende licht. De steen binnen blijft droog.

| Sleutel | Uitvoering | Driehoeken in de oorspronkelijke GLB | Afstand bij 95% |
|---|---|---:|---:|
| `main` | bladkapiteel van f66bcda5 | 110.580 | — |
| `proef` | volledige sculptuur | 244.542 | referentie |
| `gelijk` | ongeveer evenveel driehoeken als voorheen | 110.544 | 0,299 mm |
| `licht` | lichte kijkers | 26.292 | 1,432 mm |

[Toets en export](../hulp/toets_ram.py) meet de hele steen zonder schacht en dekplaat. Bij het
oude model telde Blender vóór export 110.584 driehoeken. De GLB bevat er vier minder.
Voor de laatste kolom is op 23.604 punten van de gedetailleerde kop de kortste afstand tot de
vereenvoudigde huid gemeten. Deze eenzijdige meting zegt hoeveel vorm bij vereenvoudigen verdwijnt.
De foto's geven geen historische zekerheid op millimeterschaal. Een nieuwe vereenvoudiging kan
plaatselijk iets anders uitvallen. Bewaar daarom modellen, opnamen en meetrapporten van één ronde samen.

## Wat de opdracht oplevert

- `collectie.json` en `index.html` verwijzen naar alle dossiers onder de gekozen uitvoermap.
  De HTML werkt ook via `file://`. De gemeenschappelijke stijl en scripts staan naast de index.
- `<id>/dossier.json` bevat de kaart, metingen en beschikbare beeldparen.
  De vier tabbladen zijn direct te openen met `#licht`, `#bron`, `#vorm` en `#metingen`.
- `beelden/<stand>-<licht>-<versie>.png` behoudt de oorspronkelijke pixels. Voor de ram zijn
  er 20 frontale en schuine opnamen, 12 bron- en detailopnamen, 6 vereenvoudigde en 10 in de hal.
- `metingen/` bevat `model.json`, `aanzichten.json` en de schaalbeelden. Controleer ook de
  foto-overlay met het oog. De meetpunten op F65730 verschuiven minder dan twee pixels ten
  opzichte van de oude projectie.
- `modellen/` bevat de Blender-scène, vier GLB's en een aparte GLB met de schacht en plaat.
  [occlusie.py](occlusie.py) schiet per punt 40 stralen tot 141 mm tegen de steen en de context.
  De resulterende `.ao` bevat één byte per punt. [collectie.py](collectie.py) controleert
  aantallen, bestandsgrootten, schaduwgegevens en beeldparen. `lokaal.js` laadt de modellen pas
  bij het openen van de 3D-tab. De interactieve schaduw en steen benaderen de Cycles-opnamen.
  De snelheidsmeting geldt alleen voor het losse model met context.

## Een volgend ornament toevoegen

1. Kopieer [ramshoorn.toml](ramshoorn.toml) naar een eigen sleutel, bijvoorbeeld `palmet.toml`.
   Gebruik kleine letters, cijfers en underscores. Vul code, ruimte, locatie, uitgangscommit,
   onzekerheid, bestandsnamen en waarnemingen in. Verwijder `[referentiemodel]` voor nieuwe
   proeven. Dit veld herstelt alleen de ontbrekende GLB-telling in de oude meting.
2. Maak de ondergrond en de sculptuur voor dat object. Geef in `[opbouw]` de eigen hulpbestanden
   op. Gebruik dezelfde argumenten als de voorbeeldscripts. De modelbouwer levert vier varianten
   in dezelfde volgorde en één contextobject. Exporteer ieder object als één lokale GLB met
   één primitief, posities in meters, normalen en driehoeksindices, zonder losse transformaties.
   Pas de plaatscontrole en de meetzones van de toets aan. Lever voor beide vereenvoudigingen
   `afstand_van_proef_mm` met `aantal` en `p95`. De omgevingsproef is optioneel.
3. Zet in `[weergave]` de twee middelpunten in GLB-assen (Y omhoog), beeldbreedtes in meters
   en beginhoeken in radialen. Geef per bron het archief, nummer, jaar, link en de uitsnede als
   links, boven, breedte, hoogte en volle fotobreedte in pixels. Gebruik minimaal één bron met
   een gelijknamige camera en een bewolkt beeldpaar. De eerste stand levert de omslag.
   Gebruik voor de bestanden korte namen zonder streepjes. Elk paar heeft `main` en `proef`.
4. Draai `python3 ornamenten/maak.py palmet --uit "$HOME/Ornamenten" --metal`. De index wordt
   opnieuw opgebouwd uit alle aanwezige dossiers. Controleer naast elkaar, met de schuif, in 3D
   en op ooghoogte. Bewaar de definitieve besluiten in het bouwdossier en het logboek.

## In het volledige webstation

De [bouwfunctie](../bouwlib/interieur_detail.py) gebruikt twee schakelaars onder
`[zuilkapiteel]` in `interieur.toml`. Beide staan standaard aan. Met `ramshoorn_alle = false`
blijft alleen de proef op N3 over. Met `ramshoorn_middenboog = false` vervallen alle nieuwe
koppen. De losse lichtproef blijft ook bij een volledige herbouw de oorspronkelijke vergelijking tonen.

Bij herhaling delen de acht kapitelen vier mallen. Elk object krijgt `ob["ornament"] = "ramshoorn"`
en een eigen `ornament_plek` van n1 tot z4. Daardoor krijgen de acht stenen ieder hun eigen
positieraster, licht en detailniveaus. Elke plek behoudt de bijbehorende hangers. Voor een nieuw
ornament moeten de bouwfunctie en de
overeenkomstige TOML-kaart dezelfde sleutel gebruiken. Kies in `[station]` een unieke naam,
oog en doel in Blender-assen in meters en een beeldhoek in graden voor de korte schermzijde.

De uitvoer houdt het ornament apart, met licht per punt en zonder tweede lasbewerking op
0,4 mm. Bij de ram is de eerste lasafstand 0,001 mm. De volledige kijker krijgt de volle
sculptuur. Lange randen worden voor de belichting opgedeeld. Het fijnste niveau slaat de
gebruikelijke extra vereenvoudiging over. De kijker laadt grovere niveaus op afstand.
Bij uitzetten van de schakelaar vervallen na herbouw ook de aparte groep en de knop.

```sh
../../scripts/blender.sh -b --factory-startup --python-exit-code 1 --python hulp/toets_ram.py -- --inbouw
# Op de schone, vastgelegde versie met het gereedschap voor de volledige kijker
versie="$(git rev-parse --short=8 HEAD)"
three/gereedschap/volledig.sh "$versie" --droog
three/gereedschap/volledig.sh "$versie"
bak="$PWD/three/cache/volledig/$versie"
export THREE_DELEN="$bak/delen" THREE_SITE="$bak/site"
node three/gereedschap/delen.mjs site
node three/gereedschap/toets_ornament.mjs "$bak/site/volledig/data" ramshoorn 2460160
node three/gereedschap/loopproef.mjs "$bak/delen"
python3 -m http.server 8028 --bind 127.0.0.1 --directory "$bak/site/volledig"
```

Open [het standpunt in WebGPU](http://127.0.0.1:8028/?plek=Ramshoorns).
De detailkeuzes in `[station.aanzichten]` gebruiken de code van de zuil en de richting van de kop.
Met `?plek=Ramshoorns&aanzicht=n3-perron` zie je de andere kant van het proefkapiteel.
Voor elke keuze plaatst `collectie.py` in het foto-overzicht een link op de plek van het
gelijknamige HTML-commentaar, bijvoorbeeld `<!--n3-perron-->`. De kijker houdt één knop.
Voor een ander ornament gebruik je de naam van het standpunt en het totale aantal driehoeken.
De volledige bouw en de lokale server publiceren niets.

Geef bij het maken van de collectie ook `--station http://127.0.0.1:8028/` mee om vanuit de
index en het dossier naar het juiste standpunt te springen. Dit adres werkt zolang de server draait.
Een schermafbeelding in `<id>/station.png` komt na `--alleen-site` bij de schaalbeelden te staan.

### De ingebouwde exemplaren naast elkaar bekijken

Met de lokale kijker aan en een dossier dat met `--station` is gemaakt, kan
[webbeelden.cjs](webbeelden.cjs) alle standpunten een voor een opnemen. Hiervoor heb je Node,
de optionele module `playwright-core` en Chromium met WebGPU nodig. Gebruik `NODE_PATH` voor een
reeds geïnstalleerde module buiten het project en `CHROMIUM` voor een eigen browserpad.

```sh
node ornamenten/webbeelden.cjs "$HOME/Studie/ramshoorn/dossier.json"
python3 ornamenten/maak.py ramshoorn --uit "$HOME/Studie" --alleen-site --met-fotos \
  --station http://127.0.0.1:8028/
```

De opname gebruikt 1200 × 900 pixels, vaste belichting, 100% scherpte en de fijnste detailkeuze.
Elke zuil moet in het webmodel dezelfde `ornament_plek` hebben als in de kaart. Het script toetst
het oogpunt, de schaal, het laden en de modelversie. Het schrijft de reeks met `metingen.json` in
de lege map `webbeelden/` naast het dossier. Een tweede argument kiest een eigen lege uitvoermap.

Handmatig kan het ook. Open de links onder de archieffoto's bij **Plekken in de hal**. Wacht tot het fijne
model geladen is. Gebruik dezelfde venstergrootte, lichtstand en scherpte en verberg de bediening
voor de opname. Bewaar de PNG's onder `<id>/webbeelden/` met precies de sleutel van het aanzicht
als naam, bijvoorbeeld `ramshoorn/webbeelden/n3-perron.png`. Houd de beelden van één bouw bij elkaar.
Maak daarna de pagina's opnieuw met `--alleen-site --met-fotos`. Met `--station` erbij opent
**3D** de bijbehorende camera. De beelden zelf en de links terug naar de archieffoto blijven
ook zonder server werken.

Neem in een nieuw plaatsenoverzicht `<!--naar-webbeelden-->` en `<!--webbeelden-->` over van
het voorbeeld. De eerste markering krijgt de snelkoppeling en de tweede de opnamen in de volgorde
van de kaart. Gebruik voor elk aanzicht `<zuil>-<richting>` en geef het bijbehorende fotovak de
zuilcode als HTML-id. Alleen aanwezige opnamen verschijnen in het overzicht. Hun paden staan
ook onder `webbeelden` in `dossier.json`.
