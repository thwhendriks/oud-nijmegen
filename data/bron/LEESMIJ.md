# Brondata (niet in git)

Het bronbestand staat niet in deze repository. Het is 425 MB.

1. Download `NL-NmRAN_Beelddocumenten_v2` van het Regionaal Archief Nijmegen:
   https://studiezaal.nijmegen.nl/Atlantispubliek/data/set/NL-NmRAN_Beelddocumenten_v2
   (overzicht: https://opendata.nijmegen.nl/dataset/beeldbank/5b7ce27d-e3d5-4416-be79-6336f5a58205)
2. Zet het bestand in deze map als `NL-NmRAN_Beelddocumenten_v2.rdf`.
3. Draai:
   python3 scripts/01_parse_beeldbank.py data/bron/NL-NmRAN_Beelddocumenten_v2.rdf data/bron/recs.jsonl
   python3 scripts/02_bouw_inventaris.py data/bron/recs.jsonl inventaris

Licentie van de beschrijvingen: CC-BY 4.0 (Regionaal Archief Nijmegen).
Gebruikte versie: download van 19 december 2026, 139.682 records.

Stap 3 ververst alleen de tellingen in `inventaris/`. Handmatig ingevulde kolommen
en vaste nummers blijven staan. Zie BESLISSINGEN.md, B8.
