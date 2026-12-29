"""Controleer de losse bestanden en maak per dossier een offline te openen webpagina."""
import base64
from html import escape
import json
from pathlib import Path
import re
import shutil
import struct
from urllib.parse import urlencode

HIER = Path(__file__).resolve().parent


def controleer_model(pad, meting):
    with pad.open("rb") as f:
        kop, versie, grootte, n, soort = struct.unpack("<4sIII4s", f.read(20))
        if (kop, versie, grootte, soort) != (b"glTF", 2, pad.stat().st_size, b"JSON"):
            raise ValueError(f"Ongeldige GLB in {pad}")
        doc = json.loads(f.read(n))
    mesh, = doc["meshes"]
    deel, = mesh["primitives"]
    pos, nor = [doc["accessors"][deel["attributes"][k]] for k in ("POSITION", "NORMAL")]
    drie = doc["accessors"][deel["indices"]]["count"] // 3
    if meting and (drie != meting.get("driehoeken_glb", meting["driehoeken"]) or grootte != meting["bytes"]):
        raise ValueError(f"GLB wijkt af van model.json in {pad}")
    if not pos["count"] == nor["count"] == pad.with_suffix(".ao").stat().st_size:
        raise ValueError(f"Occlusie hoort niet bij het aantal punten van {pad}")


def afmetingen(pad):
    with pad.open("rb") as f:
        h = f.read(24)
        if h[:8] != b"\x89PNG\r\n\x1a\n" or h[12:16] != b"IHDR":
            raise ValueError(f"Geen PNG in {pad}")
        return struct.unpack(">II", h[16:24])


def bundel(uit, sleutel, kaart, fotos, referenties):
    map_ = uit / sleutel
    modellen = map_ / "modellen"
    rapport = json.loads((map_ / "metingen/model.json").read_text())
    maten = json.loads((map_ / "metingen/aanzichten.json").read_text())
    if not (modellen / kaart["blend"]).is_file():
        raise FileNotFoundError(kaart["blend"])
    for k in maten:
        afmetingen(map_ / "metingen" / (k + ".png"))
    reeks = {}
    for foto in fotos:
        stand, licht, model = Path(foto).stem.split("-")
        groep = reeks.setdefault(stand, {}).setdefault(licht, {})
        groep[model] = afmetingen(map_ / "beelden" / foto)
    for stand in (*kaart["standpunten"], *kaart.get("bronnen", {})):
        for licht, groep in reeks[stand].items():
            if not {"main", "proef"} <= groep.keys() or len(set(groep.values())) != 1:
                raise ValueError(f"Geen passend beeldpaar bij {stand} / {licht}")
    # Bestanden van schijf mogen geen fetch() doen. Alleen bij openen van de 3D-tab de bytes inladen.
    pakket = {"m": {}, "ao": {}}
    for model, aantal in kaart.get("referentiemodel", {}).items():
        rapport[model].setdefault("driehoeken_glb", aantal)
    for model in (*rapport, kaart["context"]):
        pad = modellen / (model + ".glb")
        controleer_model(pad, rapport.get(model))
        for soort, ext in (("m", ".glb"), ("ao", ".ao")):
            pakket[soort][model] = base64.b64encode(pad.with_suffix(ext).read_bytes()).decode("ascii")
    (modellen / "lokaal.js").write_text("Object.assign(data," + json.dumps(pakket) + ");\n")
    lokaal = map_ / "bronnen"
    if referenties:
        lokaal.mkdir(exist_ok=True)
        for nr in kaart.get("bronnen", {}):
            shutil.copyfile(referenties / f"{nr}.jpg", lokaal / f"{nr}.jpg")
    elif lokaal.exists():
        raise ValueError("In deze map staan lokale bronnen. Gebruik --met-fotos of kies een schone uitvoermap.")
    overzicht = HIER / f"{sleutel}-plaatsen.html"
    gegevens = dict(id=sleutel, kaart=kaart, r=rapport, maten=maten, reeks=reeks, lokaal=bool(referenties))
    plaatsen = ""
    if referenties and overzicht.is_file():
        pagina = overzicht.read_text()
        opnamen = []
        for naam in kaart["station"].get("aanzichten", {}):
            if not re.fullmatch(r"[a-z0-9_]+-[a-z0-9_]+", naam):
                raise ValueError(f"Ongeldige sleutel voor een aanzicht: {naam}")
            zuil, _, kant = naam.partition("-")
            label = f"{zuil.upper()} · Naar het {kant}"
            link = open_3d = ""
            if "kijker" in kaart:
                url = escape(kaart["kijker"] + "&" + urlencode({"aanzicht": naam}))
                doel = f'href="{url}" target="_blank" rel="noopener"'
                link = f'<a {doel} aria-label="{label}">Naar het {kant} ↗</a>'
                open_3d = f'<a {doel} aria-label="{label} in 3D">3D ↗</a>'
            pagina = pagina.replace(f"<!--{naam}-->", link)
            beeld = f"webbeelden/{naam}.png"
            if (map_ / beeld).is_file():
                b, h = afmetingen(map_ / beeld)
                gegevens.setdefault("webbeelden", {})[naam] = beeld
                opnamen.append(f"""<figure>
                  <a class="klik" href="{beeld}"><img width="{b}" height="{h}" loading="lazy"
                     src="{beeld}" alt="{label} in de stationskijker"></a>
                  <figcaption><a href="#{zuil}">{label}</a>{open_3d}</figcaption>
                </figure>""")
        if opnamen:
            spring = '<a href="#webbeelden">Bekijk de webbeelden ↓</a>'
            beelden = '<section id="webbeelden"><h2>In het webmodel</h2><p>Kies een beeld om het te vergroten of de naam van de zuil voor de archieffoto.</p>'
            beelden += '<div class="opnamen">' + "".join(opnamen) + '</div></section>'
            pagina = pagina.replace("<!--naar-webbeelden-->", spring).replace("<!--webbeelden-->", beelden)
        (map_ / "plaatsen.html").write_text(pagina)
        gegevens["plaatsen"] = "plaatsen.html"
        plaatsen = '<p><a href="plaatsen.html">Bekijk alle plekken in de hal →</a></p>'
    if (map_ / "station.png").is_file():
        gegevens["stationbeeld"] = afmetingen(map_ / "station.png")
    js = json.dumps(gegevens, ensure_ascii=False, indent=2)
    (map_ / "dossier.json").write_text(js + "\n")
    html = (HIER / "dossier.html").read_text().replace("__PLAATSEN__", plaatsen).replace("__DATA__", js.replace("<", "\\u003c"))
    (map_ / "index.html").write_text(html.replace("__TITEL__", escape(kaart["titel"])))
    for f in ("stijl.css", "dossier.js", "kijker.js"):
        shutil.copyfile(HIER / f, uit / f)
    catalogus(uit)


