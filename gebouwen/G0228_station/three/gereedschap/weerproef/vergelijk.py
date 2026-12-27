"""Vergelijkt drie manieren om weerkaatst zonlicht mee te laten lopen met de volledige berekening.

  python vergelijk.py <map met z_k1..z_k4, z_m1, z_m2> [cel in m]

Vier standen (k1-k4) zijn vooraf berekend; twee andere (m1, m2) liggen ertussenin en gelden als waarheid. Uit licht_<groep>.bin.
  nu de lichtkaart van main, die niet meebeweegt
  A  de lichtkaart van nu (k2), geschaald met de zon op een liggend vlak
  B  een grof raster met zes richtingen per cel, vloeiend tussen de twee dichtstbijzijnde standen, met de tekening van de lichtkaart van nu
  B0 hetzelfde raster zonder die tekening
  Bz B met de zuinige opslag: acht bits per kleur, op een logaritmische schaal, en zo ook tussen de vakken gemengd
  C  de hele lichtkaart op elke stand, vloeiend tussen de twee dichtstbijzijnde
"""
import json, os, sys
from pathlib import Path
import numpy as np

MAP, CEL = Path(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
GROEPEN = ['buiten_baksteen_lm', 'buiten_kapdak_lm', 'buiten_perron_lm', 'buiten_perron_keper_lm', 'binnen_kalk_lm', 'binnen_kap_lm', 'buiten_perron_vc']
LUM, rng, TEL = np.array([0.2126, 0.7152, 0.0722]), np.random.default_rng(int(os.environ.get("ZAAD", 1))), 160_000
ANDER = ['x1', 'x2']
KEY, PROEF = ['k1', 'k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'k8'], {'m1': ('k1', 'k2'), 'm2': ('k3', 'k4')}
if '--fijn' in sys.argv:
    PROEF = {'m1': ('k5', 'k6'), 'm2': ('k7', 'k8')}                              # halve afstand tussen de standen
inv = {z: json.loads((MAP / f'z_{z}/vorm.json').read_text()) for z in [*KEY, 'm1', 'm2', *ANDER] if (MAP / f'z_{z}/licht_buiten_perron_vc.bin').exists()}
zon = {z: np.array(v['zon']['richting']) for z, v in inv.items()}
vorm = np.memmap(MAP / 'z_k1/vorm.bin', dtype=np.uint8, mode='r')


def tabel(van, vorm_, soort):
    return np.frombuffer(vorm[van:van + int(np.prod(vorm_)) * 4].tobytes(), dtype=soort).reshape(vorm_)


def punten(g):
    """Willekeurige plekken op de driehoeken, gelijk verdeeld over het oppervlak: plek, normaal en waar het licht staat."""
    pos, nor, idx = tabel(g['pos'], (g['nv'], 3), np.float32), tabel(g['nor'], (g['nv'], 3), np.float32), tabel(g['idx'], (g['ni'] // 3, 3), np.uint32)
    a, b, c = (pos[idx[:, k]] for k in range(3))
    opp = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    t = rng.choice(len(idx), TEL, p=opp / opp.sum())
    r1, r2 = np.sqrt(rng.random(TEL)), rng.random(TEL)
    w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)[:, :, None]
    p, n = (pos[idx[t]] * w).sum(1), (nor[idx[t]] * w).sum(1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    if g['soort'] == 'lm':
        uv = (tabel(g['uv'], (g['nv'], 2), np.float32)[idx[t]] * w).sum(1)
        q = np.clip((uv * g['px']).astype(int), 0, g['px'] - 1)
        return p, n, (q[:, 1] * g['px'] + q[:, 0],)
    return p, n, (idx[t], w)


def lees(z, naam):
    d = np.fromfile(MAP / f'z_{z}/licht_{naam}.bin', dtype=np.float16).reshape(-1, 8).astype(np.float32)
    return d


def op(d, waar):
    return d[waar[0]] if len(waar) == 1 else (d[waar[0]] * waar[1]).sum(1)


P, N, G, licht, geldig = [], [], [], {z: [] for z in inv}, []
hemel = []
for i, naam in enumerate(GROEPEN):
    g = next(x for x in inv['k1']['groepen'] if x['naam'] == naam)
    p, n, waar = punten(g)
    ok = np.ones(TEL, bool)
    for z in inv:
        v = op(lees(z, naam), waar)
        ok &= v[:, 3] > 0.99
        licht[z].append(v[:, 4:7])
    hemel.append(v[:, :3]); P.append(p); N.append(n); G.append(np.full(TEL, i)); geldig.append(ok)
ok = np.concatenate(geldig)
P, N, G, hemel = (np.concatenate(x)[ok] for x in (P, N, G, hemel))
E = {z: np.concatenate(v)[ok] for z, v in licht.items()}
# Plekken die bijna geen licht krijgen (de binnenkant van muren, achter plinten) zie je niet. Onder 0,01 is ruim honderd keer zo donker als het plein.
zicht = np.max([(E[z] + hemel) @ LUM for z in E], 0) > 0.01
P, N, G, hemel = (x[zicht] for x in (P, N, G, hemel)); E = {z: e[zicht] for z, e in E.items()}
print(f'{len(P)} zichtbare plekken van {len(zicht)}, cel {CEL} m')

# het raster: per cel zes richtingen, het gemiddelde van de punten in die cel (een andere helft dan die van de toets)
leer = rng.random(len(P)) < 0.5
_grens = [tabel(g['pos'], (g['nv'], 3), np.float32) for g in inv['k1']['groepen'] if g['ni']]
laag = np.min([p.min(0) for p in _grens], 0) - CEL             # het hele model
maat = np.ceil((np.max([p.max(0) for p in _grens], 0) - laag) / CEL).astype(int) + 2
as_ = np.stack([np.maximum(N, 0), np.maximum(-N, 0)], 2).reshape(-1, 6) ** 2


def raster(e, wie):
    q = (P[wie] - laag) / CEL - 0.5
    i0, f = np.floor(q).astype(int), None
    f = q - i0
    som, gew = np.zeros((maat.prod() * 6, 3)), np.zeros(maat.prod() * 6)
    for h in range(8):
        o = np.array([h & 1, h >> 1 & 1, h >> 2])
        w = np.prod(np.where(o, f, 1 - f), 1)
        c = np.ravel_multi_index(tuple((i0 + o).T), maat) * 6
        for r in range(6):
            ww = w * as_[wie, r]
            gew += np.bincount(c + r, ww, len(gew))
            for k in range(3):
                som[:, k] += np.bincount(c + r, ww * e[wie, k], len(gew))
    return som, gew


STOPS, ONDER = 14, -9                                          # de zuinige opslag: 2^-9 tot 2^5, in stappen van 0,055 stop


def inpak(v):
    return np.clip(np.round((np.log2(np.maximum(v, 1e-9)) - ONDER) / STOPS * 255), 0, 255).astype(np.uint8)


def uit_raster(som, gew, wie, zuinig=False):
    q = (P[wie] - laag) / CEL - 0.5
    i0 = np.floor(q).astype(int); f = q - i0
    t, g = np.zeros((wie.sum(), 3)), np.zeros(wie.sum())
    if zuinig:                                               # zoals de videokaart het doet: per richting mengen op de log-schaal, dan pas optellen
        code = inpak(som / np.maximum(gew, 1e-9)[:, None])
        for r in range(6):
            s, k = np.zeros_like(t), np.zeros_like(g)
            for h in range(8):
                o = np.array([h & 1, h >> 1 & 1, h >> 2]); w = np.prod(np.where(o, f, 1 - f), 1)
                c = np.ravel_multi_index(tuple((i0 + o).T), maat) * 6 + r
                w = w * (gew[c] > 1e-3); s += code[c] * w[:, None]; k += w
            ww = as_[wie, r] * (k > 1e-6)
            t += np.exp2(s / np.maximum(k, 1e-6)[:, None] / 255 * STOPS + ONDER) * ww[:, None]; g += ww
        return t / np.maximum(g, 1e-6)[:, None]
    for h in range(8):
        o = np.array([h & 1, h >> 1 & 1, h >> 2])
        w = np.prod(np.where(o, f, 1 - f), 1)
        c = np.ravel_multi_index(tuple((i0 + o).T), maat) * 6
        for r in range(6):
            vol = gew[c + r] > 1e-3
            ww = w * as_[wie, r] * vol
            t += (som[c + r] / np.maximum(gew[c + r], 1e-9)[:, None]) * ww[:, None]; g += ww
    return t / np.maximum(g, 1e-6)[:, None]


R = {z: raster(E[z], leer) for z in KEY if z in E}
BLOK = np.array([4, 2, 4])


def heel_model():
    """Welke vakken en richtingen raakt het hele model, dus niet alleen de onderdelen van deze proef? En in welke vakken begint een interpolatie?"""
    vol, begin = np.zeros((*maat, 6), bool), np.zeros(maat, bool)
    for g in inv['k1']['groepen']:
        if not g['ni']:
            continue
        pos, nor, idx = tabel(g['pos'], (g['nv'], 3), np.float32), tabel(g['nor'], (g['nv'], 3), np.float32), tabel(g['idx'], (g['ni'] // 3, 3), np.uint32)
        a, b, c = (pos[idx[:, k]] for k in range(3)); opp = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        k = int(min(1e6, max(2e4, opp.sum() * 4))); t = rng.choice(len(idx), k, p=opp / opp.sum())
        r1, r2 = np.sqrt(rng.random(k)), rng.random(k); w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)[:, :, None]
        p, n = (pos[idx[t]] * w).sum(1), (nor[idx[t]] * w).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
        q = (p - laag) / CEL - 0.5; i0 = np.floor(q).astype(int); f = q - i0; begin[tuple(i0.T)] = True
        for h in range(8):
            o = np.array([h & 1, h >> 1 & 1, h >> 2]); w = np.prod(np.where(o, f, 1 - f), 1); c = i0 + o
            for r in range(6):
                m = w * np.maximum(n[:, r // 2] * (1 - 2 * (r % 2)), 0) ** 2 > 1e-2; vol[c[m, 0], c[m, 1], c[m, 2], r] = True
    return vol, begin


if '--raster' in sys.argv:
    """Schrijft het raster voor de proef: de gevulde vakken (u32) en per stand drie bytes per vak. raster.json zegt welke blokken er zijn."""
    standen = [z for z in KEY if z in E and (z in sys.argv[4:] or len(sys.argv) < 5)]
    vol_, begin = heel_model(); waar = np.flatnonzero(vol_.reshape(-1)); delen = [waar.astype(np.uint32).tobytes()]
    for z in standen:
        som, gew = raster(E[z], np.ones(len(P), bool))
        v = (som / np.maximum(gew, 1e-9)[:, None]).reshape(*maat, 6, 3); vol = (gew > 1e-3).reshape(*maat, 6)
        for _ in range(12):                                  # deze proef kent het licht van zeven onderdelen; de rest krijgt het gemiddelde van de buren
            s, n = np.zeros_like(v), np.zeros(vol.shape)
            for as__ in range(3):
                for d in (-1, 1):
                    s += np.roll(v * vol[..., None], d, as__); n += np.roll(vol, d, as__)
            nieuw = ~vol & (n > 0); v[nieuw] = s[nieuw] / n[nieuw][:, None]; vol = vol | nieuw
        delen.append(inpak(v.reshape(-1, 3)[waar]).tobytes())
    blokken = np.unique(np.argwhere(begin) // BLOK, axis=0)
    (MAP / 'raster.bin').write_bytes(b''.join(delen))
    (MAP / 'raster.json').write_text(json.dumps(dict(maat=maat.tolist(), laag=laag.tolist(), cel=CEL, blok=BLOK.tolist(), stops=STOPS, onder=ONDER, vakken=len(waar), blokken=blokken.tolist(), standen=[dict(naam=z, richting=zon[z].tolist()) for z in standen], nu=standen.index('k2'))))
    print('raster.bin', len(standen), 'standen', maat.tolist(), 'vakken', len(waar), 'blokken', len(blokken)); raise SystemExit
toets, uitslag = ~leer, []
h_nu = hemel[toets]
for m, (x, y) in PROEF.items():
    if m not in E or x not in E or y not in E:
        continue
    # plek tussen de twee standen, naar de hoek
    a, b = (np.arccos(np.clip(zon[m] @ zon[q], -1, 1)) for q in (x, y)); t = a / (a + b)
    echt = E[m][toets]
    ra, rb, r2 = (uit_raster(*R[q], toets) for q in (x, y, 'k2'))
    B0 = ra * (1 - t) + rb * t
    tekening = np.clip((E['k2'][toets] @ LUM + 1e-3) / (r2 @ LUM + 1e-3), 0.25, 4)[:, None]
    Z = uit_raster(*R[x], toets, True) * (1 - t) + uit_raster(*R[y], toets, True) * t
    tekZ = np.clip((E['k2'][toets] @ LUM + 1e-3) / (uit_raster(*R['k2'], toets, True) @ LUM + 1e-3), 0.25, 4)[:, None]
    kand = {'nu': E['k2'][toets], 'A': E['k2'][toets] * zon[m][1] / zon['k2'][1], 'B': B0 * tekening, 'Bz': Z * tekZ, 'B0': B0, 'C': E[x][toets] * (1 - t) + E[y][toets] * t}
    if 'x' + m[1:] in E:                                      # dezelfde stand, andere ruis: beter kan geen enkele kandidaat
        kand['ruis'] = E['x' + m[1:]][toets]
    for naam, e in kand.items():
        for wat, plus in (('weerkaatst', 0), ('met hemel', h_nu)):
            s = np.log2((e + plus) @ LUM + 2e-3) - np.log2((echt + plus) @ LUM + 2e-3)
            for groep in [-1, *range(len(GROEPEN))]:
                q = np.abs(s[G[toets] == groep] if groep >= 0 else s)
                uitslag.append(dict(stand=m, kandidaat=naam, licht=wat, groep='alles' if groep < 0 else GROEPEN[groep], midden=np.median(q), p95=np.quantile(q, .95), scheef=float(np.median(s if groep < 0 else s[G[toets] == groep]))))
    # waar zit de fout? naar hoe licht de plek is, en of de zon er tussen de twee standen aan- of uitgaat
    tot = (echt + h_nu) @ LUM; helder = np.quantile(tot, .9)
    wissel = np.abs(np.log2((E[x][toets] @ LUM + .01) / (E[y][toets] @ LUM + .01))) > 2
    # de eis die het voorstel van ronde 1 vastlegde (PR #267); niet meer schuiven
    for naam in kand:
        s = np.abs(np.log2((kand[naam] + h_nu) @ LUM + 2e-3) - np.log2(tot + 2e-3)); drie = np.median(s), np.quantile(s[tot > helder / 8], .95), np.quantile(s, .95)
        print(f'  EIS {m} {naam:4}: helft {drie[0]:.2f} (0,25), lichte plekken 95% {drie[1]:.2f} (1,0), alles 95% {drie[2]:.2f} (1,5)  {"gehaald" if drie[0] <= .25 and drie[1] <= 1 and drie[2] <= 1.5 else "NIET gehaald"}')
    for naam in ('B', 'C', 'ruis'):
        if naam not in kand: continue
        s = np.abs(np.log2((kand[naam] + h_nu) @ LUM + 2e-3) - np.log2(tot + 2e-3)); fout = s > 1
        rij = [(n, w) for n, w in (('lichter dan 1/8 van het felste', tot > helder / 8), ('1/8 tot 1/64', (tot <= helder / 8) & (tot > helder / 64)), ('donkerder', tot <= helder / 64), ('licht verandert sterk tussen de standen', wissel), ('licht verandert weinig', ~wissel))]
        print(f'  {m} {naam}: meer dan 1 stop ernaast {fout.mean() * 100:.1f}%; ' + '; '.join(f'{n}: {fout[w].mean() * 100:.1f}% van {w.mean() * 100:.0f}% van de plekken, 95% binnen {np.quantile(s[w], .95):.2f}' for n, w in rij))
for u in uitslag:
    if u['groep'] == 'alles' or u['licht'] == 'met hemel':
        print(f"{u['stand']} {u['licht']:10} {u['groep']:24} {u['kandidaat']:3} helft binnen {u['midden']:.2f}  95% binnen {u['p95']:.2f}  scheef {u['scheef']:+.2f}  {'goed' if u['midden'] <= .25 and u['p95'] <= 1 else ''}")
print('raster:', maat.tolist(), 'gevulde cellen', int((R['k1'][1].reshape(-1, 6).sum(1) > 1e-3).sum()), 'van', int(maat.prod()))
(MAP / f'vergelijk_{CEL:g}.json').write_text(json.dumps(uitslag, indent=1))
