"""E1. Voorplein, trottoirs en rijbanen van het Stationsplein."""
import math

from mathutils import Matrix, Vector

from ..hoekgevel import uitsparingen


def _links(v):
    return Vector((-v.y, v.x))


def _lijn(hoeken):
    """Open lijn met cirkelbogen die raken aan de twee aangrenzende rechten."""
    punten = [Vector((x, y)) for x, y, _ in hoeken]
    lijn = [punten[0]]
    for i in range(1, len(punten) - 1):
        p = punten[i]
        r = hoeken[i][2]
        if not r:
            lijn.append(p)
            continue
        heen = (p - punten[i - 1]).normalized()
        verder = (punten[i + 1] - p).normalized()
        draai = math.atan2(heen.cross(verder), heen.dot(verder))
        raakpunt = p - heen * (r * math.tan(abs(draai) / 2))
        straal = _links(heen) * math.copysign(r, draai)
        hart = raakpunt + straal
        n = math.ceil(abs(draai) / math.radians(7.5))
        lijn.extend(hart - Matrix.Rotation(draai * k / n, 2) @ straal for k in range(n + 1))
    lijn.append(punten[-1])
    return lijn


def _dek(B, materiaal, lijn, z):
    """Een vlak dek. Met een lijst hoogten, een per punt, loopt het af."""
    hoogten = z if isinstance(z, list) else [z] * len(lijn)
    B.vlak(materiaal, [(x, y, k) for (x, y), k in zip(lijn, hoogten)])


def _dek_met_gaten(B, materiaal, x0, x1, y0, y1, gaten, z):
    """Een rechthoekig dek met rechthoekige gaten [x van, tot, y van, tot], in stroken langs x."""
    ys = sorted({y0, y1, *(min(max(q, y0), y1) for g in gaten for q in g[2:])})
    for ya, yb in zip(ys, ys[1:]):
        x = x0
        for a, b in sorted((g[0], g[1]) for g in gaten if g[2] < yb - 1e-6 and g[3] > ya + 1e-6):
            if a > x:
                _dek(B, materiaal, [(x, ya), (a, ya), (a, yb), (x, yb)], z)
            x = max(x, b)
        _dek(B, materiaal, [(x, ya), (x1, ya), (x1, yb), (x, yb)], z)


def _kuil(B, lijn, diep, y_laag, laag):
    """De grond om de tunnels, linksom vanaf boven gezien: anders kijk je door elke naad onder het model door. Vanaf y_laag ligt de grond op laag."""
    punten = [Vector(p) for p in lijn]
    for p, q in zip(punten, punten[1:] + punten[:1]):
        delen = [p, q]
        if (p.y - y_laag) * (q.y - y_laag) < -1e-6:
            delen.insert(1, p.lerp(q, (y_laag - p.y) / (q.y - p.y)))
        for a, b in zip(delen, delen[1:]):
            top = laag if (a.y + b.y) / 2 > y_laag + 1e-6 else 0
            B.vlak("perron", [(*b, diep), (*a, diep), (*a, top), (*b, top)])
    B.vlak("perron", [(*p, diep) for p in punten])


def _opstand(B, p, q, h, weg=0.0, h_eind=None):
    k = h if h_eind is None else h_eind
    B.vlak("bandvoet", [(*p, 0), (*q, 0), (*q, k), (*p, h)])
    eind = weg + math.dist(p, q)
    _langs_band(B, [(weg, -h), (eind, -k), (eind, 0), (weg, 0)])


def _langs_band(B, uv):
    """Onthoud bij het laatste vlak de maat langs de band, voor de voegen tussen de bandstukken (bestrating.py)."""
    pts = B.v[-1][1]
    B.band_uv = getattr(B, "band_uv", {})
    B.band_uv[bandsleutel(pts)] = uv


def bandsleutel(pts):
    m = sum(pts, Vector()) / len(pts)
    return tuple(round(c, 2) for c in m)