def catalogus(uit):
    delen, index = [], []
    for pad in sorted(uit.glob("*/dossier.json")):
        d = json.loads(pad.read_text())
        kaart, sleutel = d["kaart"], pad.parent.name
        index.append(dict(id=sleutel, titel=kaart["titel"], ruimte=kaart["ruimte"], code=kaart["code"],
                          dossier=sleutel + "/dossier.json", pagina=sleutel + "/index.html"))
        kop = escape(kaart["titel"])
        info = escape(kaart["code"] + " · " + kaart["ruimte"])
        beeld = f'{escape(sleutel)}/beelden/{escape(next(iter(kaart["standpunten"])))}-bewolkt-proef.png'
        url = escape(sleutel) + "/index.html"
        station = ""
        plaatsen = ""
        if d.get("plaatsen"):
            plaatsen = f'<a href="{escape(sleutel)}/plaatsen.html">Plekken in de hal</a>'
        if "kijker" in kaart:
            station = f'<a href="{escape(kaart["kijker"])}" target="_blank" rel="noopener">In het station ↗</a>'
        delen.append(f"""<article class="kaart">
          <a href="{url}"><img src="{beeld}" alt="{kop}"></a>
          <div><p class="mini">{info}</p><h2><a href="{url}">{kop}</a></h2>
          <p>{escape(kaart["plek"])}</p><p>{escape(kaart["omschrijving"])}</p>
          <div class="kader"><a class="open" href="{url}#vorm">Draai in 3D</a>
          <a href="{url}#licht">Vergelijk beelden</a><a href="{url}#bron">Bronnen</a>
          {plaatsen}<a href="{url}#metingen">Bestanden en maten</a>{station}</div></div></article>""")
    (uit / "collectie.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n")
    (uit / "index.html").write_text(f"""<!doctype html>
<html lang="nl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ornamenten · Station Nijmegen</title><link rel="icon" href="data:,"><link rel="stylesheet" href="stijl.css">
<header><div><div class="mini">Oud Nijmegen &nbsp; / &nbsp; G0228 &nbsp; / &nbsp; Station Nijmegen</div>
<h1>Ornamenten</h1></div><a href="collectie.json" download>Catalogus ↓</a></header>
<main>{''.join(delen)}</main></html>""")
