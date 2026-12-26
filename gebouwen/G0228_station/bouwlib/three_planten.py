"""De echte bomen, struiken en grassprieten voor de three.js-kijker (bouw.py -- --three-planten).

De modellen zijn die van de renderscène (omgeving/bomen.py en omgeving/gras.py). Als driehoeken zijn ze te zwaar voor
de browser: ruim 11 miljoen voor de planten en 155 miljoen voor het gras. Daarom gaat er per blad en per spriet alleen
een pakketje van 16 bytes mee (plaats, stand, maat, tint, hoeveel hemel het ziet). De videokaart maakt er in de kijker
weer een blad van (web/planten.js). De bladeren staan per blok in een volgorde waarin elk begin van de rij gelijk over
het blok verdeeld is: van ver tekent de kijker alleen het begin, met grotere bladeren, zodat de kroon even vol blijft.

Dit staat los van het bakken. In de lichtkaarten doen de lichte planten mee, op dezelfde plaats en in dezelfde maat.

Uitvoer in three/uit: planten.json + planten.raw (gereedschap/planten.mjs maakt er de bestanden voor de site van) en
tex/planten_*.png.
"""
import json
import math
import os
import re
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLOK = 2048                    # hoogstens zoveel bladeren per blok
HOUT_VANAF = 0.9               # lagere planten krijgen geen hout: dat zit helemaal in het blad verstopt
CEL_PX = 128                   # maat van één blad in de gezamenlijke bladtextuur
NAAR_THREE = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])      # Blender (z omhoog) naar three.js (y omhoog)


def _log(*a):
    print("PLANTEN:", *a, flush=True)


def _eenheid(a):
    return a / np.maximum(1e-9, np.linalg.norm(a, axis=-1, keepdims=True))


def _srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def _lineair(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def _pixels(im):
    """Beeld als (h, b, 4), onderste rij eerst, kleur lineair."""
    a = np.empty(im.size[0] * im.size[1] * im.channels, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], im.channels)
    if im.channels < 4:
        a = np.concatenate([a[..., :3], np.ones(a.shape[:2] + (1,), np.float32)], 2)
    a[..., :3] = _lineair(a[..., :3])
    return a


def _bewaar(pad, a):
    """a: (h, b, 3 of 4), onderste rij eerst, al in sRGB."""
    h, b = a.shape[:2]
    if a.shape[2] == 3:
        a = np.concatenate([a, np.ones((h, b, 1))], 2)
    im = bpy.data.images.new("_planten", b, h, alpha=True)
    im.alpha_mode = "CHANNEL_PACKED"           # anders wordt de kleur onder doorzichtige delen zwart
    im.pixels.foreach_set(np.ascontiguousarray(a, np.float32).ravel())
    im.filepath_raw, im.file_format = pad, "PNG"
    im.save()
    bpy.data.images.remove(im)


def _verklein(a, b, h):
    """Bilineair naar b x h, met middelen als het beeld kleiner wordt."""
    for as_, n in ((0, h), (1, b)):
        m = a.shape[as_]
        k = max(1, math.ceil(m / n))
        t = (np.arange(n * k) + 0.5) / (n * k) * m - 0.5
        i = np.clip(np.floor(t).astype(int), 0, m - 1)
        j, w = np.minimum(i + 1, m - 1), np.clip(t - i, 0, 1)
        vorm = [1] * a.ndim
        vorm[as_] = -1
        a = np.take(a, i, as_) * (1 - w.reshape(vorm)) + np.take(a, j, as_) * w.reshape(vorm)
        nieuw = list(a.shape)
        nieuw[as_:as_ + 1] = [n, k]
        a = a.reshape(nieuw).mean(as_ + 1)
    return a


