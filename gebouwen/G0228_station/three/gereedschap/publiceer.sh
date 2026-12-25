#!/bin/sh
# Zet three/site/ als map three/ op de branch gh-pages, naast de bestaande demopagina.
# Raakt niets anders aan op gh-pages: alleen die ene map wordt vervangen.
# Haalt gh-pages vlak voor het pushen op, en pusht nooit met geweld. Wijst de push af
# (iemand anders was net eerder), dan opnieuw ophalen en het nog eens proberen.
#
# Gebruik:  gebouwen/G0228_station/three/gereedschap/publiceer.sh "<bericht>" [<map>]
# Met een map erbij, bijvoorbeeld proef, komt de site daar te staan en blijft three/ zoals hij is.
set -e
HIER="$(cd "$(dirname "$0")/.." && pwd)"
SITE="$HIER/site"
BERICHT="${1:-Three.js-kijker station Nijmegen (G0228)}"
MAP="${2:-three}"
# alleen three of een map die met proef begint: de andere mappen op gh-pages zijn niet van dit script
case "$MAP" in
  three|proef|proef-[a-z0-9]*) ;;
  *) echo "Onbekende map: $MAP (kies three, proef of proef-<naam>)"; exit 1 ;;
esac
case "$MAP" in *[!a-z0-9-]*) echo "Alleen kleine letters, cijfers en streepjes: $MAP"; exit 1 ;; esac
[ -f "$SITE/index.html" ] || { echo "Geen $SITE/index.html: draai eerst pak.mjs"; exit 1; }
# De film tijdens het laden bestaat uit archieffoto's. Die gaan alleen online als je dat met THREE_FILM=1 zegt.
if ls "$SITE"/film/*.mp4 >/dev/null 2>&1 && [ "${THREE_FILM:-}" != 1 ]; then
  echo "In $SITE zit de film met archieffoto's. Of die openbaar online gaat, beslist de gebruiker."
  echo "Wel online: zet THREE_FILM=1 voor deze opdracht. Niet online: draai eerst pak.mjs --alleen-web, dan is de film eruit."
  exit 1
fi
REPO="$(git -C "$HIER" rev-parse --show-toplevel)"
WERK="$(mktemp -d)/gh-pages"
BRON="$(git -C "$REPO" rev-parse --short HEAD)"
for poging in 1 2 3; do
  git -C "$REPO" fetch -q origin gh-pages
  rm -rf "$WERK"
  git -C "$REPO" worktree add -q --detach "$WERK" origin/gh-pages
  rm -rf "$WERK/$MAP"
  mkdir -p "$WERK/$MAP"
  cp -R "$SITE/." "$WERK/$MAP/"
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

Gebouwd uit $BRON (map gebouwen/G0228_station/three). Alleen de map $MAP/ is gewijzigd.

Co-Authored-By: Claude Code <noreply@anthropic.com>"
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