def _band(B, buiten, breedte, h):
    """Leg de band links van de buitenlijn en geef de rand van het tegelwerk terug. h is een hoogte, of een lijst per punt."""
    z = h if isinstance(h, list) else [h] * len(buiten)
    normalen = [_links((b - a).normalized()) for a, b in zip(buiten, buiten[1:])]
    binnen = [buiten[0] + breedte * normalen[0]]
    for p, a, b in zip(buiten[1:], normalen, normalen[1:]):
        # Versteksnede op de deellijn, ook in de binnenbochten.
        binnen.append(p + (a + b) * (breedte / (1 + a.dot(b))))
    binnen.append(buiten[-1] + breedte * normalen[-1])
    weg = 0.0
    for i, (p, q) in enumerate(zip(buiten, buiten[1:])):
        s = (q - p).length
        _dek(B, "trottoirband", [p, q, binnen[i + 1], binnen[i]], [z[i], z[i + 1], z[i + 1], z[i]])
        _langs_band(B, [(weg, 0), (weg + s, 0), (weg + s, breedte), (weg, breedte)])
        _opstand(B, p, q, z[i], weg, z[i + 1])
        weg += s
    return binnen


def _eiland(B, hoeken, breedte, h):
    """Sluit de band op een recht stuk en geef de omtrek vanaf het meest zuidelijke punt."""
    a, b = hoeken[-2:]
    naad = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
    buiten = _lijn([naad, hoeken[-1], *hoeken[:-1], naad])
    binnen = _band(B, buiten, breedte, h)
    _dek(B, "trottoir", binnen[:-1], h)
    i = min(range(len(buiten) - 1), key=lambda k: buiten[k].x)
    return buiten[i:-1] + buiten[:i + 1]


def _rijbaan(B, materiaal, stoep, halte, hoek, x0, x1, y0, y1):
    """Drie aansluitende vlakken rond de twee delen van de halte, zonder gaten of overlap."""
    # De omtrekken lopen tegen de klok in vanaf het kleinste X.
    # Splits bij de uiterste punten zodat de tramstrook de beide schuine banden volgt.
    noord = max(range(len(halte)), key=lambda k: halte[k].x)
    punt = max(range(len(hoek)), key=lambda k: hoek[k].x)
    # Verbind de punt met de dichtstbijzijnde boog aan de overkant van het spoor.
    voor = min(range(noord), key=lambda k: (halte[k] - hoek[punt]).length_squared)
    links, rechts = (x0, halte[0].y), (x1, halte[noord].y)
    zuid = (x0, hoek[0].y)
    _dek(B, materiaal, [links, *reversed(halte[noord:]), rechts, (x1, y1), *reversed(stoep), (x0, y1)], 0)
    _dek(B, materiaal, [zuid, *reversed(hoek[punt:]), *reversed(halte[:voor + 1]), links], 0)
    _dek(B, materiaal, [(x0, y0), (x1, y0), rechts, *reversed(halte[voor:noord + 1]), *reversed(hoek[:punt + 1]), zuid], 0)