def _in_veelhoek(p, x, y):
    in_ = np.zeros(np.broadcast(x, y).shape, bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        kruist = (y0 > y) != (y1 > y)
        in_ ^= kruist & (x < (x1 - x0) * (y - y0) / np.where(y1 == y0, 1e-12, y1 - y0) + x0)
    return in_


# ---------------------------------------------------------------- bladsoorten

def _bladsoorten(namen):
    """Per bladtextuur: de omtrek in driehoeken, een vlieger met hetzelfde oppervlak voor van ver, en het beeldje."""
    from .omgeving import bomen
    kol = math.ceil(math.sqrt(len(namen)))
    beeld = np.zeros((kol * CEL_PX, kol * CEL_PX, 4))
    uit = {}
    for nr, naam in enumerate(namen):
        b = bomen.Bron(naam, False)
        px = _pixels(b.blad_beeld)
        z, vorm, uv = b.zijpunten, b.blad_vorm, b.blad_uv
        lo, hi = uv.min(0), uv.max(0)
        marge = 0.04 * (hi - lo)
        lo, hi = np.maximum(lo - marge, 0), np.minimum(hi + marge, 1)
        maat = np.array([px.shape[1], px.shape[0]])
        (x0, y0), (x1, y1) = np.floor(lo * maat).astype(int), np.ceil(hi * maat).astype(int)
        cel = _verklein(px[y0:y1, x0:x1].astype(np.float64), CEL_PX - 8, CEL_PX - 8)
        n = CEL_PX - 8
        naar = lambda q: (q * maat - [x0, y0]) / [x1 - x0, y1 - y0]          # 0..1 binnen de uitsnede
        rond = naar(uv[[0, *range(2, 2 + z), 1, *range(1 + 2 * z, 1 + z, -1)]])
        t = (np.arange(n) + 0.5) / n
        binnen = _in_veelhoek(rond, t[None, :], t[:, None])
        dicht = cel[..., 3] > 0.5
        blad = binnen & dicht
        gem = cel[blad][:, :3].mean(0)
        dekking = blad.sum() / max(1, binnen.sum())
        cel[~dicht, :3] = gem
        if not b.naald:
            cel[..., 3] = 1.0
        kx, ky = nr % kol, nr // kol
        vol = np.pad(cel, ((4, 4), (4, 4), (0, 0)), mode="edge")
        beeld[ky * CEL_PX:(ky + 1) * CEL_PX, kx * CEL_PX:(kx + 1) * CEL_PX] = vol
        auv = lambda q: (np.array([kx, ky]) * CEL_PX + 4 + naar(q) * n) / (kol * CEL_PX)
        helft = [[0, 1, *range(1 + z, 1, -1)], [0, *range(2 + z, 2 + 2 * z), 1]]
        hoek = np.array([[h[0], h[i], h[i + 1]] for h in helft for i in range(1, len(h) - 1)])
        opp = sum(abs(np.cross(vorm[c] - vorm[a], vorm[d] - vorm[a])) / 2 for a, c, d in hoek)
        nabij = np.column_stack([vorm[hoek.ravel()], auv(uv[hoek.ravel()])])
        # vlieger: voet, breedste punt links en rechts, top
        half = b.blad_opp * dekking
        zijd = np.array([[0.0, 0.0], [0.46, -half], [1.0, 0.0], [0.46, half]])
        A = np.column_stack([vorm, np.ones(len(vorm))])
        naar_uv = np.linalg.lstsq(A, uv, rcond=None)[0]                      # vorm -> uv is (bijna) een draaiing
        zuv = np.column_stack([zijd * [1, 0.8], np.ones(4)]) @ naar_uv
        k = [0, 1, 2, 0, 2, 3]
        uit[naam] = {"rij": nr, "naald": bool(b.naald), "driehoeken": len(hoek), "gemiddeld": [float(q) for q in gem],
                     "dekking": float(dekking), "opp": float(b.blad_opp),
                     "nabij": np.round(nabij, 5).tolist(), "ver": np.round(np.column_stack([zijd[k], auv(zuv[k])]), 5).tolist(),
                     "_vorm": vorm, "_z": z}
        _log(f"blad {naam}: {len(hoek)} driehoeken, dekking {dekking:.2f}, omtrek {opp:.3f} tegen {b.blad_opp:.3f}, kleur {[round(float(q), 3) for q in gem]}")
        if hasattr(b, "hout_beeld"):
            uit[naam]["_schors"] = b.hout_beeld
    beeld[..., :3] = _srgb(beeld[..., :3])
    return uit, beeld


def _schors_beeld(im, px=512):
    """Schors met de demping van het materiaal in de renderscène (verzadiging 0,75)."""
    a = _pixels(im)[..., :3].astype(np.float64)
    a = _verklein(a, px, px)
    v = a.max(2, keepdims=True)
    a = v + (a - v) * 0.75
    return _srgb(a), a.reshape(-1, 3).mean(0)


# ---------------------------------------------------------------- licht in de kroon

def _richtingen(n):
    i = np.arange(n) + 0.5
    z, a = 1 - 2 * i / n, math.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - z * z)
    return np.column_stack([r * np.cos(a), r * np.sin(a), z])


