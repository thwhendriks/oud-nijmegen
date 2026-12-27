#!/bin/sh
# Zet three/site/ als map three/ op de branch gh-pages, naast de bestaande demopagina.
# Raakt niets anders aan op gh-pages: alleen die ene map wordt vervangen.
# Haalt gh-pages vlak voor het pushen op, en pusht nooit met geweld. Wijst de push af
# (iemand anders was net eerder), dan opnieuw ophalen en het nog eens proberen.
#
# Gebruik:  gebouwen/G0228_station/three/gereedschap/publiceer.sh "<bericht>" [<map>]
# Met een map erbij, bijvoorbeeld proef, komt de site daar te staan en blijft three/ zoals hij is.
#
# Het volledige model staat in proef-volledig/ en komt uit een andere map, gemaakt met 'delen.mjs site'. Dat is 400 MB. Blijft het
# model gelijk, dan kost opnieuw plaatsen bijna niets: dezelfde bestanden slaat git niet nog eens op. Een nieuw model komt er helemaal bij
# in de geschiedenis van gh-pages, dus plaats dat niet na elke kleine wijziging:
#           THREE_BRON=<map>/volledig publiceer.sh "<bericht>" proef-volledig
# Staat het er, dan stuurt proef/ elke browser die het aankan daarheen (web/volledig/doorsturen.html). Dat stukje komt er bij het
# plaatsen van proef/ vanzelf in. Alleen dat stukje, zonder proef/ opnieuw te plaatsen:
#           publiceer.sh "<bericht>" proef alleen-doorsturen
# Het model staat online in proef-volledig/data/, de kijker in de rest van die map. Verandert maar een van de twee, plaats dan alleen die helft.
# De andere helft blijft precies zoals hij op dat moment online staat, ook als iemand anders hem net ververst heeft:
#           THREE_BRON=<map>/volledig publiceer.sh "<bericht>" proef-volledig alleen-code
#           THREE_BRON=<map>/volledig publiceer.sh "<bericht>" proef-volledig alleen-model
# Het geluid hoort bij het model en staat ook in data/. Klinkt de site nu, dan gaat er geen model zonder geluid overheen.
# THREE_MEDE="<modelnaam>" zet jouw naam onder de commit.
set -e
HIER="$(cd "$(dirname "$0")/.." && pwd)"
SITE="${THREE_BRON:-$HIER/site}"
BERICHT="${1:-Three.js-kijker station Nijmegen (G0228)}"
MAP="${2:-three}"
# alleen three of een map die met proef begint: de andere mappen op gh-pages zijn niet van dit script
case "$MAP" in
  three|proef|proef-[a-z0-9]*) ;;
  *) echo "Onbekende map: $MAP (kies three, proef of proef-<naam>)"; exit 1 ;;
esac
case "$MAP" in *[!a-z0-9-]*) echo "Alleen kleine letters, cijfers en streepjes: $MAP"; exit 1 ;; esac
WAT="${3:-alles}"
case "$MAP:$WAT" in *:alles|proef:alleen-doorsturen|proef-volledig:alleen-code|proef-volledig:alleen-model) ;; *) echo "Onbekend: $WAT (bij proef kan alleen-doorsturen, bij proef-volledig alleen-code of alleen-model)"; exit 1 ;; esac
[ "$WAT" = alleen-doorsturen ] || [ -f "$SITE/index.html" ] || { echo "Geen $SITE/index.html: draai eerst pak.mjs, of delen.mjs site voor proef-volledig"; exit 1; }
# het volledige model hoort in zijn eigen map, en niets anders daar
if [ "$WAT" != alleen-doorsturen ]; then
  if [ -f "$SITE/data/vorm_0.bin" ]; then SOORT=proef-volledig; else SOORT=anders; fi
  case "$SOORT:$MAP" in proef-volledig:proef-volledig) ;; proef-volledig:*|anders:proef-volledig) echo "$SITE hoort niet in $MAP/."; exit 1 ;; esac