def bouw_plein(B, G):
    B.kies("plein")
    o = G["omgeving"]
    stoep, plein = o["stoepen"], o["plein_voorplein"]
    h, breedte = plein["hoogte_m"], stoep["bandbreedte_m"]
    x0, x1 = o["plein_x_links_m"], o["plein_x_rechts_m"]
    y0, y1 = o["plein_y_voor_m"], o["plein_y_achter_m"]

    # Eén opstaande rand langs de gevel, ook voor de drie trappen.
    zuid, noord = stoep["zuid_m"], stoep["noord_m"]
    buiten = _lijn([(zuid[0][0], y1, 0), *zuid, *stoep["bordessen_m"], *noord, (noord[-1][0], y1, 0)])

    binnen = _band(B, buiten, breedte, h)
    halte = _eiland(B, plein["hoeken_m"], breedte, h)
    hoek = _eiland(B, plein["overkant_m"], breedte, h)
    _rijbaan(B, o["plein_rijbaan"]["materiaal"], buiten, halte, hoek, x0, x1, y0, y1)
    _spoorterrein(B, G, x0, x1, y0, y1)

    delen = {d["naam"]: d for d in G["bouwdeel"]}
    links = delen["linkerpaviljoen"]["x_links_m"] + 0.4      # tot onder de muur: de eindgevel heeft verdiepte velden
    rechts = delen["rechterpaviljoen"]["x_rechts_m"] - 0.4
    gevel = delen["linkervleugel"]["y_voorgevel_m"]
    achter = [(rechts, y1), (rechts, gevel), (links, gevel), (links, y1)]
    # Het trottoir loopt om de keldertrap en de lichtkokers van het zuidelijke hoekgebouw heen (A7.4, A7.5).
    voor, zij = uitsparingen(delen["linkerpaviljoen"]) if B.detail else ([], [])
    kelder = delen["linkerpaviljoen"].get("keldertrap", {}).get("kelder_iii", {})
    gaten = []
    if voor and kelder.get("aan"):
        # De strook onder de zaal eindigt op het binnenvlak van de pleinmuur.
        # Laat de lichtkokers en de bestaande uitsparing van de buitentrap intact.
        a, b, y, einde = kelder["grenzen_m"]
        rand = achter[:2] + [(b,gevel),(b,y),(voor[0][0],y),*voor,(voor[1][0],y),(a,y),(a,gevel)] + achter[2:3]
        voet = kelder.get("perronvoet", {})
        if voet.get("aan"):
            einde = voet["buiten_m"] if voet["constructie"] else voet["achtervlak_m"]
        gaten.append((a,b,gevel,einde))
        steun = kelder.get("buffetvoet", {})
        if steun.get("aan"):
            for x, y, breed, diep in steun["steunen_m"]:
                gaten.append((x-breed/2,x+breed/2,y-diep/2,y+diep/2))
        if kelder.get("spiltrap", {}).get("aan"):
            x, y, _ = kelder["ring_m"]
            r = steun["binnen_m"]
            gaten.append((b,x+r,y-r,y+r))
    else:
        rand = achter[:2] + ([(voor[0][0], gevel), *voor, (voor[1][0], gevel)] if voor else []) + achter[2:3]
    for a, b in zij:
        rand += [(links, a[1]), a, b, (links, b[1])]
    _dek(B, "trottoir", binnen + rand + achter[3:], h)
    if gaten:
        _dek_met_gaten(B, "kassei", links, rechts, gevel, y1, gaten, 0)
    else:
        _dek(B, "kassei", achter[::-1], 0)
    # Sluit de twee kopse kanten bij de overgang naar het perron.
    _opstand(B, achter[-1], buiten[0], h)
    _opstand(B, buiten[-1], achter[0], h)


def _spoorterrein(B, G, x0, x1, y_voor, y0):
    """De grond achter het station: ballast onder de sporen, en land tot aan het perron en de keermuur. Het perron is langer
    dan het plein: ernaast loopt het land aan beide kanten door."""
    t = G["omgeving"]["spoorterrein"]
    peil = next(d["peil_z_m"] for d in G["bouwdeel"] if "peil_z_m" in d)
    laag, achter, midden = peil + t["ballast_op_m"], t["y_achter_m"], t["midden_y_m"]
    (za, zb), land = t["zuid_x_m"], [(x, y, peil + h) for x, y, h in t["land_m"]]
    (na, *_), (nb, *_) = land[0], land[-1]
    for a, b in ((za, x0), (x1, nb)):
        _dek(B, "perron", [(a, y_voor), (b, y_voor), (b, y0), (a, y0)], 0)
    _dek(B, "perron", [(za, y0), (zb, y0), (zb, achter), (za, achter)], laag)
    _dek_met_gaten(B, "perron", zb, na, midden, achter, t["tunnel_m"], laag)
    _dek(B, "perron", [*((x, y) for x, y, _ in land), (nb, achter), (na, achter)], laag)
    B.vlak("perron", [(zb, y0, laag), (za, y0, laag), (za, y0, 0), (zb, y0, 0)])
    _dek_met_gaten(B, "perron", zb, na, y0, midden, t["tunnel_m"], 0)
    _kuil(B, t["kuil_m"], t["kuil_diep_m"], midden, laag)
    for (xa, ya, ha), (xb, yb, hb) in zip(land, land[1:]):
        B.vlak("perron", [(xa, y0, 0), (xb, yb, hb), (xa, ya, ha)])
        if xb > xa:
            B.vlak("perron", [(xa, y0, 0), (xb, y0, 0), (xb, yb, hb)])
        B.vlak("perron", [(xa, ya, ha), (xb, yb, hb), (xb, yb, laag), (xa, ya, laag)])
    # Links van de eerste snede ligt de grond op 0, het land ernaast loopt daar af: een opstand sluit de sprong naast de schutting.
    _, ya, ha = land[0]
    B.vlak("perron", [(na, y0, 0), (na, midden, ha * (midden - y0) / (ya - y0)), (na, midden, 0)])