RICHTING = _richtingen(48)


class Kroonlicht:
    """Hoeveel hemel en grond een plek in de kroon ziet, uit de dichtheid van het blad (wet van Beer-Lambert)."""

    def __init__(self, plek, opp):
        self.lo, hi = plek.min(0), plek.max(0)
        self.h = h = max(0.02, (hi - self.lo).max() / 22)
        self.n = n = np.ceil((hi - self.lo) / h).astype(int) + 2
        self.lo = self.lo - h
        i = np.floor((plek - self.lo) / h).astype(int)
        dicht = np.zeros(n)
        np.add.at(dicht, tuple(i.T), opp)
        dicht *= 0.5 / h ** 3                                   # een blad in willekeurige stand houdt de helft tegen
        c = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).reshape(-1, 3)
        som = np.zeros((len(c), len(RICHTING)))
        for k in range(1, int(np.linalg.norm(n)) + 1):
            for r, d in enumerate(RICHTING):
                q = np.rint(c + d * k).astype(int)
                in_ = ((q >= 0) & (q < n)).all(1)
                som[in_, r] += dicht[tuple(q[in_].T)]
        door = np.exp(-(som + 0.35 * dicht.ravel()[:, None]) * h)
        op = RICHTING[:, 2] > 0
        self.veld = np.column_stack([door[:, op].mean(1), door[:, ~op].mean(1), door @ RICHTING / len(RICHTING)]).reshape(*n, 5)

    def __call__(self, p):
        t = np.clip((p - self.lo) / self.h - 0.5, 0, self.n - 1.001)
        i = np.floor(t).astype(int)
        w = t - i
        uit = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    g = np.abs(1 - a - w[:, 0]) * np.abs(1 - b - w[:, 1]) * np.abs(1 - c - w[:, 2])
                    uit = uit + g[:, None] * self.veld[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c]
        return uit[:, 0], uit[:, 1], _eenheid(uit[:, 2:] + [0, 0, 1e-4])


# ---------------------------------------------------------------- inpakken

def _oct(n):
    """Richting als twee getallen van -1 tot 1 (achtvlak)."""
    n = n / np.abs(n).sum(1, keepdims=True)
    p = n[:, :2].copy()
    om = n[:, 2] < 0
    p[om] = (1 - np.abs(n[om][:, [1, 0]])) * np.where(n[om][:, :2] >= 0, 1.0, -1.0)
    return p


def _heel(x, bits):
    m = (1 << bits) - 1
    return np.clip(np.rint(x * m), 0, m).astype(np.uint32)


def _dwarsas(a):
    """Vaste loodrechte as bij een richting; de shader doet precies hetzelfde."""
    hulp = np.where(np.abs(a[:, 2:3]) < 0.9, [[0.0, 0.0, 1.0]], [[1.0, 0.0, 0.0]])
    return _eenheid(np.cross(a, hulp))


def _verspreid(p):
    """Volgorde waarin elk begin van de rij gelijk over de ruimte verdeeld is: Morton, dan de bits omgekeerd."""
    n = len(p)
    q = ((p - p.min(0)) / max(1e-9, np.ptp(p, 0).max()) * 1023).astype(np.uint32)
    code = np.zeros(n, np.uint64)
    for b in range(10):
        for k in range(3):
            code |= ((q[:, k] >> b) & 1).astype(np.uint64) << np.uint64(3 * b + k)
    volg = np.argsort(code, kind="stable")
    bits = max(1, math.ceil(math.log2(max(2, n))))
    i, om = np.arange(n), np.zeros(n, int)
    for b in range(bits):
        om |= ((i >> b) & 1) << (bits - 1 - b)
    return volg[np.argsort(om, kind="stable")]


