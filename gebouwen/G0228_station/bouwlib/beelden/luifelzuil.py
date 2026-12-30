"""Natuurstenen zuiltjes onder de luifel (A3), naar RAN GN11218 (1935), HUA 152772 en 155204 (ca. 1945) en doorsnede GH (HUA 959-3209).

Twee soorten met hetzelfde kapiteel en dezelfde geribde bol. "vleugel": een gladde schacht op een trommel, met een rand waar acht
puntjes aan hangen. "ingang": de vier aan de voorkant van de ingangspartij, met onder de schacht twee ringen, een vaas met een smalle
hals op een schijf, en een kussen van vier lobben. Allebei staan ze half in de muur. De maten staan in gebouw.toml, [bouwdeel.zuiltje].
Assen: het hart van de schacht op x = y = 0, z = 0 aan de onderkant, de muur aan de kant van +y.

Het kapiteel is uit één massa gehakt (relief.py). Het bladwerk is dat van de leeuwconsole van dit station (HUA 156043): een dikke
rib, lobben die onderaan in elkaar overlopen met boorgaten in de oksels, en een punt die als een schelp voor het blad hangt.

roosje() is de bloem die op de houten stijl vlak boven het zuiltje is gesneden (RAN GN11218), korbeel() het S-vormige houten
korbeel daarboven: het profiel en de voluten van doorsnede GH (HUA 959-3209), het blad op de voorkant naar GN11218.
"""
import math

import numpy as np

from ..perron.beeldhouw import Klei
from . import snijwerk as sn
from .relief import Relief


KAPITEEL = 0.180                # hoogte van het kapiteel waar de vormen hieronder bij horen; met een andere maat gaat alles mee
BLOK = 0.188                    # hoogte waarop het kapiteel is gehakt; daarna gedrukt tot KAPITEEL
RU = 0.080                      # straal waarop de breedte van het hoekblad is uitgemeten
HALF = RU * math.pi / 4         # van de diagonaal tot het midden van de kant
C = math.sqrt(0.5)