fi
# De film tijdens het laden bestaat uit archieffoto's. Die gaan alleen online als je dat met THREE_FILM=1 zegt.
if case "$WAT" in alles|alleen-code) ;; *) false ;; esac && ls "$SITE"/film/*.mp4 >/dev/null 2>&1 && [ "${THREE_FILM:-}" != 1 ]; then
  echo "In $SITE zit de film met archieffoto's. Of die openbaar online gaat, beslist de gebruiker."
  echo "Wel online: zet THREE_FILM=1 voor deze opdracht. Niet online: draai eerst pak.mjs --alleen-web, dan is de film eruit."
  exit 1
fi
# Zet het stukje dat doorstuurt boven in de pagina, of vervangt het als het er al staat.
doorsturen() {
  awk -v f="$HIER/web/volledig/doorsturen.html" '
    /<!-- doorsturen: begin -->/ { weg = 1 }
    !weg { print }
    /<!-- doorsturen: eind -->/ { weg = 0 }
    /<meta charset="utf-8">/ && !erin { while ((getline r < f) > 0) print r; erin = 1 }' "$1" > "$1.nieuw"
  mv "$1.nieuw" "$1"
  [ "$(grep -c 'doorsturen: begin' "$1")" = 1 ] || { echo "Het stukje dat doorstuurt kon niet in $1"; exit 1; }
}
klinkt() { grep -q '"geluid":"' "$1/data/inhoud.json" 2>/dev/null; }          # zit er geluid bij dit model? Zie geluidBij in delen_site.mjs
REPO="$(git -C "$HIER" rev-parse --show-toplevel)"
WERK="$(mktemp -d)/gh-pages"
BRON="$(git -C "$REPO" rev-parse --short HEAD)"
case "$WAT" in
  alleen-code) GEWIJZIGD="Alleen de kijker in $MAP/ is gewijzigd, het model in $MAP/data/ niet." ;;
  alleen-model) GEWIJZIGD="Alleen het model in $MAP/data/ is gewijzigd, de kijker eromheen niet." ;;
  *) GEWIJZIGD="Alleen de map $MAP/ is gewijzigd." ;;
esac
for poging in 1 2 3; do
  git -C "$REPO" fetch -q origin gh-pages
  rm -rf "$WERK"
  git -C "$REPO" worktree add -q --detach "$WERK" origin/gh-pages
  if [ "$WAT" != alleen-code ] && [ "$WAT" != alleen-doorsturen ] && klinkt "$WERK/$MAP" && ! klinkt "$SITE"; then
    echo "Online klinkt het station, maar bij het model in $SITE zit geen geluid. Draai eerst geluid/galm.mjs, en dan opnieuw delen.mjs site."
    git -C "$REPO" worktree remove --force "$WERK"
    exit 1
  fi
  case "$WAT" in
    alles) rm -rf "$WERK/$MAP"; mkdir -p "$WERK/$MAP"; cp -R "$SITE/." "$WERK/$MAP/" ;;
    alleen-code|alleen-model)
      if ! [ -f "$WERK/$MAP/data/inhoud.json" ]; then echo "$MAP/ staat nog niet online: plaats eerst alles."; git -C "$REPO" worktree remove --force "$WERK"; exit 1; fi
      for f in "$WERK/$MAP"/* "$SITE"/*; do                     # eerst de oude helft weg, dan de nieuwe erin
        case "$WAT:${f##*/}" in alleen-code:data) continue ;; alleen-code:*|alleen-model:data) ;; *) continue ;; esac
        case "$f" in "$WERK"/*) rm -rf "$f" ;; *) cp -R "$f" "$WERK/$MAP/" ;; esac
      done ;;
  esac
  if [ "$MAP" = proef ]; then
    if [ -f "$WERK/proef-volledig/index.html" ]; then doorsturen "$WERK/proef/index.html"
    elif [ "$WAT" != alles ]; then echo "proef-volledig/ staat nog niet online: zet dat eerst."; git -C "$REPO" worktree remove --force "$WERK"; exit 1; fi
  fi
  git -C "$WERK" add -A "$MAP"
  if git -C "$WERK" diff --cached --quiet; then
    echo "Niets veranderd in $MAP/."
    git -C "$REPO" worktree remove --force "$WERK"
    exit 0
  fi
  # alleen deze map mag veranderd zijn
  if git -C "$WERK" diff --cached --name-only | grep -v "^$MAP/" >/dev/null; then
    echo "Er zou iets buiten $MAP/ veranderen; gestopt."
    git -C "$REPO" worktree remove --force "$WERK"
    exit 1
  fi
  git -C "$WERK" commit -q -m "$BERICHT

Gebouwd uit $BRON (map gebouwen/G0228_station/three). $GEWIJZIGD

Co-Authored-By: ${THREE_MEDE:-Claude Code} <noreply@anthropic.com>"
  if git -C "$WERK" push -q origin HEAD:gh-pages; then
    echo "Gepubliceerd: $(git -C "$WERK" rev-parse --short HEAD)"
    git -C "$REPO" worktree remove --force "$WERK"
    exit 0
  fi
  echo "Push afgewezen (gh-pages was intussen veranderd); opnieuw ophalen."
  git -C "$REPO" worktree remove --force "$WERK"
  sleep 5
done
echo "Drie keer afgewezen; niet gepubliceerd."
exit 1
