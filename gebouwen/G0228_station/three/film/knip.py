"""Knipt het station uit de foto's: de lucht eraf en een schuine snee onderlangs, zoals papier met een schaar.

Gebruik:  python3 knip.py <werkmap> <naam> ...     (naam uit fotos.json; de maten staan in knipsels.json)

In:   <werkmap>/foto/<naam>.jpg
Uit:  <werkmap>/papier/<naam>.webp      het knipsel, met doorzicht
      <werkmap>/papier/<naam>.json      hoe groot het is, en waar de top en de voet van de toren staan
      <werkmap>/controle/<naam>.jpg     de foto met geel waar de lucht zat, om de rand na te kijken

Alle maten in knipsels.json gelden voor de foto op 1600 beeldpunten breed:
  toren_top, toren_voet   de toren van 1954. Daarop legt de film alle foto's van het nieuwe station op dezelfde plek
  gevel_top, gevel_voet   het beeld op de middengevel en de drempel eronder. Hetzelfde voor het oude station
  los_top, los_voet       twee punten boven elkaar in een los knipsel; 'hoog' zegt hoe ver die in het knipsel uit elkaar komen
  snee                    hoogte van de onderste snee, links en rechts
  breedte                 welk stuk van de foto meedoet, van links naar rechts
  gamma                   lichter (onder 1) of donkerder (boven 1)
  vorm                    de omtrek, met de hand aangewezen, als de lucht te veel op het gebouw lijkt
  ruw                     een grove omtrek, een stukje ruimer dan het gebouw: alleen daarbinnen wordt de lucht weggehaald.
                          Zo blijven spitsen, beelden en schoorstenen staan en doen draden, bomen en opschriften niet mee
  drempel                 bij ruw: hoeveel een beeldpunt van de lucht ernaast moet verschillen om bij het gebouw te horen
  bij, bij_na             vlakken die zeker bij het gebouw horen, vóór en na het verfijnen van de rand
  weg                     bij ruw: lucht die door iets anders wordt ingesloten en toch weg moet
"""
import json
import os
import sys

import cv2
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HIER, "knipsels.json"), encoding="utf-8") as _bestand:
    KNIPSELS = json.load(_bestand)
BREED = 1600
HOOG = {"toren": 870.0, "gevel": 800.0}     # zo hoog worden die in een knipsel, tenzij de foto daar te klein voor is
GEEL = np.uint8([23, 201, 255])


def grootste(masker):
    """Alleen het grootste aaneengesloten stuk."""
    _, nummers, maten, _ = cv2.connectedComponentsWithStats(masker)
    return (nummers == 1 + np.argmax(maten[1:, 4])).astype("uint8")


def zonder_gaten(masker):
    """Alles wat niet met de bovenrand in verbinding staat, hoort bij het gebouw: ook ramen waar je lucht door ziet."""
    _, nummers = cv2.connectedComponents(1 - masker)
    boven = np.unique(nummers[0])
    return (~np.isin(nummers, boven[boven > 0])).astype("uint8")