def _blokken(p, i=None):
    """Deelt punten op in blokken van hoogstens BLOK, steeds in tweeën langs de langste as."""
    i = np.arange(len(p)) if i is None else i
    if len(i) <= BLOK:
        return [i[_verspreid(p[i])]]
    as_ = np.ptp(p[i], 0).argmax()
    s = i[np.argsort(p[i, as_], kind="stable")]
    m = len(s) // 2
    return _blokken(p, s[:m]) + _blokken(p, s[m:])


# ---------------------------------------------------------------- planten

def _lees_vorm(me, blad):
    """Hout en blad uit een mesh van bomen._zet_mesh: het hout als driehoeken, elk blad als voet, assen en maat."""
    nv, np_ = len(me.vertices), len(me.polygons)
    co = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64)
    mat, begin, tel = (np.empty(np_, np.int32) for _ in range(3))
    me.polygons.foreach_get("material_index", mat)
    me.polygons.foreach_get("loop_start", begin)
    me.polygons.foreach_get("loop_total", tel)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers["UVMap"].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    no = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get("normal", no)
    no = no.reshape(-1, 3)
    tint = np.empty(np_, np.float32)
    me.attributes["tint"].data.foreach_get("value", tint)

    def driehoeken(welke):
        """Lussen per driehoek, als waaier."""
        uit = []
        for t in np.unique(tel[welke]):
            b = begin[welke & (tel == t)]
            uit += [np.stack([b, b + k, b + k + 1], 1) for k in range(1, t - 1)]
        return np.concatenate(uit) if uit else np.zeros((0, 3), int)

    lus = driehoeken(mat == 0)
    blad_lus = driehoeken(mat == 1)
    vorm, z = blad["_vorm"], blad["_z"]
    eerste = vi[begin[mat == 1]].min() if (mat == 1).any() else nv
    per, los = 2 + 2 * z, nv - eerste
    recht = los % per == 0 and los // per * 2 == (mat == 1).sum()
    if not recht:                                    # de pluim: linten in plaats van bladeren, gaat mee als hout
        return {"lus": blad_lus, "vi": vi, "co": co, "uv": uv, "no": no, "tint": np.repeat(tint[mat == 1], 2)[: len(blad_lus)], "blad": None}
    p = co[eerste:].reshape(-1, per, 3)
    vouw = 0.22 * np.abs(vorm[:, 1]) - 0.10 * vorm[:, 0] ** 2
    A = np.column_stack([vorm, vouw])[1:]
    assen = np.einsum("kj,njd->nkd", np.linalg.pinv(A), p[:, 1:] - p[:, :1])       # maat x (langs, dwars, normaal)
    maat = np.linalg.norm(assen[:, 0], axis=1)
    langs = _eenheid(assen[:, 0])
    dwars = assen[:, 1] - langs * (assen[:, 1] * langs).sum(1, keepdims=True)
    return {"lus": lus, "vi": vi, "co": co, "uv": uv, "no": no, "tint": None,
            "blad": {"voet": p[:, 0], "langs": langs, "dwars": _eenheid(dwars), "maat": maat, "tint": tint[mat == 1][::2]}}


class Raw:
    """Schrijft blokken getallen achter elkaar en onthoudt waar ze staan."""

    def __init__(self, pad):
        self.f, self.plaats = open(pad, "wb"), 0

    def voeg(self, a):
        a = np.ascontiguousarray(a)
        o = {"plaats": self.plaats, "aantal": int(a.size), "soort": a.dtype.name}
        b = a.tobytes()
        b += b"\0" * (-len(b) % 4)
        self.f.write(b)
        self.plaats += len(b)
        return o


