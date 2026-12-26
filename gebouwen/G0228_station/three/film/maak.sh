#!/bin/zsh
# Maakt de film die speelt terwijl het model laadt, liggend en staand, met alles wat de speler (web/film/speler.js) nodig heeft.
#
#   three/film/maak.sh [klaar]
#
# Met 'klaar' stopt het voor de opname: de film staat dan als webpagina in three/cache/film/liggend/ en staand/, om vooraf te bekijken.
#
# Haalt de foto's op die er nog niet zijn, knipt ze uit, neemt beide films op en zet alles klaar in three/uit/film/. Daarna zet
#   THREE_FILM=1 node three/gereedschap/pak.mjs --alleen-web
# de film in three/site/. Werkbestanden staan in three/cache/film/. Die mappen komen niet in git: er zitten archieffoto's in.
# Duur op de Mac mini M1: ongeveer vier minuten. Wat er nodig is en hoe je iets verandert, staat in LEESMIJ.md.
set -eu
zmodload zsh/mathfunc
FILM="${0:A:h}"; THREE="${FILM:h}"
WERK="$THREE/cache/film"
UIT="${THREE_FILM_UIT:-$THREE/uit/film}"
PY=("${PYTHON:-python3}" -B)
NM="$FILM/node_modules"
typeset -A BREED HOOG WEB
BREED=(liggend 2240 staand 1080); HOOG=(liggend 1170 staand 2200)      # het doek: MAAT in film.js
WEB=(liggend 1920:1002 staand 942:1920)                                # hoogstens 1920: dat speelt elke telefoon soepel af
stop() { echo "GESTOPT: $*" >&2; exit 1 }

for p in node ffmpeg; do whence -p $p > /dev/null || stop "$p is niet gevonden"; done
$PY -c "import cv2, numpy" 2> /dev/null || stop "Python heeft opencv en numpy nodig, zie LEESMIJ.md"
[ -d "$NM/hyperframes" ] || stop "npm ci --ignore-scripts in three/film is nog niet gedaan"
BROWSER="${CHROMIUM:-}"
if [ -z "$BROWSER" ]; then
  kies=("$HOME"/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell(Nn))
  BROWSER="${kies[-1]:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
fi
[ -x "$BROWSER" ] || stop "geen browser gevonden: headless Chromium van Playwright of Google Chrome, of zet CHROMIUM"
# HyperFrames: geen gebruiksmetingen, geen updates en niets extra's installeren
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_SKIP_SKILLS=1
export HYPERFRAMES_NO_AUTO_INSTALL=1 HYPERFRAMES_NO_OPTIONAL_INSTALL=1
export HYPERFRAMES_CONFIG_DIR="$WERK/hyperframes" HYPERFRAMES_CACHE_DIR="$WERK/hyperframes" HYPERFRAMES_BROWSER_PATH="$BROWSER"
mkdir -p "$WERK/papier" "$UIT"

echo "1/5 foto's ophalen"
$PY "$FILM/haal.py" "$WERK"

echo "2/5 foto's knippen"
$PY -c 'import json, sys; print("\n".join(n for n, m in json.load(open(sys.argv[1])).items() if "snee" in m))' "$FILM/knipsels.json" \
  | xargs -P 4 -n 1 $PY "$FILM/knip.py" "$WERK" & knip=$!
$PY "$FILM/voorgevel.py" "$WERK" & gevel=$!
wait $knip; wait $gevel
$PY - "$WERK" <<'P'
import glob, json, os, sys
maten = {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(sys.argv[1] + "/papier/*.json"))}
open(sys.argv[1] + "/maten.js", "w").write("window.MATEN = " + json.dumps(maten) + ";\n")
P