def langs_ruw(foto, maten):
    """Binnen de grove omtrek is alles gebouw wat afwijkt van de lucht er vlak buiten."""
    h, w = foto.shape[:2]
    ruim = np.zeros((h, w), "uint8")
    for vlak in maten["ruw"]:
        cv2.fillPoly(ruim, [np.int32(vlak)], 1)
    glad = cv2.GaussianBlur(foto, (0, 0), 0.9).astype("float32")
    effen = cv2.medianBlur(foto, 21).astype("float32")
    buiten = (cv2.dilate(ruim, np.ones((7, 7), "uint8")) == 0).astype("float32")
    # de lucht binnen de omtrek: het gewogen gemiddelde van de lucht erbuiten, van zo dichtbij als er genoeg van is
    lucht, gewicht = np.zeros_like(glad), np.zeros((h, w), "float32")
    for sigma in (10, 24, 60, 150):
        g = cv2.GaussianBlur(buiten, (0, 0), sigma)
        deel = np.clip(g * 12, 0, 1) * (1 - gewicht)
        lucht += cv2.GaussianBlur(effen * buiten[..., None], (0, 0), sigma) / np.maximum(g, 1e-4)[..., None] * deel[..., None]
        gewicht += deel
    lucht /= np.maximum(gewicht, 1e-4)[..., None]
    anders = np.sqrt(((glad - lucht) ** 2).mean(2))
    drempel = maten.get("drempel", 20)
    wel = ((anders > drempel) & (ruim > 0)).astype("uint8")
    wel = cv2.morphologyEx(wel, cv2.MORPH_CLOSE, np.ones((3, 3), "uint8"))
    dun = cv2.morphologyEx(wel, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    for vlak in maten.get("bij", []):
        cv2.fillPoly(dun, [np.int32(vlak)], 1)
    # gaten vullen: alles wat niet met de lucht buiten de omtrek verbonden is
    _, nummers = cv2.connectedComponents(1 - dun)
    open_lucht = np.unique(nummers[(ruim == 0) & (dun == 0)])
    dicht = (~np.isin(nummers, open_lucht[open_lucht > 0])).astype("uint8")
    for vlak in maten.get("weg", []):
        cv2.fillPoly(dicht, [np.int32(vlak)], 0)
    return cv2.GaussianBlur((grootste(dicht) * 255).astype("uint8"), (0, 0), 0.9)


def masker(foto, maten):
    """Waar op de foto (1600 breed) het gebouw staat, 0 tot 255."""
    h, w = foto.shape[:2]
    if "vorm" in maten:
        dubbel = np.zeros((h * 2, w * 2), "uint8")
        for vlak in maten["vorm"]:
            cv2.fillPoly(dubbel, [np.int32(np.float32(vlak) * 2)], 255, cv2.LINE_AA)
        return cv2.resize(dubbel, (w, h), interpolation=cv2.INTER_AREA)
    if "ruw" in maten:
        return langs_ruw(foto, maten)
    # In het blauw is het verschil tussen lucht en gebouw het grootst. Dunne palen en draden eerst weg.
    blauw = foto[..., 0].astype("float32")
    blauw = cv2.morphologyEx(blauw, cv2.MORPH_CLOSE, np.ones((3, 27)))
    blauw = cv2.morphologyEx(blauw, cv2.MORPH_CLOSE, np.ones((9, 3)))
    # De lucht als vloeiend vlak door de bovenrand, een paar keer bijgesteld met alles wat op lucht lijkt
    boven = int(0.10 * h)
    yy, xx = np.mgrid[0:h, 0:w]
    x, y = xx.ravel() / w, yy.ravel() / h
    X = np.stack([np.ones(h * w), x, y, x ** 2, y ** 2, (xx * yy).ravel() / (w * h)], 1).astype("float32")
    lucht = yy < boven
    for ronde in range(4):
        punten = np.flatnonzero(lucht.ravel())[::17]
        n = 3 if ronde == 0 else 6
        vlak = np.linalg.lstsq(X[punten][:, :n], blauw.ravel()[punten], rcond=None)[0]
        lijkt = ((X[:, :n] @ vlak).reshape(h, w) - blauw < 34).astype("uint8")
        lijkt[int(0.85 * h):] = 0
        _, nummers = cv2.connectedComponents(lijkt)
        houd = np.unique(nummers[0:max(3, boven // 2)])
        lucht = np.isin(nummers, houd[houd > 0])
    gebouw = cv2.morphologyEx((~lucht).astype("uint8"), cv2.MORPH_OPEN, np.ones((9, 9), "uint8"))
    gebouw = zonder_gaten(grootste(gebouw))
    for vlak in maten.get("bij", []):
        cv2.fillPoly(gebouw, [np.int32(vlak)], 1)
    # De rand verfijnen in een smalle band eromheen
    schijf = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))
    zeker, wellicht = cv2.erode(gebouw, schijf), cv2.dilate(gebouw, schijf)
    klas = np.where(zeker > 0, cv2.GC_FGD, np.where(wellicht > 0, np.where(gebouw > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD), cv2.GC_BGD)).astype("uint8")
    cv2.setRNGSeed(1)                                   # grabCut begint met toeval: zo komt er elke keer hetzelfde uit
    cv2.grabCut(foto, klas, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    gebouw = ((klas == cv2.GC_FGD) | (klas == cv2.GC_PR_FGD)).astype("uint8")
    gebouw = cv2.morphologyEx(gebouw, cv2.MORPH_OPEN, np.ones((3, 3), "uint8"))
    for vlak in maten.get("bij_na", []):
        cv2.fillPoly(gebouw, [np.int32(vlak)], 1)
    gebouw = zonder_gaten(grootste(gebouw))
    return cv2.GaussianBlur((gebouw * 255).astype("uint8"), (0, 0), 0.9)


def lees(werk, naam):
    """De foto op ware grootte, dezelfde foto op 1600 breed, en het masker. Schrijft ook het controlebeeld."""
    foto = cv2.imread(f"{werk}/foto/{naam}.jpg")
    s = BREED / foto.shape[1]
    klein = cv2.resize(foto, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    m = masker(klein, KNIPSELS.get(naam, {}))
    dekt = m[..., None] / 255.0
    os.makedirs(f"{werk}/controle", exist_ok=True)
    cv2.imwrite(f"{werk}/controle/{naam}.jpg", (klein * dekt + GEEL * (1 - dekt)).astype("uint8"), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return foto, klein, m


def vul(maat, vlakken, schaal=1.0, fijn=3):
    """Veelhoeken met een zachte rand, als masker van maat (breed, hoog)."""
    w, h = maat
    groot = np.zeros((h * fijn, w * fijn), "uint8")
    for vlak in vlakken:
        cv2.fillPoly(groot, [np.int32(np.round(np.float64(vlak) * schaal * fijn * 16))], 255, cv2.LINE_AA, 4)
    return cv2.resize(groot, (w, h), interpolation=cv2.INTER_AREA)


def snijrand(beeld, dekt):
    """Het witte randje van geknipt papier, net binnen de omtrek."""
    diep = cv2.distanceTransform((dekt > 127).astype("uint8"), cv2.DIST_L2, 5)
    rand = np.clip(1 - (diep - 1.0) / 1.6, 0, 1)[..., None] * 0.75
    return beeld * (1 - rand) + np.float32([0.93, 0.96, 0.97]) * rand


def toon(beeld, dekt, gamma, laag=0.5, hoog=99.5):
    """Licht en donker oprekken, gemeten binnen het knipsel."""
    a, b = np.percentile(beeld[dekt > 200], (laag, hoog))
    return np.clip((beeld - a * 0.8) / (b - a * 0.8), 0, 1) ** gamma


def schrijf(pad, beeld, dekt, kwaliteit=88):
    kleur = np.clip(beeld * 255 + 0.5, 0, 255).astype("uint8")
    cv2.imwrite(pad, np.dstack([np.repeat(kleur, 3, 2) if kleur.shape[2] == 1 else kleur, dekt]), [cv2.IMWRITE_WEBP_QUALITY, kwaliteit])


def knipsel(werk, naam):
    maten = KNIPSELS[naam]
    foto, _, m = lees(werk, naam)
    h, w = m.shape
    wat = next(w for w in ("toren", "gevel", "los") if w + "_top" in maten)
    top, voet = np.float64(maten[wat + "_top"]), np.float64(maten[wat + "_voet"])
    bron = foto.shape[1] / w
    k = min(maten.get("hoog", HOOG.get(wat, 1000.0)) / np.linalg.norm(voet - top), bron * 1.35)
    # Onder de snee en buiten de breedte valt alles weg. De omtrek wordt iets ruimer en daarna recht geknipt.
    (y0, y1), (x0, x1) = maten["snee"], maten["breedte"]
    snede = np.zeros_like(m)
    cv2.fillPoly(snede, [np.int32([[x0, -9], [x1, -9], [x1 + 3, y1], [x0 - 2, y0]])], 255)
    vorm = (cv2.bitwise_and(m, snede) > 110).astype("uint8")
    vorm = cv2.dilate(vorm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) * (snede > 0)
    randen, _ = cv2.findContours(vorm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    vlakken = [cv2.approxPolyDP(r, 1.7, True)[:, 0].astype("float64") for r in randen if cv2.contourArea(r) > w * h * 0.002]
    alles = np.vstack(vlakken)
    a, b = np.floor(alles.min(0) - 3), np.ceil(alles.max(0) + 3)
    W, H = [int(round(v)) for v in (b - a) * k]
    dekt = vul((W, H), [v - a for v in vlakken], k)
    glad = cv2.GaussianBlur(foto, (0, 0), 0.45 * bron / k) if k < bron * 0.6 else foto
    beeld = cv2.warpAffine(glad, np.float64([[k / bron, 0, -a[0] * k], [0, k / bron, -a[1] * k]]), (W, H),
                           flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype("float32") / 255
    if np.abs(beeld[..., 0] - beeld[..., 2]).mean() < 0.03:                 # een zwart-witfoto zonder tint van de scan
        beeld = np.repeat((beeld @ np.float32([0.114, 0.587, 0.299]))[..., None], 3, 2)
    schrijf(f"{werk}/papier/{naam}.webp", snijrand(toon(beeld, dekt, maten["gamma"]), dekt), dekt)
    plek = {"w": W, "h": H, "T": [round(float(v), 1) for v in (top - a) * k], "B": [round(float(v), 1) for v in (voet - a) * k]}
    with open(f"{werk}/papier/{naam}.json", "w", encoding="utf-8") as bestand:
        json.dump(plek, bestand)


if __name__ == "__main__":
    os.makedirs(f"{sys.argv[1]}/papier", exist_ok=True)
    for _naam in sys.argv[2:]:
        knipsel(sys.argv[1], _naam)