def _planten(obs, G, raw, tex):
    from .omgeving import bomen
    soorten = {**G["omgeving"]["boomsoorten"], **G["omgeving"]["struiksoorten"]}
    per = {}
    for o in obs:
        per.setdefault(o.data.name, []).append(o)
    gebruikt = sorted({o.material_slots[1].material.name[5:] for o in obs})
    bladen, beeld = _bladsoorten(sorted({soorten[s]["blad"] for s in gebruikt}))
    _bewaar(os.path.join(tex, "planten_blad.png"), beeld)
    schors = {}                                      # naam van het model -> gemiddelde kleur
    for s in gebruikt:
        stam = soorten[s].get("stam")
        if stam and stam not in schors:
            im = bladen[stam]["_schors"] if stam in bladen and "_schors" in bladen[stam] else bomen.Bron(stam, False).hout_beeld
            beeld, schors[stam] = _schors_beeld(im)
            _bewaar(os.path.join(tex, f"planten_schors_{stam}.png"), beeld)
    tabel = []
    for s in gebruikt:
        e = {**bomen.STANDAARD, **soorten[s]}
        tabel.append({"naam": s, "blad": e["blad"], "tint": e["tint"], "verzadiging": e["verzadiging"], "helderheid": e["helderheid"]})
    vormen, blokken, planten, bladdata, hout = [], [], [], [], []
    eerste = 0
    for naam in sorted(per):
        t0, lijst = time.time(), per[naam]
        soort = lijst[0].material_slots[1].material.name[5:]
        e = {**bomen.STANDAARD, **soorten[soort]}
        d = _lees_vorm(lijst[0].data, bladen[e["blad"]])
        nr, b = len(vormen), d["blad"]
        alle = [d["co"][d["vi"][d["lus"]].ravel()]] if len(d["lus"]) else []
        if b:
            alle.append(b["voet"])
        alle = np.concatenate(alle)
        lo, maat = alle.min(0), float(np.ptp(alle, 0).max())
        hoogte = float(alle[:, 2].max())
        if b:
            midden = b["voet"] + 0.5 * (b["langs"] * b["maat"][:, None])
            licht = Kroonlicht(midden, bladen[e["blad"]]["opp"] * bladen[e["blad"]]["dekking"] * b["maat"] ** 2)
            hemel, grond, bol = licht(midden)
            grootst = float(b["maat"].max())
            hulp = _dwarsas(b["langs"])
            rol = np.arctan2((b["dwars"] * np.cross(b["langs"], hulp)).sum(1), (b["dwars"] * hulp).sum(1)) / (2 * math.pi) % 1
            q = _heel((b["voet"] - lo) / maat, 16)
            a = _heel(_oct(b["langs"]) * 0.5 + 0.5, 12)
            o = _heel(_oct(bol) * 0.5 + 0.5, 8)
            pak = np.column_stack([
                q[:, 0] | q[:, 1] << 16,
                q[:, 2] | _heel(b["maat"] / grootst, 8) << 16 | _heel(b["tint"], 8) << 24,
                a[:, 0] | a[:, 1] << 12 | _heel(rol * 256 / 255, 8) << 24,
                o[:, 0] | o[:, 1] << 8 | _heel(hemel, 8) << 16 | _heel(grond, 8) << 24]).astype(np.uint32)
            delen = _blokken(b["voet"])
            for i in delen:
                p = midden[i]
                c = (p.min(0) + p.max(0)) / 2
                blokken.append([nr, eerste, len(i), *(NAAR_THREE @ c), float(np.linalg.norm(p - c, axis=1).max() + 0.6 * grootst), float(b["maat"][i].mean())])
                bladdata.append(pak[i])
                eerste += len(i)
        vormen.append({"naam": naam, "soort": gebruikt.index(soort), "oorsprong": lo.tolist(), "maat": maat, "blad_m": grootst if b else 0, "hoogte": hoogte})
        # het hout: hoekpunten met dezelfde plaats en uv samengevoegd
        if len(d["lus"]) and (hoogte > HOUT_VANAF or not b):
            lus = d["lus"].ravel()
            sleutel = np.column_stack([d["vi"][lus], np.rint(d["uv"][lus] * 4096)]).astype(np.int64)
            _, een, hoek = np.unique(sleutel, axis=0, return_index=True, return_inverse=True)
            p, n, uv = d["co"][d["vi"][lus[een]]], d["no"][d["vi"][lus[een]]], d["uv"][lus[een]]
            stam = e.get("stam")
            if b:
                hemel, grond, _ = licht(p)
                kleur = np.full((len(p), 3), e["schors_helderheid"]) if stam else np.tile(bpy.data.materials["stam"].diffuse_color[:3], (len(p), 1))
            else:
                hemel, grond, stam = np.full(len(p), 0.8), np.full(len(p), 0.5), None
                t = np.empty(len(p))
                t[hoek.ravel()] = np.repeat(d["tint"], 3)
                gem = np.array(bladen[e["blad"]]["gemiddeld"])
                v = gem.max()
                kleur = (v + (gem - v) * e["verzadiging"])[None] * (e["helderheid"] * (1 + 0.55 * (t - 0.5)))[:, None]
            hout.append({"vorm": nr, "schors": stam, "punten": len(p), "plaats": raw.voeg(((p - lo) / maat).astype(np.float32)), "normaal": raw.voeg(n.astype(np.float32)),
                         "uv": raw.voeg(uv.astype(np.float32)), "kleur": raw.voeg(kleur.astype(np.float32)), "hemel": raw.voeg(np.column_stack([hemel, grond]).astype(np.float32)),
                         "hoek": raw.voeg(hoek.ravel().astype(np.uint32))})
        for o in lijst:
            planten.append((nr, o))
        _log(f"{naam}: {len(lijst)}x, {len(b['voet']) if b else 0} bladeren, {len(d['lus'])} driehoeken hout, {time.time() - t0:.1f} s")
    for b in bladen.values():
        for k in [k for k in b if k.startswith("_")]:
            del b[k]
    return {"bladen": bladen, "soorten": tabel, "vormen": vormen, "blokken": raw.voeg(np.array(blokken, np.float32)), "blad": raw.voeg(np.concatenate(bladdata)),
            "hout": hout, "schors": {k: [float(q) for q in v] for k, v in schors.items()}}, planten


