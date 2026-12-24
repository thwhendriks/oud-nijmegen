#!/bin/zsh
# Maakt een nieuwe versie van de kijker in één keer: computer, telefoon, planten, inpakken en controleren. Publiceert niets.
#
#   three/gereedschap/alles.sh <commit>          alles achter elkaar
#   three/gereedschap/alles.sh <commit> --droog  alleen de voorwaarden nakijken en zeggen wat er nog moet gebeuren
#
# <commit> is wat er gebouwd moet worden; de werkmap moet daar precies op staan, zonder losse wijzigingen.
# Alles komt in three/cache/bak/<commit>/. three/uit, three/uit_telefoon en three/site blijven zoals ze zijn.
# Stopt hij onderweg, geef dan dezelfde opdracht nog eens: stappen die klaar zijn slaat hij over, en een
# afgebroken bak gaat verder na de laatste bakgang die af was (bouwlib/three_tussen.py).
set -u
cd "${0:A:h}/../.." || exit 1
COMMIT="$(git rev-parse -q --verify "${1:?geef de commit}^{commit}")" || { echo "onbekende commit: $1"; exit 1; }
DROOG="${2:-}"
BAK="$PWD/three/cache/bak/${COMMIT[1,8]}"
UIT="$BAK/uit"; TEL="$BAK/uit_telefoon"; SITE="$BAK/site"; LOG="$BAK/log"
PY=(/Applications/Blender.app/Contents/Resources/*/python/bin/python3*(N))
zeg() { echo "$(date +%H:%M) $*"; }
stop() { zeg "GESTOPT: $*"; exit 1; }
eis() { [ "$DROOG" = "--droog" ] && zeg "LET OP: $*" || stop "$*"; }      # bij een droge proef alleen melden
vrij() { df -k /System/Volumes/Data | awk 'END{print int($4/1048576)}'; }

[ "$(git rev-parse HEAD)" = "$COMMIT" ] || eis "de werkmap staat op $(git rev-parse --short HEAD), niet op ${COMMIT[1,8]}"
[ -z "$(git status --porcelain --untracked-files=no)" ] || eis "er zijn losse wijzigingen in de werkmap"
for p in node basisu sips caffeinate; do whence -p $p > /dev/null || stop "$p is niet gevonden"; done
[ -d three/gereedschap/node_modules/three ] || stop "npm ci in three/gereedschap is nog niet gedaan"
[ -n "${PY[1]:-}" ] || stop "het Python van Blender is niet gevonden"
[ "$(vrij)" -ge 6 ] || eis "nog maar $(vrij) GB vrij, er is 6 GB nodig"
# een stap die klaar is, heeft geen Blender meer nodig; de andere willen de machine voor zich alleen
if [ ! -f "$BAK/planten.klaar" ] && pgrep -x Blender > /dev/null; then eis "er draait al een Blender"; fi

stap() {  # stap <naam> <opdracht...>: slaat over wat klaar is; het log per stap in $LOG
  local naam="$1"; shift
  if [ -f "$BAK/$naam.klaar" ]; then zeg "$naam: was al klaar"; return; fi
  if [ "$DROOG" = "--droog" ]; then zeg "$naam: moet nog"; return; fi
  mkdir -p "$LOG"
  local t=$SECONDS
  zeg "$naam: begint ($(vrij) GB vrij)"
  "$@" >> "$LOG/$naam.log" 2>&1 || { tail -5 "$LOG/$naam.log" | cut -c1-300; stop "$naam mislukte, zie $LOG/$naam.log"; }
  touch "$BAK/$naam.klaar"
  zeg "$naam: klaar in $(( (SECONDS - t) / 60 )) min"
}

bouw() {  # bouw <uitvoermap> <opties van bouw.py>
  local uit="$1"; shift
  mkdir -p "$uit"
  caffeinate -i ../../scripts/blender.sh --background --python-exit-code 1 --python bouw.py -- "$@" --uit "$uit"
}
computer() { bouw "$UIT" --three && [ -s "$UIT/scene.json" ]; }
telefoon() { THREE_TELEFOON=1 bouw "$TEL" --three && [ -s "$TEL/scene.json" ]; }      # na de computer: neemt het licht van de hal over
planten() { bouw "$UIT" --three-planten && [ -s "$UIT/planten.json" ]; }
inpakken() {
  # de beelden onder de kijker: voorlopig die van de vorige versie
  [ -d "$UIT/beelden" ] || { [ -d three/uit/beelden ] && cp -R three/uit/beelden "$UIT/beelden"; }
  rm -rf "$SITE"
  THREE_UIT="$UIT" THREE_UIT_TELEFOON="$TEL" THREE_SITE="$SITE" caffeinate -i node three/gereedschap/pak.mjs
}
grenzen() {  # dezelfde controle als job.py: ontbreekt er iets, en blijft de telefoon binnen de grenzen van instellingen.toml?
  "${PY[1]}" -B - "$SITE" <<'P'
import sys, tomllib
sys.path.insert(0, "three/gereedschap")
import job
fouten, maten = job.controleer(sys.argv[1], tomllib.load(open("three/instellingen.toml", "rb"))["controle"])
print("maten:", {k: round(v, 2) for k, v in maten.items()})
print("\n".join("FOUT " + f for f in fouten) or "binnen de grenzen")
sys.exit(bool(fouten))
P
}
proefrit() {
  local vorige=(); [ -f three/site/data/scene.json ] && vorige=("$PWD/three/site")
  node three/gereedschap/proefrit.mjs "$SITE" "$BAK/beelden_proefrit" $vorige > "$BAK/proefrit.json" && cat "$BAK/proefrit.json" && grep -q '"fouten":\[\]' "$BAK/proefrit.json"
}
proeven() { [ ! -x three/cache/proeven/testlijst.sh ] || three/cache/proeven/testlijst.sh "$SITE" "$BAK/beelden_proeven"; }

zeg "versie ${COMMIT[1,8]}, uitvoer in $BAK"
stap computer computer
stap telefoon telefoon
stap planten planten
stap inpakken inpakken
stap grenzen grenzen
stap proefrit proefrit
stap proeven proeven
[ "$DROOG" = "--droog" ] && exit 0
grep -h "^maten:" "$LOG/grenzen.log" | tail -1
zeg "KLAAR. Niet gepubliceerd: de site staat in $SITE"
