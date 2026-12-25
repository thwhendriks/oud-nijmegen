#!/usr/bin/env python3
"""Bouwt de three.js-kijker opnieuw als er op `main` iets aan het station is veranderd, en zet hem online.

De job draait op de Mac mini, in een eigen kloon van de repository (standaard ~/Developer/oud-nijmegen-render),
los van de werkmappen van de agents. launchd start hem elk kwartier. Hij bouwt alleen wat op `main` staat;
pull requests en andere branches kijkt hij niet naar.

    job.py installeer [--cache MAP]   kloon en launchd-taak klaarzetten (nog niet aan)
    job.py aan | uit                  de launchd-taak starten of stoppen
    job.py pauze | verder             tijdelijk niets doen, de taak blijft staan
    job.py stand                      wat staat er online, wat staat er op main, wat deed de job het laatst
    job.py tik [--droog]              wat launchd draait; --droog zegt alleen wat hij zou doen
    job.py bouw [--niet-publiceren]   nu bouwen, zonder te wachten op rust of een vrije Blender

Verloop van een tik:
1. main ophalen. Is de laatste commit al afgehandeld: klaar.
2. Is er korter dan RUST geleden iets samengevoegd: volgende keer verder, dan gaan er meer in één bouw.
3. Kijken wat er veranderde sinds de versie die online staat (die staat in de commit op gh-pages):
   niets voor de kijker, alleen de pagina (three/web: een minuut werk) of het model.
4. Voor het model wachten tot er geen andere Blender op de achtergrond draait.
5. Bouwen, inpakken, controleren (bestanden, grenzen voor de telefoon, een proefrit in een browser).
6. Alleen als alles klopt: publiceren met publiceer.sh, kijken of de nieuwe versie er echt staat, en beelden
   van voor en na bij de commit zetten. Klopt er iets niet, dan blijft de oude versie staan.

De uitkomst staat als vinkje of kruisje bij de commit op main. Een mislukte commit probeert de job niet uit
zichzelf opnieuw (`job.py bouw` wel); bij een volgende merge begint hij weer.
"""
import argparse
import datetime
import fcntl
import glob
import hashlib
import json
import math
import os
import plistlib
import re
import shutil
import signal
import struct
import subprocess
import sys
import tarfile
import time
import tomllib
import traceback
import urllib.request

GEBOUW = "gebouwen/G0228_station"
THREE = GEBOUW + "/three"
BASIS = os.environ.get("RENDERJOB_MAP") or os.path.expanduser("~/Developer/oud-nijmegen-render")
KLOON = os.path.join(BASIS, "repo")
LOGS = os.path.join(BASIS, "logs")
STAND = os.path.join(BASIS, "stand.json")
PAUZE = os.path.join(BASIS, "pauze")
LABEL = "nl.oud-nijmegen.render"
PLIST = os.path.expanduser(f"~/Library/LaunchAgents/{LABEL}.plist")
URL = "https://thwhendriks.github.io/oud-nijmegen/three/"
CONTEXT = "three.js-kijker"      # de naam bij het vinkje op GitHub
BEELDENMAP = "1"                 # map op de branch review-beelden: het issue van het station
TIK_S = 15 * 60
RUST_S = 20 * 60
BLENDER_MAX_S = 4 * 3600
RUIMTE_GB = 5
PAD = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"

# Wat de kijker niet verandert. Al het andere in de map van het gebouw telt als model.
NIET = re.compile(r"\.md$|/\.gitignore$|^%s/(boom|voorbeeld|hulp|aanzichten\.toml)|^%s/(vergelijking/|gereedschap/(job\.py|proefrit\.mjs|publiceer\.sh|beelden\.sh)$)"
                  % (re.escape(GEBOUW), re.escape(THREE)))


class Mislukt(Exception):
    """Een fout met een korte uitleg die openbaar bij de commit mag staan."""


def log(*a):
    print(datetime.datetime.now().strftime("%d-%m %H:%M:%S"), *a, flush=True)