def _vaste_delen(objs):
    """Alles wat hemel wegneemt, behalve de planten zelf. Klein spul telt niet mee."""
    punten, vlakken = [], []
    for naam, o in objs.items():
        if naam == "beplanting":
            continue
        begin = len(punten)
        punten += [o.matrix_world @ v.co for v in o.data.vertices]
        vlakken += [[begin + i for i in p.vertices] for p in o.data.polygons if p.area > 0.04]
    return BVHTree.FromPolygons(punten, vlakken)


def _open_hemel(boom, planten, vormen):
    """Per plant het deel van de hemel dat niet achter een gebouw zit."""
    op = [Vector(d) for d in _richtingen(96) if d[2] > 0.05]
    uit = []
    for nr, o in planten:
        m = o.matrix_world
        plek = m @ Vector((0, 0, 0.6 * vormen[nr]["hoogte"])) if o.name != "rozenslingers" else Vector((0, 0, 50))
        uit.append(sum(boom.ray_cast(plek, d, 80.0)[0] is None for d in op) / len(op))
    return uit


# ---------------------------------------------------------------- gras

def _gras(obs, G, raw):
    """De plekken van gras.maak, teruggebracht tot tegels van 1 m (gemaaide banen 0,5 m) met een masker van 16 x 16 cellen."""
    from .omgeving import gras
    d, CEL = G["omgeving"]["gras"], gras.CEL
    zoden, kanten = {}, []
    for o in obs:
        m = re.fullmatch(r"gras_(zode|baan|kant)_(\d+)_(\d+)_plekken", o.name)
        if not m:
            continue
        soort, n = m[1], int(m[2])
        co = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", co)
        q = co.reshape(-1, 4, 3)
        hart, as_ = q.mean(1), q[:, 1, :2] - q[:, 0, :2]
        rij = np.column_stack([hart, np.arctan2(as_[:, 1], as_[:, 0]), np.full(len(q), CEL * 2 ** n)])
        kanten.append(rij) if soort == "kant" else zoden.setdefault(soort, []).append(rij)
    midden = G["omgeving"]["plantsoenen"]["midden"]
    a = math.radians(midden["as_graden"])
    g = np.random.default_rng(36)
    tegels, maskers = [], []
    maten = {"zode": 1.0, "baan": d["maaibaan_m"]}
    for soort, oorsprong, hoek in (("zode", np.zeros(2), 0.0), ("baan", np.array(midden["hart_m"]), a)):
        if soort not in zoden:
            continue
        r, maat = np.concatenate(zoden[soort]), maten[soort]
        x = np.array([math.cos(hoek), math.sin(hoek)])
        y = np.array([-x[1], x[0]])
        s = np.column_stack([(r[:, :2] - oorsprong) @ x, (r[:, :2] - oorsprong) @ y])
        t = np.floor(s / maat).astype(int)
        vak = {}
        for i in range(len(r)):
            vak.setdefault((*t[i], round(float(r[i, 2]), 2)), []).append(i)
        k = round(maat / CEL)
        for (tx, ty, _), lijst in sorted(vak.items()):
            m = np.zeros((16, 16), bool)
            for i in lijst:
                c0 = np.rint((s[i] - r[i, 4] / 2 - np.array([tx, ty]) * maat) / CEL).astype(int)
                c1 = c0 + round(r[i, 4] / CEL)
                m[max(0, c0[1]):min(k, c1[1]), max(0, c0[0]):min(k, c1[0])] = True
            hart = oorsprong + (tx + 0.5) * maat * x + (ty + 0.5) * maat * y
            kwart = int(g.integers(4)) if soort == "zode" else (0 if ty % 2 else 2)
            tegels.append([*hart, float(np.median(r[lijst, 2])), hoek, kwart, {"zode": 0, "baan": 1}[soort], int(g.integers(d["varianten"])), m.sum() * CEL ** 2])
            bits = np.packbits(m.ravel(), bitorder="little").view(np.uint32)       # cel (x, y) = bit y * 16 + x
            maskers.append(bits)
    for r in (np.concatenate(kanten) if kanten else []):
        tegels.append([r[0], r[1], r[2], r[3], 0, 2, int(g.integers(d["varianten"])), 2 * CEL * gras.KANT])
        maskers.append(np.full(8, 0xFFFFFFFF, np.uint32))
    # de sprieten zelf: elke zode uit gras._zode, teruggelezen uit zijn hoekpunten
    zode, data, eerste = [], [], 0
    for nr, (soort, maat) in enumerate((("zode", 1.0), ("baan", d["maaibaan_m"]), ("kant", 2 * CEL))):
        for v in range(d["varianten"]):
            co, _, tint = gras._zode(maat, d, np.random.default_rng([36, nr, v]), soort)
            p = co.reshape(-1, 6, 3)
            voet, top = (p[:, 0] + p[:, 1]) / 2, (p[:, 4] + p[:, 5]) / 2
            uit, breedte = top[:, :2] - voet[:, :2], (p[:, 3] - p[:, 2])
            hoog = top[:, 2] - voet[:, 2]
            # lengte en helling uit de top: horizontaal = L x ver, verticaal = L x wortel(1 - ver²)
            lengte = np.hypot(np.linalg.norm(uit, axis=1), hoog)
            ver = np.linalg.norm(uit, axis=1) / lengte
            richting, draai = (np.arctan2(q[:, 1], q[:, 0]) / (2 * math.pi) % 1 for q in (uit, breedte))
            b = np.linalg.norm(breedte[:, :2], axis=1)
            volg = _verspreid(np.column_stack([voet[:, :2], 0 * hoog]))
            plek = _heel(np.clip(voet[:, :2] / maat + 0.5, 0, 1), 16)
            diep = np.clip(-voet[:, 2] / 0.05, 0, 1)
            pak = np.column_stack([
                plek[:, 0] | plek[:, 1] << 16,
                _heel(richting * 256 / 255, 8) | _heel(ver, 8) << 8 | _heel(draai * 256 / 255, 8) << 16 | _heel(lengte / 0.1, 8) << 24,
                _heel(b / 0.008, 8) | _heel(tint[::2], 8) << 8 | _heel(diep, 8) << 16,
                np.zeros(len(b), np.uint32)]).astype(np.uint32)
            zode.append({"soort": nr, "variant": v, "eerste": eerste, "aantal": len(b), "maat": maat})
            data.append(pak[volg])
            eerste += len(b)
    t = np.array(tegels, np.float64)
    t[:, :3] = t[:, :3] @ NAAR_THREE.T                                            # x, hoogte, -y
    _log(f"gras: {t[:, 7].sum():.0f} m2 in {(t[:, 5] < 2).sum()} tegels en {(t[:, 5] == 2).sum()} stukjes kant, {eerste} sprieten in {len(zode)} zoden")
    return {"tegels": raw.voeg(t.astype(np.float32)), "maskers": raw.voeg(np.array(maskers, np.uint32)), "zoden": zode, "spriet": raw.voeg(np.concatenate(data)),
            "varianten": d["varianten"], "cel": CEL, "kleur": [d["kleur_donker"], d["kleur_licht"], d["kleur_dor"]], "breedte_m": d["spriet_breedte_m"], "hoogte_m": d["hoogte_m"]}