def _vloei(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _hoekblad():
    """Half hoekblad: x = 0 op de diagonaal, HALF in het midden van de kant. Een dikke rib naast de middenlijn, die onderaan naar buiten
    wijkt, en drie lobben die vanaf de voet uitwaaieren."""
    r = Relief((0, -0.012), (HALF + 0.001, 0.125), 0.0004)
    hoog = [0.0105, 0.0125, 0.0138, 0.0145, 0.0150, 0.0150]
    rib = [([(0.0225, -0.006), (0.0195, 0.010), (0.0135, 0.031), (0.0088, 0.050), (0.0080, 0.078), (0.0098, 0.106)],
            [0.0070, 0.0072, 0.0074, 0.0076, 0.0084, 0.0104], [0.0130, 0.0142, 0.0152, 0.0152, 0.0142, 0.0125])]
    a = [([(0.0305, -0.006), (0.0285, 0.016), (0.0272, 0.040), (0.0268, 0.064), (0.0285, 0.083), (0.0295, 0.0905)], [0.0050, 0.0075, 0.0104, 0.0128, 0.0136, 0.0132], hoog),
         ([(0.0305, -0.006), (0.0288, 0.016), (0.0282, 0.040), (0.0305, 0.061), (0.0355, 0.077), (0.0395, 0.0835)], [0.0050, 0.0075, 0.0104, 0.0122, 0.0118, 0.0102], hoog)]
    hoog = [0.0098, 0.0118, 0.0132, 0.0142, 0.0146]
    b = [([(0.0360, -0.006), (0.0355, 0.010), (0.0375, 0.025), (0.0425, 0.0385), (0.0455, 0.0445)], [0.0046, 0.0072, 0.0104, 0.0126, 0.0124], hoog),
         ([(0.0360, -0.006), (0.0358, 0.010), (0.0390, 0.024), (0.0465, 0.0340), (0.0530, 0.0375)], [0.0046, 0.0072, 0.0102, 0.0112, 0.0102], hoog)]
    hoog = [0.0095, 0.0112, 0.0128, 0.0134]
    c = [([(0.0405, -0.008), (0.0435, 0.000), (0.0490, 0.0070), (0.0540, 0.0110)], [0.0044, 0.0076, 0.0098, 0.0092], hoog),
         ([(0.0405, -0.008), (0.0440, -0.001), (0.0510, 0.0030), (0.0580, 0.0035)], [0.0044, 0.0076, 0.0094, 0.0080], hoog)]
    r.blad([rib, a, b, c], spiegels=(0.0, HALF))
    r.vlak([(-0.01, -0.02), (0.021, -0.02), (0.016, 0.026), (0.0, 0.052), (-0.01, 0.052)], 0.0045)          # tussen de voeten van de ribben
    # een holte in iedere lob, van de voet naar de inkeping: de randen staan op en vangen licht
    r.groef([(0.0290, 0.034), (0.0295, 0.060), (0.0330, 0.0800), (0.0370, 0.0900)], [0.0030, 0.0048, 0.0056, 0.0048], [0.0, 0.0018, 0.0028, 0.0024])
    r.groef([(0.0385, 0.018), (0.0430, 0.0310), (0.0500, 0.0425), (0.0540, 0.0470)], [0.0028, 0.0044, 0.0050, 0.0042], [0.0, 0.0018, 0.0026, 0.0020])
    r.groef([(0.0445, 0.000), (0.0510, 0.0050), (0.0590, 0.0085)], [0.0026, 0.0040, 0.0038], [0.0, 0.0018, 0.0016])
    for punt, straal, diep in (((0.0500, 0.0655), 0.0042, 0.008), ((HALF, 0.0235), 0.0036, 0.007), ((HALF, 0.0560), 0.0040, 0.008), ((0.0195, 0.0960), 0.0030, 0.005)):
        r.gat(punt, straal, diep)
    r.zacht(0.0006)
    return r


def _stelen():
    """De halve kant erboven: een holle steel met een dikke rand langs beide zijden, die uit het midden opkomt en naar de voluut loopt, en
    het knopje dat in de V tussen de twee stelen staat. x = 0 in het midden van de kant."""
    boven = [(0.0050, 0.044), (0.0054, 0.074), (0.0072, 0.090), (0.0110, 0.104), (0.0175, 0.1215), (0.0250, 0.1365), (0.0340, 0.1480), (0.0460, 0.1565), (0.0600, 0.1612), (0.0740, 0.1630)]
    onder = [(0.0150, 0.044), (0.0190, 0.076), (0.0270, 0.0970), (0.0370, 0.1080), (0.0480, 0.1145), (0.0600, 0.1180)]
    r, knop = (Relief((0, 0.03), (0.095, 0.175), 0.0004) for _ in range(2))
    rand = lambda lijn: [tuple(p) for p in sn.kromme(lijn, 6)[0][:, :2]]
    r.vlak(rand(boven) + [(0.074, 0.12)] + rand(onder)[::-1], 0.0100, 0.0042, 0.011)
    r.rib(boven, [0.0040, 0.0040, 0.0040, 0.0040, 0.0042, 0.0043, 0.0043, 0.0042, 0.0038, 0.0034], [0.0125, 0.0128, 0.0130, 0.0132, 0.0134, 0.0135, 0.0134, 0.0130, 0.0122, 0.010])
    r.rib(onder, [0.0034, 0.0038, 0.0042, 0.0044, 0.0044, 0.0040], [0.0110, 0.0120, 0.0130, 0.0134, 0.0134, 0.0126])
    midden = [([(0.0, 0.070), (0.0, 0.112), (0.0, 0.128), (0.0, 0.141), (0.0, 0.1475)], [0.0030, 0.0030, 0.0052, 0.0072, 0.0060], [0.0070, 0.0085, 0.0120, 0.0150, 0.0150])]
    opzij = [([(0.0012, 0.112), (0.0048, 0.124), (0.0100, 0.1360), (0.0142, 0.1420)], [0.0028, 0.0044, 0.0060, 0.0052], [0.0070, 0.0095, 0.0125, 0.0130])]
    knop.blad([midden, opzij], spiegels=(0.0,), vloer=(0.8, 0.6, 0.3, 0.2))
    knop.groef([(0.0070, 0.127), (0.0105, 0.1350), (0.0150, 0.1420)], [0.0018, 0.0024, 0.0024], [0.0, 0.0016, 0.0014])
    r.h = np.maximum(r.h, knop.h)
    r.zacht(0.0005)
    return r


def _voluut(kl):
    """De steel rolt op tot een spiraal in het vlak van de diagonaal: zijn bovenrand wordt de buitenste krul. Binnenin een oog."""
    hart, hoogte, breed, hoog = 0.1189, 0.1322, 0.0370, 0.0354              # langs de diagonaal, en de halve maten
    krimp, begin = 0.42, 122.0                                             # per slag, en de hoek waar de steel binnenkomt
    zijde = lambda c: 0.0099 + (0.1465 - c) * 0.609                        # halve dikte: naar binnen breder

    def afstand(P):
        c, e, z = (P[..., 0] + P[..., 1]) * C, np.abs(P[..., 0] - P[..., 1]) * C, P[..., 2]
        X, Y = (c - hart) / breed, (z - hoogte) / hoog
        R = np.maximum(np.hypot(X, Y), 1e-4)
        slag = ((begin - np.degrees(np.arctan2(Y, X))) / 360) % 1.0         # over de top naar buiten
        rand = krimp ** slag                                               # buitenrand van de eerste slag
        x = np.log(R) / math.log(krimp) - slag
        f = x - np.floor(x)                                                # 0..1 van de ene rand naar de volgende
        diep = 0.0070 * np.sin(np.pi * np.clip((f - 0.20) / 0.66, 0, 1)) ** 0.8 * _vloei(R, 0.12, 0.20)
        op = np.where(x < 1, _vloei(slag, 0.0, 0.08 + 0.45 * _vloei(f, 0.45, 0.9)), 1)        # de rand komt langzaam uit de steel op
        diep = np.where(R <= rand, 0.0086 + (diep - 0.0086) * op, 0.0088 + 0.03 * (1 - _vloei(slag, 0.76, 0.86)))
        rol = (R - np.where(slag > 0.74, 1.04, rand) + 0.09 * np.exp(-(e / 0.0055) ** 2)) * breed * 0.80      # met een dal op de diagonaal
        return np.maximum(rol, (e - zijde(c) + diep) * 0.75)
    kl.vorm((0.03, 0.03, 0.10), (0.126, 0.126, 0.175), afstand, k=0.0008)
    e = zijde(hart) - 0.0010
    for s in (-1, 1):
        kl.bol(((hart + s * e) * C, (hart - s * e) * C, hoogte), (0.0060, 0.0060, 0.0062), k=0.0006)


def _bladpunt(kl):
    """De punt van het hoekblad krult naar buiten om en hangt als een schelp voor het blad: in het midden het laagst, met vijf golfjes
    langs de rand. Eronder is het diep uitgehold, zodat er een donkere schaduw valt (GN11218, HUA 152772)."""
    rug = [(0.0740, 0.058), (0.0800, 0.074), (0.0842, 0.0875), (0.0920, 0.0980), (0.1035, 0.1030), (0.1155, 0.1012), (0.1240, 0.0950), (0.1275, 0.0865), (0.1268, 0.0805)]
    raak = sn.kromme([(r, 0, z) for r, z in rug], 1)[1]
    lijn = sn.kromme([(r * C, r * C, z) for r, z in rug], 5)[0]
    deel = np.linspace(0, 1, len(lijn))
    normaal = np.stack([np.interp(deel, np.linspace(0, 1, len(rug)), a) for a in (-raak[:, 2] * C, -raak[:, 2] * C, raak[:, 0])], axis=1)
    lang = np.linalg.norm(np.diff(lijn, axis=0), axis=1).sum()

    def schelp(t, w, h):
        f, w = t / lang, np.abs(w)
        b = np.interp(f, [0, 0.22, 0.40, 0.60, 0.75, 1], [0.013, 0.0165, 0.0250, 0.0320, 0.0328, 0.0305])
        x = w / b
        golf = np.cos(np.pi * 2.5 * np.clip(w / 0.0328, 0, 1)) ** 2
        eind = lang * (1 - 0.33 * np.clip(w / 0.0328, 0, 1.2) ** 2) - 0.0026 * (1 - golf)
        dik = np.interp(f, [0, 0.4, 0.7, 1], [0.0066, 0.0056, 0.0050, 0.0042]) * np.sqrt(np.clip(1 - np.minimum(x, 1) ** 6, 0.02, 1))
        buig = -0.0085 * x ** 2 * np.clip(f * 1.6 - 0.2, 0, 1)                                 # de zijkanten hangen naar achteren
        nerf = 0.0014 * golf * np.clip(f * 2.4 - 1.1, 0, 1)
        d = np.maximum(np.abs(h - buig) - dik - np.where(h > buig, nerf, 0), (w - b) * 0.8)
        return np.maximum(d, t - eind) * 0.8
    kl.langs(lijn, normaal, schelp, 0.044, k=0.0030)


@sn.bewaar
def kapiteel(stap=0.0009, doel=60000):
    """Kapiteel zonder dekplaat, van de halsring (z = 0) tot KAPITEEL: een klok met op elke hoek een blad, daarboven op elke kant twee
    stelen die uiteen lopen naar de voluten, en een kale band onder de dekplaat."""
    kl = Klei((0, 0, -0.010), (0.126, 0.126, BLOK + 0.004), stap)
    blad, steel = _hoekblad(), _stelen()
    # de klok: hoogte, straal, en hoe vierkant (2 = rond)
    zz, rr, mm = np.array([(-0.02, 0.0705, 2), (0, 0.0710, 2), (0.03, 0.0715, 2), (0.06, 0.0735, 2.1), (0.09, 0.0775, 2.7), (0.12, 0.0815, 3.6), (0.15, 0.0860, 4.6), (0.19, 0.0900, 5)]).T

    def klok(P):
        a, g, z = np.minimum(P[..., 0], P[..., 1]), np.maximum(np.maximum(P[..., 0], P[..., 1]), 1e-6), P[..., 2]
        m = np.interp(z, zz, mm)
        vlak = (a ** m + g ** m) ** (1 / m) - np.interp(z, zz, rr)
        hoogte = np.maximum(blad.op((math.pi / 4 - np.arctan2(a, g)) * RU, z) * (z < 0.124), steel.op(a, z) * (z > 0.031))
        return np.maximum((vlak - hoogte) * 0.7, np.maximum(-0.010 - z, z - BLOK - 0.002))
    kl.vorm((0, 0, -0.02), (0.15, 0.15, BLOK + 0.02), klok, k=0)
    kl.vorm((0, 0, 0.15), (0.12, 0.12, BLOK + 0.02),
            lambda P: np.maximum(np.maximum(P[..., 0], P[..., 1]) - 0.0995, np.maximum(0.1645 - P[..., 2], P[..., 2] - BLOK - 0.002)), k=0.0015)
    _voluut(kl)
    _bladpunt(kl)
    kl.strijk(0.30)
    if doel < 5000:
        kl.dicht(2)                                      # de lichte uitvoering: kieren dicht, anders is het gaas niet ver terug te brengen
    kl.vierkant()
    P, V = kl.gaas(doel, gelijk=False)
    return [(x, y, z * KAPITEEL / BLOK) for x, y, z in P], V


def dekplaat(z0, half, dik, rand=0.0012):
    """Vierkante plaat met een klein schuin kantje."""
    d = [(half - rand, z0), (half, z0 + rand), (half, z0 + dik - rand), (half - rand, z0 + dik)]
    P = [q for w, z in d for q in ((-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z))]
    V = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(len(d) - 1) for j in range(4)]
    return P, V + [(3, 2, 1, 0), tuple(range(4 * len(d) - 4, 4 * len(d)))]


