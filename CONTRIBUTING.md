# Meewerken

Je hoeft geen 3D-modelleur of programmeur te zijn. Er zijn drie manieren om mee te doen.
Kies de manier die bij je past.

## Manier 1: vertel wat je weet (5 minuten, geen technische kennis)

1. Ga naar het tabblad **Issues** en klik op **New issue**.
2. Kies **"Ik weet iets, of er klopt iets niet"**.
3. Vul het formulier in en klik op **Submit**.

Iemand anders verwerkt je kennis in de inventaris. Je hebt alleen een gratis
GitHub-account nodig.

Geschikt voor: een fout in een naam, het lot van een pand, een herinnering,
een familiefoto, een bron die we nog niet kennen.

## Manier 2: werk de inventaris zelf bij (in je browser)

1. Open `inventaris/straten.csv` of `inventaris/gebouwen.csv` op GitHub.
2. Klik op het potlood rechtsboven (**Edit this file**).
3. Pas de regel aan. Let op: verander de kolom `id` nooit, en haal geen komma's weg.
4. Klik op **Commit changes** en daarna op **Create pull request**.
5. Beschrijf wat je hebt veranderd en noem je bron.

GitHub controleert automatisch of het bestand nog klopt. Een beheerder kijkt je
wijziging na en neemt hem over.

Geschikt voor: het lot van een straat invullen, panden met huisnummers toevoegen,
dubbele gebouwnamen samenvoegen, een status bijwerken.

## Manier 3: modelleer of programmeer (met git)

1. Meld in een issue welke regel je oppakt (**"Ik pak een straat of gebouw op"**).
2. Maak een fork en een branch.
3. Doe het werk. Voor modelleren: lees `PROMPT.md`.
4. Werk in de inventaris `status`, `lot_na_1939`, `betrouwbaarheid_ABC` en
   `opgepakt_door` bij.
5. Draai `python scripts/controleer_inventaris.py inventaris`.
6. Dien een pull request in.

## Waar is hulp nodig?

| Werk | Manier | Waar |
|---|---|---|
| Het lot van straten en gebouwen uitzoeken | 1 of 2 | kolom `lot_na_1939`, nu overal "te onderzoeken" |
| Gewone panden per straat toevoegen | 2 | `inventaris/gebouwen.csv` (BEPERKINGEN punt 7) |
| De gebouwenlijst opschonen | 2 | dubbele en foute namen (BEPERKINGEN punt 8) |
| De gebiedsindeling controleren | 1 of 2 | kolom `gebied` (BEPERKINGEN punt 9) |
| Een bron raadplegen die nog niet bekeken is | 1 | BEPERKINGEN punt 13 |
| Een niet-opgezocht feit controleren | 1 | BEPERKINGEN punt 15 |
| Referentiefoto's kiezen bij een gebouw | 2 | documentnummers uit `data/afgeleid/` |
| Een gebouw modelleren | 3 | `PROMPT.md` |
| Het werk van een ander controleren | 2 of 3 | statusstap 6 |

## Regels

- **Noem je bron.** Een bewering zonder bron wordt niet overgenomen.
  Een eigen herinnering is ook een bron: zeg het er dan bij.
- **Weet je het niet zeker? Schrijf dat op.** Gebruik betrouwbaarheid C.
- **Voeg geen archieffoto's toe.** Zet een link of een documentnummer. Alleen een vergelijkingsbeeld
  voor een review mag een uitsnede bevatten, via `scripts/review_beelden.py` (zie `AGENTS.md`).
- **Houd je aan het peiljaar 1935-1939.**
- **Los je een beperking op? Werk BEPERKINGEN.md bij** in dezelfde wijziging.
- **Eén persoon per regel.** Staat er een naam in `opgepakt_door`, overleg dan eerst.

## Vaste waarden

`status`: geïnventariseerd, bronnen verzameld, massamodel, gevel gemodelleerd,
gedetailleerd, gecontroleerd

`lot_na_1939`: bewaard, verwoest feb 1944, verwoest sep 1944, gesloopt na 1945,
verbouwd, te onderzoeken

`betrouwbaarheid_ABC`: A, B, C of leeg

## Licentie van je bijdrage

Je bijdrage valt onder de licenties in `LICENSE.md`. Voeg alleen werk toe dat van
jou is, of dat je onder die licenties mag delen.

Lees ook de [omgangsregels](CODE_OF_CONDUCT.md).
