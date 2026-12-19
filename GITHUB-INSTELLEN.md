# GitHub instellen (eenmalig, voor de beheerder)

Deze stappen kan alleen de eigenaar van de repository doen.
Verwijder dit bestand als alles is ingesteld, of bewaar het als naslag.

1. **Maak de repository aan.** Zet hem op *Public*. Voeg geen README of licentie toe
   via GitHub: die staan al in deze map.
2. **Zet de map erin:**
   `git init && git add . && git commit -m "Eerste opzet" && git branch -M main`
   `git remote add origin <adres van je repository> && git push -u origin main`
3. **Settings > General > Features:** zet *Issues* aan. Zet *Discussions* aan voor
   vragen en ideeën die geen taak zijn.
4. **Settings > Branches:** bescherm `main`. Vereis een pull request en de controle
   "Controle inventaris". Zo komt er geen kapotte inventaris in.
5. **Issues > Labels:** maak de labels `kennis`, `opgepakt`, `bron` en
   `goede eerste taak` aan. De formulieren gebruiken de eerste drie.
6. **Maak tien eerste issues** met het label `goede eerste taak`. Bijvoorbeeld:
   "Zoek het lot uit van de Stikke Hezelstraat".
7. **About (rechtsboven op de hoofdpagina):** vul een beschrijving in en de
   onderwerpen `nijmegen`, `geschiedenis`, `3d`, `blender`, `erfgoed`.
8. **Controleer het bestand `LICENSE.md`.** GitHub herkent een eigen licentiebestand
   niet automatisch. De licentie staat dan niet in de zijbalk. Dat is geen fout.