# ---------------------------------------------------------------- het geheel

def maak(g, a, hier):
    from . import geo, station, omgeving, materialen, render
    from .omgeving import bomen, gras
    t0 = time.time()
    uit = a.uit if a.uit and not a.uit.endswith("voorbeeld") else os.path.join(hier, "three", "uit")
    tex = os.path.join(uit, "tex")
    os.makedirs(tex, exist_ok=True)
    render.leeg_scene()
    delen = g["bouwdeel"]
    materialen.maak_alle(g.get("kleuren"), g.get("schil"), next((d for d in delen if d["naam"] == "luifel"), None),
                         vloer=next(d["hoogte_vloer_m"] for d in delen if d["naam"] == "middenbouw"))
    B = geo.Bouwer(detail=2)
    station.bouw_station(B, g)
    omgeving.bouw_omgeving(B, g)
    objs = render.maak_objecten(B, {d["naam"]: d["betrouwbaarheid"] for d in delen})
    # welke materialen alleen in de lichte beplanting voorkomen: die groepen verbergt de kijker
    mats = {n: {o.data.materials[i].name for i in {p.material_index for p in o.data.polygons}} for n, o in objs.items()}
    licht = sorted(mats.get("beplanting", set()) - set().union(*(m for n, m in mats.items() if n != "beplanting")))
    gedeeld = sorted(mats.get("beplanting", set()) - set(licht))
    _log(f"lichte beplanting: {licht}; ook elders gebruikt: {gedeeld}")
    boom_obs = bomen.maak(B, g)
    if not boom_obs:
        raise SystemExit("PLANTEN: geen modellen gevonden")
    raw = Raw(os.path.join(uit, "planten.raw"))
    d, planten = _planten(boom_obs, g, raw, tex)
    boom = _vaste_delen(objs)
    open_ = _open_hemel(boom, planten, d["vormen"])
    r = np.random.default_rng(37)
    C = np.eye(4)
    C[:3, :3] = NAAR_THREE
    rij = []
    for (nr, o), op in zip(planten, open_):
        m = C @ np.array(o.matrix_world) @ C.T
        rij.append([*m[:3].ravel(), nr, float(r.random()), op, 0.0])
    d["planten"] = raw.voeg(np.array(rij, np.float32))
    _log(f"{len(rij)} planten; open hemel {min(open_):.2f} tot {max(open_):.2f}")
    d["gras"] = _gras(gras.maak([o for n, o in objs.items() if n != "beplanting"], g), g, raw)
    d["betrouwbaarheid"] = objs["beplanting"].get("betrouwbaarheid", "C")
    d["verberg"] = licht
    raw.f.close()
    with open(os.path.join(uit, "planten.json"), "w") as f:
        json.dump(d, f, ensure_ascii=False)
    _log(f"KLAAR in {time.time() - t0:.0f} s; {raw.plaats / 1e6:.1f} MB in {uit}")