echo "3/5 film klaarzetten"
pagina() { sed -e "s/{{maat}}/$1/g" -e "s/{{b}}/${BREED[$1]}/g" -e "s/{{h}}/${HOOG[$1]}/g" -e "s/{{duur}}/$2/g" "$FILM/film.html" > "$WERK/$1/index.html" }
for m in liggend staand; do
  A="$WERK/$m/assets"
  rm -rf "$A"; mkdir -p "$A/letters" "$A/papier"
  cp "$FILM/film.js" "$FILM/film.css" "$WERK/maten.js" "$NM/gsap/dist/gsap.min.js" "$A/"
  cp "$WERK"/papier/*.webp "$A/papier/"
  for l in jost/600 jost/800 figtree/900 fira-sans/900 archivo-black/400 caprasimo/400 bevan/400 abril-fatface/400 limelight/400 amarante/400 gravitas-one/400; do
    cp "$NM/@fontsource/${l%/*}/files/${l%/*}-latin-${l#*/}-normal.woff2" "$A/letters/${l%/*}-${l#*/}.woff2"
  done
  cp "$NM/@fontsource/fira-sans/files/fira-sans-latin-900-italic.woff2" "$A/letters/fira-sans-900i.woff2"
  # de browser bouwt de film op: in data-slot staan de maten van het laatste beeld en de duur
  pagina $m 0
  "$BROWSER" --headless --allow-file-access-from-files --virtual-time-budget=20000 --dump-dom "file://$WERK/$m/index.html" > "$WERK/slot_$m.html" 2> /dev/null
  duur="$(grep -o '&quot;duur&quot;:[0-9.]*' "$WERK/slot_$m.html" | cut -d: -f2)"
  [ -n "$duur" ] || stop "de film ($m) wordt niet opgebouwd: open $WERK/$m/index.html in een browser en kijk naar de fouten"
  pagina $m "$(printf '%.1f' $(( int(duur * 10) / 10.0 )))"
done

if [ "${1:-}" = klaar ]; then echo "klaar om te bekijken: $WERK/liggend en $WERK/staand"; exit 0; fi

echo "4/5 opnemen"
for m in liggend staand; do
  (cd "$WERK/$m" && node "$NM/hyperframes/bin/hyperframes.mjs" render -o "$WERK/$m.mp4" --quality looks --fps 60 --workers 3 --quiet) > "$WERK/opname_$m.log" 2>&1 \
    || { tail -5 "$WERK/opname_$m.log"; stop "de opname ($m) mislukte, zie $WERK/opname_$m.log" }
done

echo "5/5 inpakken"
# H.264, want dat kan elke telefoon. 60 beelden per seconde, want de beelden schuiven over het hele scherm. De kleurcurve heet hier sRGB: dan geeft Safari de video dezelfde kleur als de pagina
inpakken() {
  ffmpeg -v error -y -i "$WERK/$1.mp4" -vf "scale=${WEB[$1]}:flags=lanczos,setparams=color_trc=iec61966-2-1" -an -c:v libx264 -profile:v high -level 4.2 \
    -pix_fmt yuv420p -color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 -preset slow -tune animation -crf 24 -g 120 -movflags +faststart "$UIT/$1.mp4"
  ffmpeg -v error -y -i "$UIT/$1.mp4" -frames:v 1 "$WERK/begin_$1.png"
  $PY -c 'import cv2, sys; cv2.imwrite(sys.argv[2], cv2.imread(sys.argv[1]), [cv2.IMWRITE_WEBP_QUALITY, 74])' "$WERK/begin_$1.png" "$UIT/begin_$1.webp"
}
inpakken liggend & l=$!; inpakken staand & s=$!
wait $l; wait $s
cp "$WERK/papier/voor-heel.webp" "$UIT/voor.webp"
cp "$WERK/liggend/assets/letters/jost-600.woff2" "$WERK/liggend/assets/letters/jost-800.woff2" "$UIT/"
cp "$NM/@fontsource/jost/LICENSE" "$UIT/jost-licentie.txt"
$PY "$FILM/gegevens.py" "$WERK" "$UIT/gegevens.js"
du -ch "$UIT"/* | awk '{ n = split($2, d, "/"); print "  " $1, d[n] }'