def doe(*args, cwd=None, mag=False, invoer=None, tijd=600):
    r = subprocess.run(args, cwd=cwd or KLOON, capture_output=True, text=True, input=invoer, timeout=tijd,
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if r.returncode and not mag:
        raise RuntimeError(f"{' '.join(args[:3])}: {(r.stderr or r.stdout).strip()[-400:]}")
    return r


def git(*args, **k):
    return doe("git", *args, **k).stdout.strip()


def haal_op():
    git("fetch", "-q", "origin", "main", "gh-pages")


def repo_naam():
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", git("remote", "get-url", "origin"))
    return m and m.group(1)


# ---------------------------------------------------------------- stand
def lees_stand():
    try:
        with open(STAND) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def schrijf_stand(**nieuw):
    s = {**lees_stand(), **nieuw}
    with open(STAND + ".nieuw", "w") as f:
        json.dump(s, f, indent=1, ensure_ascii=False)
    os.replace(STAND + ".nieuw", STAND)


# ---------------------------------------------------------------- GitHub en meldingen
def meld_commit(sha, staat, tekst):
    """Het vinkje, kruisje of bolletje bij de commit. Lukt dat niet, dan gaat de bouw gewoon door."""
    log(f"{staat}: {tekst}")
    repo = repo_naam()
    if not repo:
        return
    r = doe("gh", "api", f"repos/{repo}/statuses/{sha}", "-f", f"state={staat}", "-f", f"context={CONTEXT}",
            "-f", f"description={tekst[:139]}", "-f", f"target_url={URL}", mag=True)
    if r.returncode:
        log("melden op GitHub mislukte:", r.stderr.strip()[-200:])


def meld_mac(tekst):
    script = "on run a\ndisplay notification (item 1 of a) with title \"Oud-Nijmegen: three.js-kijker\"\nend run"
    subprocess.run(["osascript", "-e", script, tekst], capture_output=True)


# ---------------------------------------------------------------- wat is er te doen?
def online():
    """De commit waaruit de versie op gh-pages is gebouwd (publiceer.sh schrijft die in het bericht), of None."""
    m = re.search(r"^Gebouwd uit ([0-9a-f]{7,40})\b", git("log", "-1", "--format=%B", "origin/gh-pages", "--", "three"), re.M)
    if not m:
        return None
    return git("rev-parse", "-q", "--verify", m.group(1) + "^{commit}", mag=True) or None


def soort(bestanden):
    raak = [b for b in bestanden if (b.startswith(GEBOUW + "/") or b == "scripts/blender.sh") and not NIET.search(b)]
    if not raak:
        return "niets", raak
    if all(b.startswith(THREE + "/web/") for b in raak):
        return "web", raak
    return "model", raak


def te_doen(sha):
    van = online()
    if van is None:
        return "model", ["(onbekend waaruit de versie online is gebouwd)"]
    # -z: ook namen met bijzondere tekens komen er ongeschonden uit; --no-renames: een verplaatst bestand telt dubbel
    return soort([b for b in git("diff", "-z", "--name-only", "--no-renames", van, sha).split("\0") if b])


def andere_blender():
    """Procesnummers van Blenders die op de achtergrond rekenen. Een open venster telt niet mee."""
    uit = []
    for regel in doe("ps", "-axo", "pid=,comm=", cwd="/").stdout.splitlines():
        pid, _, comm = regel.strip().partition(" ")
        if os.path.basename(comm.strip()).lower() != "blender":
            continue
        args = doe("ps", "-o", "args=", "-p", pid, cwd="/", mag=True).stdout
        if re.search(r"\s(--background|-b)(\s|$)", args):
            uit.append(int(pid))
    return uit


# ---------------------------------------------------------------- bouwen
def draai(args, logpad, tijd, env=None):
    """Draait een lange opdracht met de uitvoer in een logbestand; bij te lang duren stopt alles wat hij startte."""
    with open(logpad, "a") as f:
        f.write(f"\n== {' '.join(args)}\n")
        f.flush()
        p = subprocess.Popen(args, cwd=KLOON, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                             env={**os.environ, **(env or {})}, start_new_session=True)
        try:
            return p.wait(tijd)
        except BaseException as e:
            os.killpg(p.pid, signal.SIGTERM)
            try:
                p.wait(20)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            if isinstance(e, subprocess.TimeoutExpired):
                return -1
            raise


def voorwaarden():
    """Wat vooraf te zien is, vooraf controleren: niet pas na een uur bouwen."""
    for prog in ("node", "npm", "basisu", "sips", "gh", "caffeinate"):
        if not shutil.which(prog):
            raise Mislukt(f"{prog} is niet gevonden op de Mac")
    vrij = shutil.disk_usage(BASIS).free / 1e9
    if vrij < RUIMTE_GB:
        raise Mislukt(f"te weinig schijfruimte op de Mac ({vrij:.1f} GB vrij)")
    if git("config", "--bool", "commit.gpgsign", mag=True) == "true":
        r = doe("git", "commit-tree", "-S", "HEAD^{tree}", "-m", "proef", mag=True, tijd=60)
        if r.returncode:
            log(r.stderr.strip()[-300:])
            raise Mislukt("een commit ondertekenen lukt niet: is de SSH-sleutel geladen op de Mac?")
    if doe("git", "push", "--dry-run", "origin", "origin/gh-pages:refs/heads/gh-pages", mag=True).returncode:
        raise Mislukt("pushen naar gh-pages lukt niet vanaf de Mac")


def van_gh_pages(pad, doel):
    """Zet three/<pad> zoals het online staat in de map doel. Geeft False als het daar niet staat."""
    if not git("ls-tree", "origin/gh-pages", f"three/{pad}".rstrip("/")):
        return False
    tar = os.path.join(BASIS, "gh-pages.tar")
    git("archive", "-o", tar, "origin/gh-pages", f"three/{pad}".rstrip("/"))
    tijdelijk = os.path.join(BASIS, "gh-pages")
    shutil.rmtree(tijdelijk, ignore_errors=True)
    with tarfile.open(tar) as t:
        t.extractall(tijdelijk, filter="data")
    shutil.rmtree(doel, ignore_errors=True)
    os.makedirs(os.path.dirname(doel), exist_ok=True)
    shutil.move(os.path.join(tijdelijk, "three", pad).rstrip("/"), doel)
    shutil.rmtree(tijdelijk, ignore_errors=True)
    os.remove(tar)
    return True


def gereedschap(logpad):
    g = os.path.join(KLOON, THREE, "gereedschap")
    with open(os.path.join(g, "package-lock.json"), "rb") as f:
        som = hashlib.sha256(f.read()).hexdigest()
    merk = os.path.join(g, "node_modules", ".slot")
    if os.path.exists(merk) and open(merk).read() == som:
        return
    if draai(["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--prefix", g], logpad, 900):
        raise Mislukt("de npm-pakketten installeren mislukte")
    with open(merk, "w") as f:
        f.write(som)


def bouw(wat, logpad):
    t = os.path.join(KLOON, THREE)
    site, uit = os.path.join(t, "site"), os.path.join(t, "uit")
    gereedschap(logpad)
    pak = ["node", os.path.join(t, "gereedschap", "pak.mjs")]
    if wat == "web":
        # het model blijft zoals het online staat; alleen pagina, code en three.js opnieuw
        if not van_gh_pages("", site):
            raise Mislukt("de versie die online staat is niet gevonden op gh-pages")
        shutil.rmtree(uit, ignore_errors=True)
        if draai([*pak, "--alleen-web"], logpad, 600):
            raise Mislukt("inpakken van de pagina mislukte")
        return
    shutil.rmtree(uit, ignore_errors=True)
    shutil.rmtree(site, ignore_errors=True)
    code = draai(["caffeinate", "-i", os.path.join(KLOON, "scripts", "blender.sh"), "--background", "--python-exit-code", "1",
                  "--python", os.path.join(KLOON, GEBOUW, "bouw.py"), "--", "--three"], logpad, BLENDER_MAX_S)
    if code == -1:
        raise Mislukt(f"Blender was na {BLENDER_MAX_S // 3600} uur nog niet klaar")
    if code or not os.path.exists(os.path.join(uit, "scene.json")):
        raise Mislukt("de bouw in Blender mislukte" + laatste_fout(logpad))
    if draai(["caffeinate", "-i", *pak], logpad, 1800):
        raise Mislukt("inpakken voor het web mislukte")
    # De foto's onder de kijker maakt deze job niet (anderhalf uur extra, met beelden.sh): die blijven zoals ze zijn.
    van_gh_pages("beelden", os.path.join(site, "beelden"))


def laatste_fout(logpad):
    with open(logpad, errors="replace") as f:
        fouten = re.findall(r"^(\w*(?:Error|Exception)\b.*)$", f.read(), re.M)
    # het bericht is openbaar: geen paden van deze computer
    return ": " + re.sub(r"/\S*/", "", fouten[-1])[:90] if fouten else ""


# ---------------------------------------------------------------- controleren
def ktx2_maat(pad):
    with open(pad, "rb") as f:
        kop = f.read(48)
    if kop[:12] != b"\xabKTX 20\xbb\r\n\x1a\n":
        raise ValueError("geen KTX2")
    return struct.unpack("<2I", kop[20:28])


def driehoeken(pad):
    with open(pad, "rb") as f:
        kop = f.read(20)
        if kop[:4] != b"glTF":
            raise ValueError("geen GLB")
        j = json.loads(f.read(struct.unpack("<I", kop[12:16])[0]))
    acc = j["accessors"]
    # Met detailniveaus (niveaus.mjs) staan alle niveaus in één lijst; "fijnst" is wat er hoogstens in beeld komt.
    per = [sum((p.get("extras") or {}).get("fijnst") or acc[p["indices"] if "indices" in p else p["attributes"]["POSITION"]]["count"] // 3 for p in m["primitives"]) for m in j["meshes"]]
    return sum(per[n["mesh"]] for n in j["nodes"] if "mesh" in n)


def controleer(site, grens):
    """Controles zonder browser. Geeft (fouten, maten)."""
    fouten = []
    data = os.path.join(site, "data")

    def moet(pad):
        p = os.path.join(site, pad)
        if not os.path.isfile(p) or not os.path.getsize(p):
            fouten.append(f"{pad} ontbreekt of is leeg")
            return None
        return p

    for f in ("index.html", "kijker.js", "beelden.js", "lib/three/build/three.module.js", "lib/three/LICENSE",
              "data/binnen.glb", "data/buiten.glb", "data/binnen_licht.glb", "data/buiten_licht.glb", "niveaus.js",
              "data/binnen.niveaus.bin", "data/buiten.niveaus.bin", "data/binnen_licht.niveaus.bin", "data/buiten_licht.niveaus.bin"):
        moet(f)
    if not glob.glob(os.path.join(site, "beelden", "*.jpg")):
        fouten.append("de foto's onder de kijker ontbreken")
    p = moet("data/scene.json")
    if not p:
        return fouten, {}
    tel = moet("data/scene_licht.json")
    if not tel:
        return fouten, {}

    # elk bestand dat scene.json noemt moet er zijn; scene_licht.json is die van de telefoon
    def noemt(o):
        if isinstance(o, dict):
            for v in o.values():
                yield from noemt(v)
        elif isinstance(o, list):
            for v in o:
                yield from noemt(v)
        elif isinstance(o, str) and re.fullmatch(r"[\w.-]+\.(png|hdr)", o):
            yield o
    for pad, m in ((p, "tex"), (tel, "tex_licht")):
        with open(pad) as f:
            scene = json.load(f)
        for naam in sorted(set(noemt([scene.get("materialen"), scene.get("groepen"), scene.get("omgeving")])) | {"hemel.png"}):
            moet("data/" + naam if naam.endswith(".hdr") else f"data/{m}/{naam[:-4]}.ktx2")
    if fouten:
        return fouten, {}

    maten = [ktx2_maat(f) for f in glob.glob(os.path.join(data, "tex_licht", "*.ktx2"))]
    m = {
        "licht_texels_m": sum(w * h for w, h in maten) * 4 / 3 / 1e6,
        "licht_textuur_px": max(max(wh) for wh in maten),
        "licht_driehoeken_m": sum(driehoeken(os.path.join(data, f"{z}_licht.glb")) for z in ("binnen", "buiten")) / 1e6,
        "licht_download_mb": sum(os.path.getsize(f) for g in ("*_licht.glb", "*_licht.niveaus.bin", "planten_licht.bin", "tex_licht/*", "*.hdr", "scene_licht.json") for f in glob.glob(os.path.join(data, g))) / 1e6,
    }
    namen = {"licht_texels_m": "miljoen texels textuur", "licht_textuur_px": "px voor een textuur",
             "licht_driehoeken_m": "miljoen driehoeken", "licht_download_mb": "MB download"}
    for k, v in m.items():                      # zonder grens in instellingen.toml: alleen melden
        if v > grens.get(k, math.inf):
            fouten.append(f"te zwaar voor de telefoon: {v:.4g} {namen[k]}, de grens is {grens[k]:g}")
    return fouten, m


def proefrit(site, beelden, vorige):
    r = doe("node", os.path.join(KLOON, THREE, "gereedschap", "proefrit.mjs"), site, beelden, *([vorige] if vorige else []), mag=True, tijd=1500)
    log(r.stderr.strip()[-500:]) if r.stderr.strip() else None
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return {"fouten": ["de proefrit in de browser gaf geen uitkomst"], "beelden": [], "tijden": {}}


# ---------------------------------------------------------------- publiceren
def staat_online(site, minuten=12):
    """Wacht tot GitHub Pages dezelfde pagina en hetzelfde model geeft als we net pushten."""
    def som(b):
        return hashlib.sha256(b).hexdigest()
    lokaal = {}
    for f in ("index.html", "data/scene.json", "data/scene_licht.json"):
        with open(os.path.join(site, f), "rb") as h:
            lokaal[f] = som(h.read())
    einde = time.time() + minuten * 60
    while True:
        try:
            if all(som(urllib.request.urlopen(f"{URL}{f}?job={int(time.time())}", timeout=30).read()) == s for f, s in lokaal.items()):
                return True
        except OSError as e:
            log("nog niet online:", e)
        if time.time() > einde:
            return False
        time.sleep(20)


def plaats_beelden(sha, uitslag, regels):
    """Beelden van voor en na op de branch review-beelden, en als opmerking bij de commit."""
    repo = repo_naam()
    args = []
    for b in uitslag["beelden"]:
        nieuw = os.path.join(os.path.dirname(b["pad"]), f"kijker-{sha[:7]}-{os.path.basename(b['pad'])}")
        os.replace(b["pad"], nieuw)
        args.append(f"{nieuw}::{b['naam']}" + (": links de vorige versie, rechts de nieuwe" if b["vergelijking"] else ""))
    if not args or not repo:
        return
    md = doe(sys.executable, os.path.join(KLOON, "scripts", "review_beelden.py"), BEELDENMAP, *args).stdout
    tekst = "\n".join([*regels, "", md])
    doe("gh", "api", f"repos/{repo}/commits/{sha}/comments", "--input", "-", invoer=json.dumps({"body": tekst}))


# ---------------------------------------------------------------- het geheel
def verwerk(sha, wat, publiceren=True):
    t0 = time.time()
    os.makedirs(LOGS, exist_ok=True)
    logpad = os.path.join(LOGS, f"{datetime.datetime.now():%Y%m%d-%H%M}-{sha[:7]}.log")
    for oud in sorted(glob.glob(os.path.join(LOGS, "2*.log")))[:-20]:
        os.remove(oud)
    log(f"{wat} bouwen uit {sha[:7]}, log: {logpad}")
    try:
        voorwaarden()
        meld_commit(sha, "pending", f"Bouwt sinds {datetime.datetime.now():%H:%M} een nieuwe versie" + (" (alleen de pagina)" if wat == "web" else ""))
        git("checkout", "-q", "--detach", "-f", sha)
        git("clean", "-fdq")                    # de cache en de uitvoer staan in .gitignore en blijven
        bouw(wat, logpad)

        site = os.path.join(KLOON, THREE, "site")
        with open(os.path.join(KLOON, THREE, "instellingen.toml"), "rb") as f:
            grens = tomllib.load(f)["controle"]
        fouten, maten = controleer(site, grens)
        log("maten:", {k: round(v, 2) for k, v in maten.items()})
        beelden = os.path.join(BASIS, "beelden")
        shutil.rmtree(beelden, ignore_errors=True)
        uitslag = {"beelden": [], "fouten": []}
        if not fouten:
            vorige = os.path.join(BASIS, "vorige")
            uitslag = proefrit(site, beelden, vorige if van_gh_pages("", vorige) else None)
            fouten = uitslag["fouten"]
        if fouten:
            for f in fouten:
                log("FOUT", f)
            raise Mislukt(fouten[0] + (f" (en nog {len(fouten) - 1})" if len(fouten) > 1 else ""))

        minuten = round((time.time() - t0) / 60)
        if not publiceren:
            meld_commit(sha, "success", f"Gebouwd en gecontroleerd in {minuten} min, niet gepubliceerd")
            schrijf_stand(afgehandeld=sha, uitkomst="gebouwd, niet gepubliceerd", wanneer=time.time())
            return True
        if draai([os.path.join(KLOON, THREE, "gereedschap", "publiceer.sh"), f"Three.js-kijker: automatisch gebouwd na een merge op main ({sha[:7]})"], logpad, 900):
            raise Mislukt("publiceren naar gh-pages mislukte")
        if not staat_online(site):
            raise Mislukt("gepubliceerd, maar GitHub Pages toont de nieuwe versie nog niet")
        meld_commit(sha, "success", f"Nieuwe versie staat online, gebouwd in {minuten} min")
        schrijf_stand(afgehandeld=sha, uitkomst="online", wanneer=time.time())
        meld_mac("De nieuwe versie staat online.")
        try:
            plaats_beelden(sha, uitslag, [
                f"De [three.js-kijker]({URL}) is opnieuw gebouwd uit deze commit en staat online ({minuten} min).",
                "", f"Lichte versie voor telefoons: {maten['licht_texels_m']:.1f} miljoen texels, {maten['licht_driehoeken_m']:.2f} miljoen driehoeken, {maten['licht_download_mb']:.0f} MB. "
                "De foto's onder de kijker zijn niet opnieuw gemaakt."])
        except Exception as e:                  # de versie staat al online: alleen de beelden ontbreken dan
            log("beelden plaatsen mislukte:", e)
        return True
    except Exception as e:
        openbaar = str(e) if isinstance(e, Mislukt) else "de job zelf liep vast"
        with open(logpad, "a") as f:
            f.write("\n" + traceback.format_exc())
        log("MISLUKT", e)
        schrijf_stand(afgehandeld=sha, uitkomst="mislukt: " + openbaar, wanneer=time.time(), log=logpad)
        meld_commit(sha, "failure", "Niet online gezet: " + openbaar)
        meld_mac("Niet online gezet: " + openbaar)
        return False


def tik(droog=False):
    if os.path.exists(PAUZE):
        return log("pauze: niets gedaan")
    try:
        haal_op()
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        return log("ophalen mislukte, volgende keer opnieuw:", e)
    sha = git("rev-parse", "origin/main")
    stand = lees_stand()
    if stand.get("afgehandeld") == sha:
        return log(f"niets nieuws op main ({sha[:7]})") if droog else None
    wat, raak = te_doen(sha)
    if wat == "niets":
        log(f"{sha[:7]}: niets voor de kijker veranderd")
        if not droog:
            schrijf_stand(afgehandeld=sha, uitkomst="niets te bouwen", wanneer=time.time())
            meld_commit(sha, "success", "Model en kijker niet veranderd, niets te bouwen")
        return None
    log(f"{sha[:7]}: {wat} veranderd, {len(raak)} bestand(en): {', '.join(os.path.basename(b) for b in raak[:6])}")
    stil = time.time() - int(git("log", "-1", "--first-parent", "--format=%ct", sha))
    if stil < RUST_S:
        return log(f"laatste merge {stil / 60:.0f} min geleden, wacht op {RUST_S // 60} min rust")
    bezig = andere_blender() if wat == "model" else []
    if bezig:
        log(f"Blender is bezig (proces {', '.join(map(str, bezig))}), volgende keer opnieuw")
        if not droog and stand.get("wacht") != sha:
            meld_commit(sha, "pending", "Wacht tot Blender op de Mac vrij is")
            schrijf_stand(wacht=sha)
        return None
    if droog:
        return log("zou nu bouwen")
    return verwerk(sha, wat)


def nu_bouwen(publiceren):
    haal_op()
    sha = git("rev-parse", "origin/main")
    wat, _ = te_doen(sha)
    return verwerk(sha, "web" if wat == "web" else "model", publiceren)


def toon_stand():
    haal_op()
    s = lees_stand()
    sha = git("rev-parse", "origin/main")
    van = online()
    aan = subprocess.run(["launchctl", "print", f"gui/{os.getuid()}/{LABEL}"], capture_output=True).returncode == 0
    print("Taak:    ", "aan" if aan else "uit", "(pauze)" if os.path.exists(PAUZE) else "")
    print("Online:   gebouwd uit", (van or "onbekend")[:7])
    print("Main:    ", sha[:7], "→", te_doen(sha)[0])
    if s.get("afgehandeld"):
        print("Laatst:  ", s["afgehandeld"][:7], s["uitkomst"], f"({datetime.datetime.fromtimestamp(s['wanneer']):%d-%m %H:%M})", s.get("log", "") if "mislukt" in s["uitkomst"] else "")


def installeer(cache):
    hier = os.path.dirname(os.path.abspath(__file__))
    if not os.path.isdir(os.path.join(KLOON, ".git")):
        bron = doe("git", "remote", "get-url", "origin", cwd=hier).stdout.strip()
        os.makedirs(BASIS, exist_ok=True)
        log("kloon maken in", KLOON)
        doe("git", "clone", "-q", bron, KLOON, cwd=BASIS, tijd=1800)
    if cache:
        doel = os.path.join(KLOON, THREE, "cache")
        for m in ("licht", "tegels"):
            shutil.copytree(os.path.join(cache, m), os.path.join(doel, m), dirs_exist_ok=True)
        log("bewaard licht en tegels overgenomen uit", cache)
    os.makedirs(LOGS, exist_ok=True)
    with open(PLIST, "wb") as f:
        plistlib.dump({
            "Label": LABEL,
            "ProgramArguments": [sys.executable, os.path.join(KLOON, THREE, "gereedschap", "job.py"), "tik"],
            "EnvironmentVariables": {"PATH": PAD, "LANG": "nl_NL.UTF-8", **({"RENDERJOB_MAP": BASIS} if "RENDERJOB_MAP" in os.environ else {})},
            "StartInterval": TIK_S,
            "RunAtLoad": True,
            "ProcessType": "Standard",          # niet vertraagd als achtergrondwerk: Blender moet door kunnen
            "StandardOutPath": os.path.join(LOGS, "job.log"),
            "StandardErrorPath": os.path.join(LOGS, "job.log"),
        }, f)
    log("klaargezet. Aanzetten: job.py aan")


def launchd(aan):
    doel = f"gui/{os.getuid()}"
    if aan:
        r = subprocess.run(["launchctl", "bootstrap", doel, PLIST], capture_output=True, text=True)
    else:
        r = subprocess.run(["launchctl", "bootout", f"{doel}/{LABEL}"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr.strip())
    log("de job staat", "aan" if aan else "uit")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="wat", required=True)
    s.add_parser("installeer").add_argument("--cache", help="map three/cache van een eerdere bouw, om mee te beginnen")
    s.add_parser("tik").add_argument("--droog", action="store_true")
    s.add_parser("bouw").add_argument("--niet-publiceren", action="store_true")
    for n in ("aan", "uit", "pauze", "verder", "stand"):
        s.add_parser(n)
    a = p.parse_args()
    os.environ["PATH"] = PAD + ":" + os.environ.get("PATH", "")
    if a.wat == "installeer":
        return installeer(a.cache)
    if a.wat in ("aan", "uit"):
        return launchd(a.wat == "aan")
    if not os.path.isdir(os.path.join(KLOON, ".git")):
        sys.exit("De job is nog niet geïnstalleerd: job.py installeer")
    if a.wat == "pauze":
        open(PAUZE, "w").close()
        return log("pauze: de job doet niets tot job.py verder")
    if a.wat == "verder":
        if os.path.exists(PAUZE):
            os.remove(PAUZE)
        return log("de job gaat verder")
    if a.wat == "stand":
        return toon_stand()
    # launchd stopt de job met SIGTERM: dan ook Blender stoppen (zie draai)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    # nooit twee tegelijk: een bouw van een uur en de volgende tik zitten elkaar anders in de weg
    with open(os.path.join(BASIS, "slot"), "w") as slot:
        try:
            fcntl.flock(slot, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return log("er draait al een bouw") if a.wat == "bouw" else None
        if a.wat == "bouw":
            sys.exit(0 if nu_bouwen(not a.niet_publiceren) else 1)
        tik(a.droog)


if __name__ == "__main__":
    main()