def _snede(x):
    """Hoe diep het tussen twee ribben of lobben is: 1 in de snede, 0 op de rug. x = plaats, met een hele rib van 0 tot 1 en de rug op 0."""
    van_de_rug = abs(1 - 2 * ((x + 0.5) % 1.0))
    return 1 - math.sqrt(max(0.0, 1 - van_de_rug ** 2.4))


def bol(maat, schijf, ribben, fijn=16, rijen=26):
    """Bijna een halve bol op een schijfje: bolle ribben met een scherpe snede ertussen, recht voor de kanten en de hoeken. Onder de rand
    lopen de sneden dood. Naar onderen schuift de bol naar de muur: het schijfje staat uit het hart (959-3209 GH, GN11218).
    maat = straal, bovenkant en de hoogte waar hij het wijdst is; schijf = straal, dikte en hoeveel hij uit het hart staat."""
    (r, boven, wijd), (rs, hs, uit) = maat, schijf
    grof = fijn < 6
    prof = [(0.0, 0.0), (rs, 0.0), (rs, hs)] if grof else [(0.0, 0.0), (rs - 0.0060, 0.0), (rs - 0.0016, 0.0012), (rs, 0.0042), (rs - 0.0008, 0.0070), (rs - 0.0030, 0.0084), (rs - 0.0030, hs)]
    diep = [0.0] * len(prof)                                                  # van de snede, als deel
    for i in range(1, rijen + 1):
        u = (1 - i / rijen) ** 1.15
        q, z = r * (1 - u ** 1.76) ** (1 / 1.76), wijd - (wijd - 0.001) * u
        if q > rs + 0.003 and z > hs + 0.0008:
            prof.append((q, z))
            diep.append(min(1.0, (q - rs) / 0.030 + 0.25) * min(1.0, q / (0.70 * r)) ** 0.8)
    for a in (45, 80) if grof else range(9, 82, 9):                           # de bovenrand rolt naar binnen ...
        w = math.radians(a)
        prof.append((r - 0.0215 + 0.0215 * math.cos(w), wijd + (boven - wijd) * math.sin(w)))
        diep.append(float(np.interp(a, [0, 25, 70, 90], [1, 1, 0.30, 0.12])))
    schouder = [(r - 0.0265, boven + 0.0030), (r - 0.0365, boven + 0.0068)]   # ... en loopt door tot in de hals (GN11218, HUA 152772)
    prof += schouder[1:] if grof else schouder
    diep += [0.0] if grof else [0.06, 0.0]
    T = np.gradient(np.array(prof), axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    seg, P, V, rij = ribben * fijn, [], [], []
    for (q, z), (tr, tz), f in zip(prof, T, diep):
        dy = uit * max(0.0, (wijd - z) / wijd) ** 6
        rij.append(range(len(P), len(P) + (seg if q else 1)))
        for j in rij[-1]:
            w, d = 2 * math.pi * (j - rij[-1][0]) / seg, -0.0105 * f * _snede((j - rij[-1][0]) / fijn)
            P.append(((q + d * tz) * math.cos(w), (q + d * tz) * math.sin(w) + dy, z - d * tr) if q else (0.0, dy, z))
    for a, b in zip(rij, rij[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            V.append((a[0], b[j], b[i]) if len(a) == 1 else (a[i], a[j], b[j], b[i]))
    return P, V


def rolrand(maat, hals, aantal):
    """De uitstekende rand boven de holte, met V-vormige puntjes eraan, uit één stuk: de voorkant loopt door in de puntjes, die naar
    onderen dunner worden en naar binnen buigen. Ertussen is de onderkant recht, met ronde hoeken (HUA 152772).
    maat = straal, onderkant, bovenkant en de lengte van de puntjes; hals = straal van de holte."""
    r, onder, boven, lang = maat
    dik, binnen, half = min(0.0125, r - hals - 0.002), 0.0125, math.pi / aantal
    w = np.array([0.0012, 0.0032, 0.0060, 0.0092, 0.0125, 0.0158, 0.0192, 0.0228, 0.0275]) / r
    w = np.concatenate([w, np.linspace(w[-1], half, max(2, round((half - w[-1]) / 0.09) + 1))[1:]])
    w = np.concatenate([-w[::-1], [0], w[:-1]])                                                # één puntje, met de helft van wat ernaast ligt
    hoeken = np.concatenate([w + 2 * half * (k + 0.5) for k in range(aantal)])
    diep = np.interp(np.abs(np.tile(w, aantal)) * r, [0, 0.0012, 0.0044, 0.0088, 0.0132, 0.0182, 0.0225, 0.0275], [1, 0.985, 0.85, 0.60, 0.35, 0.12, 0.025, 0])
    vlak = lambda z: r - binnen * np.clip((onder - z) / lang, 0, 1.2) ** 1.6                   # de voorkant
    eind, gelijk = onder - lang * diep, np.ones(len(hoeken))
    top = boven - min(0.0115, 0.4 * (boven - onder))
    rijen = [((r - q) * gelijk, (boven - e * (boven - top)) * gelijk) for q, e in ((0.0110, -0.035), (0.0070, 0), (0.0036, 0.17), (0.0010, 0.52), (0, 1))]
    rijen += [(vlak(z), z) for z in (top + (eind + 0.0040 - top) * f for f in (0.35, 0.62, 0.82))]
    rijen += [(vlak(eind + e) - q, eind + e) for q, e in ((0, 0.0040), (0.0004, 0.0022), (0.0013, 0.0009), (0.0030, 0.0001))]
    d, z = dik * (1 - 0.42 * diep), onder + 0.0020 - (onder + 0.0004 - eind) * 0.5 * (diep > 0)
    rijen += [(vlak(eind) - d + 0.0020, eind + 0.0002), (vlak(eind) - d, eind + 0.0016), (vlak(z) - dik * (1 - 0.2 * diep), z)]
    rijen += [((r - dik) * gelijk, (onder + 0.0020) * gelijk), (hals * gelijk, (onder + 0.0020) * gelijk)]
    n = len(hoeken)
    P = [(float(q * math.cos(h)), float(q * math.sin(h)), float(z)) for Q, Z in rijen for q, z, h in zip(Q, Z, hoeken)]
    return P, [(a * n + (k + 1) % n, a * n + k, (a + 1) * n + k, (a + 1) * n + (k + 1) % n) for a in range(len(rijen) - 1) for k in range(n)]


def kussen(profiel, lobben=4, fijn=44):
    """Kussen van vier lobben: een lob voor elke kant, met een diepe naad op de hoeken (HUA 152772, twee zuiltjes)."""
    wijd, top = max(r for r, _ in profiel), profiel[-1][1]

    def naad(hoek, z, r):
        x = hoek * lobben / (2 * math.pi)
        ver = abs(x % 1.0 - 0.5) * 2 * math.pi * r / lobben                          # afstand tot de naad
        return -min(1.0, max(0.0, (r - 0.70 * wijd) / (0.25 * wijd))) * (0.006 * _snede(x) + 0.015 * min(1.0, (top - z) / 0.010) * math.exp(-(ver / 0.0060) ** 1.6))
    return sn.draai(profiel, lobben * fijn, naad)


def wrong(r, z, b, n=8):
    """Halfronde wrong om hoogte z: straal r aan de buitenkant, halve dikte b."""
    return [(r - b + b * math.sin(math.pi * i / n), z - b * math.cos(math.pi * i / n)) for i in range(n + 1)]


def _voor_de_muur(P, V, muur):
    """Zonder de vlakken die helemaal in de muur zitten."""
    houd = [q for q in V if min(P[i][1] for i in q) < muur + 0.004]
    nieuw = {i: k for k, i in enumerate(sorted({i for q in houd for i in q}))}
    return [P[i] for i in nieuw], [tuple(nieuw[i] for i in q) for q in houd]


def zuiltje(m, soort, licht=False):
    """(punten, vlakken) van een heel zuiltje. m = [bouwdeel.zuiltje] uit gebouw.toml; licht = met een fractie van de driehoeken."""
    q = KAPITEEL / m["kapiteel_m"]
    maat = lambda x: [maat(y) for y in x] if isinstance(x, list) else x * q
    half, dik = maat(m["dekplaat_m"])
    rs, hals, (rr, br) = maat(m["schacht_m"]), maat(m["hals_m"]), maat(m["ring_m"])
    s = {k: maat(v) for k, v in m[soort].items()}
    ring = s["hoog_m"] - dik - KAPITEEL - br                                                   # hart van de halsring
    prof = [tuple(p) for p in s["voet_m"]]
    for r, b, z in s["ringen_m"]:
        prof += [(rs + 0.0020, z - b - 0.0025)] + wrong(r, z, b) + [(rs + 0.0010, z + b + 0.0030)]
    prof += [(rs, prof[-1][1] + 0.0070), (rs - 0.0008, ring - br - 0.0100), (rs + 0.0006, ring - br - 0.0020)] + wrong(rr, ring, br) + [(rs - 0.004, ring + br + 0.002)]
    bolmaat, schijf, rand = maat(m["bol_m"]), maat(m["schijf_m"]), s["rand_m"]
    onder, boven = bolmaat[1] - 0.009, rand[1] + 0.004
    hart = [(hals - 0.0035, onder), (hals - 0.0025, onder + 0.4 * (boven - onder)), (hals, boven)]
    if licht:
        r, z0, z1, _ = rand
        prof = hart[:1] + [(hals, z0), (r, z0), (r, z1)] + [tuple(p) for p in s.get("kussen_m", [])[::3]] + prof[::3] + prof[-1:]
        delen = [bol(bolmaat, schijf, m["ribben"], 2, 4), sn.draai(prof, 10)]
    else:
        delen = [bol(bolmaat, schijf, m["ribben"]), sn.draai(hart, 36), rolrand(rand, hals, m["puntjes"][soort]), sn.draai(prof, 72)]
        if "kussen_m" in s:
            delen.append(kussen([tuple(p) for p in s["kussen_m"]]))
    if licht:
        P, V = kapiteel(0.0020, 1480)
    else:
        from . import luifelblad14
        P, V = luifelblad14.vorm()
    delen += [([(x, y, z + ring + br) for x, y, z in P], V), dekplaat(s["hoog_m"] - dik, half, dik)]
    P, V = _voor_de_muur(*sn.voeg(*delen), maat(m["muur_m"]))
    return [(x / q, y / q, z / q) for x, y, z in P], V


@sn.bewaar
def roosje(r, blaadjes=8):
    """Gesneden bloem op een vlak: blaadjes om een hol hartje. Assen: x en z in het vlak, y = 0 op het vlak en de kijker aan de kant van -y."""
    kl = Klei((-1.05 * r, -0.004, -1.05 * r), (1.05 * r, 0.24 * r, 1.05 * r), r * 0.022, spiegel=False)
    for i in range(blaadjes):
        a = 2 * math.pi * i / blaadjes
        x, z = math.cos(a), math.sin(a)
        lijn = [(x * r * q, h * r, z * r * q) for q, h in ((0.36, 0.02), (0.52, 0.055), (0.70, 0.065), (0.86, 0.03))]
        kl.worst(lijn, [0.085 * r, 0.145 * r, 0.19 * r, 0.14 * r], k=0.02 * r)
        kl.worst([(x * r * 0.42, 0.15 * r, z * r * 0.42), (x * r * 0.86, 0.19 * r, z * r * 0.86)], [0.03 * r, 0.06 * r], k=0.03 * r, weg=True)      # hol blaadje
    n = 24
    kl.worst([(0.27 * r * math.cos(2 * math.pi * i / n), 0.10 * r, 0.27 * r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], [0.085 * r] * (n + 1), k=0.02 * r)
    kl.bol((0, 0.03 * r, 0), (0.13 * r, 0.13 * r, 0.13 * r), k=0.02 * r)
    P, V = kl.gaas(2600, gelijk=False)
    houd = [q for q in V if sum(P[i][1] for i in q) / len(q) > 0.0002]          # de achterkant ligt tegen het hout
    return [(x, -y, z) for x, y, z in P], [q[::-1] for q in houd]


# Profiel van het korbeel op HUA 959-3209, in beeldpunten van 1/117 m: [uit de stijl, onder de onderkant van de trekregel].
KORBEEL = [(17.9, 1.4), (38.6, 7.9), (37.9, 1.7), (33.6, -5.4), (30.8, -3.6), (27.2, -7.1), (27.4, -12.1), (25.4, -17.9), (19.4, -26.0), (12.2, -34.3),
           (7.2, -41.4), (6.5, -45.0), (9.1, -47.4), (6.5, -52.1), (2.5, -58.6), (-4.2, -60.0), (-5.0, -20.0), (0.8, -22.9)]


@sn.bewaar
def korbeel(half, hoogte, licht=False):
    """Assen: x dwars (van -half tot half), y uit de stijl (de kijker aan de kant van -y), z = 0 aan de onderkant van de trekregel.
    hoogte = de factor van tekening naar gebouwd voor de hoogten (schaal.toml)."""
    g, h = 1 / 117, hoogte / 117
    m = lambda punten: [(x * g, z * h) for x, z in punten]
    prof = m(KORBEEL)
    kl = Klei((0, -0.03, -61 * h), (half + 0.012, 39 * g, 9 * h), 0.0060 if licht else 0.0030)
    kl.vorm((0, -0.06, -0.6), (half + 0.02, 0.4, 0.1), lambda P: np.maximum(sn.veelhoek(P[..., 1], P[..., 2], prof), P[..., 0] - half + 0.004), k=0)
    # de band langs de voorkant rolt boven op tot een voluut, en onder tot een kleine
    hart = (18.9 * g, -14.3 * h)
    lijn = m([(4.4, -37.9), (8.4, -28.0), (12.9, -20.7), (14.4, -17.0)]) + sn.spiraal(hart, 0.050, 0.012, 195, -1.6, n=22)
    kl.worst([(half - 0.003, *q) for q in lijn], [0.0045] * len(lijn), k=0.004, weg=True)
    kl.bol((half - 0.006, *hart), (0.011, 0.011, 0.011), k=0.003)
    klein = sn.spiraal((2.6 * g, -52.6 * h), 0.020, 0.007, 90, -1.2, n=12)
    kl.worst([(half - 0.003, *q) for q in klein], [0.0035] * len(klein), k=0.003, weg=True)
    # het blad op de voorkant hangt van de voluut omlaag tot op de lijst onderaan
    voor = [(0, x + 0.001, z) for x, z in m([(26.6, -9.0), (27.2, -13.0), (25.0, -18.5), (19.3, -26.2), (12.3, -34.5), (7.6, -41.0)])]
    sn.blad(kl, voor, [(0, 1, 0.3), (0, 1, 0), (0, 0.85, -0.5), (0, 0.77, -0.64), (0, 0.8, -0.6), (0, 0.9, -0.4)],
            [(0, 0.030), (0.25, half * 0.80), (0.55, half * 0.72), (0.85, half * 0.42), (1, 0.006)], dik=0.011, onder=0.02, bol=0.05, nerf=0.006, steek=0.062,
            schuin=0.9, lob=0.32, diep=0.006, k=0.003, tip=0.004)
    P, V = kl.gaas(700 if licht else 7000, gelijk=licht)
    return [(x, -y, z) for x, y, z in P], [q[::-1] for q in V]
