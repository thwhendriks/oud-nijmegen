"""Weerkaatst zonlicht op andere zonnestanden, voor het weer in de kijker (#264).

Het lichtprogramma (licht/) berekent een zonnestand op zeven grote onderdelen. Dit gereedschap neemt daar monsters van, en maakt van alle
standen samen het grove raster dat de kijker mengt naar de zon van nu (web/volledig/weerlicht.js).

  python licht_raster.py monster <map met vorm.json en licht_*.bin> <uit.npz>          een stand; de grote bestanden zijn daarna niet meer nodig
  python licht_raster.py pak <map met *.npz> <map met vorm.json en vorm.bin> <uit>     alle standen samen naar <uit>/weerlicht.bin
  python licht_raster.py lampen <map met vorm.json en licht_*.bin> <uit.npz>           hetzelfde model met een zwarte hemel: alleen lamplicht
  python licht_raster.py grond <map met hemel> <map met alleen lampen> <uit.npz>       hoeveel van het licht op straat en stoep van de lantaarns komt
  python licht_raster.py past <map met vorm.json en vorm.bin> <map van delen>          hoort het raster bij dit model? Zo ja, dan komt het model in weer.json
  python licht_raster.py toets <map met *.npz> <map met vorm.*> <naam> ...                             elke genoemde stand uit de andere standen, tegen de berekening
"""
import json, sys, zlib
from pathlib import Path
import numpy as np

GROEPEN = ['buiten_baksteen_lm', 'buiten_kapdak_lm', 'buiten_perron_lm', 'buiten_perron_keper_lm', 'binnen_kalk_lm', 'binnen_kap_lm', 'buiten_perron_vc']
GROND = ['buiten_kassei_lm', 'buiten_trottoir_lm', 'buiten_terrein_lm', 'buiten_trottoirband_lm']   # alleen voor het lamplicht (grond)
TEL = 160_000
LUM = np.array([0.2126, 0.7152, 0.0722])


class Vorm:
    def __init__(self, map_):
        self.v = json.loads((map_ / 'vorm.json').read_text())
        self.b = np.memmap(map_ / 'vorm.bin', dtype=np.uint8, mode='r')
        self.groepen = {g['naam']: g for g in self.v['groepen']}

    def tabel(self, van, vorm, soort):
        return np.frombuffer(self.b[van:van + int(np.prod(vorm)) * 4].tobytes(), dtype=soort).reshape(vorm)

    def hoeken(self, g):
        return self.tabel(g['pos'], (g['nv'], 3), np.float32), self.tabel(g['nor'], (g['nv'], 3), np.float32), self.tabel(g['idx'], (g['ni'] // 3, 3), np.uint32)

    def vlak(self, g):
        pos, _, idx = self.hoeken(g)
        return float(np.linalg.norm(np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]]), axis=1).sum())

    def plekken(self, g, tel, rng):
        """Willekeurige plekken op de driehoeken, gelijk verdeeld over het oppervlak."""
        pos, nor, idx = self.hoeken(g)
        a, b, c = (pos[idx[:, k]] for k in range(3))
        opp = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        if tel is None:
            tel = int(min(1e6, max(2e4, opp.sum() * 4)))
        t = rng.choice(len(idx), tel, p=opp / opp.sum())
        r1, r2 = np.sqrt(rng.random(tel)), rng.random(tel)
        w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)[:, :, None]
        p, n = (pos[idx[t]] * w).sum(1), (nor[idx[t]] * w).sum(1)
        return p, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6), idx[t], w


def neem(map_, groepen=GROEPEN):
    vorm, rng = Vorm(map_), np.random.default_rng(7)                     # altijd dezelfde plekken, dan zijn de standen te vergelijken
    P, N, G, zon, hemel, goed = [], [], [], [], [], []
    for i, naam in enumerate(groepen):
        g = vorm.groepen[naam]
        p, n, hoek, w = vorm.plekken(g, TEL, rng)
        d = np.fromfile(map_ / f'licht_{naam}.bin', np.float16).reshape(-1, 8).astype(np.float32)
        if g['soort'] == 'lm':
            uv = (vorm.tabel(g['uv'], (g['nv'], 2), np.float32)[hoek] * w).sum(1)
            q = np.clip((uv * g['px']).astype(int), 0, g['px'] - 1)
            v = d[q[:, 1] * g['px'] + q[:, 0]]
        else:
            v = (d[hoek] * w).sum(1)
        P.append(p); N.append(n); G.append(np.full(TEL, i, np.uint8)); goed.append(v[:, 3] > 0.99); zon.append(v[:, 4:7]); hemel.append(v[:, :3])
    return vorm, *(np.concatenate(x) for x in (P, N, G, zon, hemel, goed))


def monster(map_, uit):
    vorm, P, N, G, zon, hemel, goed = neem(map_)
    z = vorm.v['zon']
    vast = Path(uit).with_name('plekken.npz')                            # wat voor elke stand gelijk is staat er één keer
    if not vast.exists():
        np.savez(vast, plek=P.astype(np.float32), normaal=N.astype(np.float16), groep=G, hemel=hemel.astype(np.float16))
    np.savez(uit, goed=goed, zon=zon.astype(np.float16), richting=np.array(z['richting']) / np.linalg.norm(z['richting']))
    print(uit, f"{goed.mean() * 100:.1f}% geldig")


def lampen(map_, uit):
    _, _, _, _, _, hemel, _ = neem(map_)
    np.savez(uit, hemel=hemel.astype(np.float16))


def grond(heel, lampen_, uit):
    _, P, N, _, _, hemel, goed = neem(heel, GROND)
    lamp = neem(lampen_, GROND)[5]
    np.savez(uit, plek=P[goed].astype(np.float32), normaal=N[goed].astype(np.float16), hemel=hemel[goed].astype(np.float16), lampen=lamp[goed].astype(np.float32))
    print(uit, f"{goed.mean() * 100:.1f}% geldig")


STOPS, ONDER = 14, -9                                                      # zoals RASTER in shaders.js: 2^-9 tot 2^5, in stappen van 0,055 stop
BLOK = np.array([4, 2, 4])
ZONES = {'buiten': 4.0, 'binnen': 2.0}                                     # maat van een vak (m); in de hal is alles kleiner


def zone_van(naam):
    return 'binnen' if naam.startswith('binnen_') else 'buiten'


def inpak(v):
    return np.clip(np.round((np.log2(np.maximum(v, 1e-9)) - ONDER) / STOPS * 255), 0, 255).astype(np.uint8)


def uitpak(c):
    return np.exp2(c / 255 * STOPS + ONDER)


def acht(plek, z):
    """De acht vakken om een plek, met hun gewicht."""
    q = (plek - z['laag']) / z['cel'] - 0.5
    i0 = np.floor(q).astype(int)
    f = q - i0
    for h in range(8):
        o = np.array([h & 1, h >> 1 & 1, h >> 2])
        yield np.ravel_multi_index(tuple((i0 + o).T), z['maat']) * 6, np.prod(np.where(o, f, 1 - f), 1)


def zes(n):
    return np.stack([np.maximum(n, 0), np.maximum(-n, 0)], 2).reshape(-1, 6) ** 2


def maak_zones(vorm):
    """Per zone: waar het raster ligt, welke vakken en richtingen het hele model raakt, en in welke blokken een plek kan liggen."""
    rng, uit = np.random.default_rng(3), {}
    for naam, cel in ZONES.items():
        groepen = [g for g in vorm.v['groepen'] if g['ni'] and zone_van(g['naam']) == naam]
        grens = [vorm.hoeken(g)[0] for g in groepen]
        laag = np.min([p.min(0) for p in grens], 0) - cel
        z = dict(cel=cel, laag=laag, maat=(np.ceil((np.max([p.max(0) for p in grens], 0) - laag) / cel).astype(int) + 2))
        vol, begin = np.zeros(z['maat'].prod() * 6, bool), []
        for g in groepen:
            p, n, _, _ = vorm.plekken(g, None, rng)
            begin.append(np.unique(np.floor((p - laag) / cel - 0.5).astype(int) // BLOK, axis=0))
            for c, w in acht(p, z):
                for r in range(6):
                    vol[c[w * zes(n)[:, r] > 1e-2] + r] = True
        z['waar'], z['blokken'] = np.flatnonzero(vol), np.unique(np.concatenate(begin), axis=0)
        uit[naam] = z
    return uit


def raster(z, plek, normaal, e):
    """Gemiddelde van de monsters per vak en richting. Wat geen monster heeft krijgt het gemiddelde van de buren."""
    k, a = e.shape[1], zes(normaal)
    som, gew = np.zeros((z['maat'].prod() * 6, k)), np.zeros(z['maat'].prod() * 6)
    for c, w in acht(plek, z):
        for r in range(6):
            ww = w * a[:, r]
            gew += np.bincount(c + r, ww, len(gew))
            for i in range(k):
                som[:, i] += np.bincount(c + r, ww * e[:, i], len(gew))
    v, vol = (som / np.maximum(gew, 1e-9)[:, None]).reshape(*z['maat'], 6, k), (gew > 1e-3).reshape(*z['maat'], 6)
    v[~vol] = 0
    for _ in range(24):
        s, n = np.zeros_like(v), np.zeros(vol.shape)
        for as_ in range(3):
            for d in (-1, 1):
                s += np.roll(v * vol[..., None], d, as_); n += np.roll(vol, d, as_)
        nieuw = ~vol & (n > 0)
        v[nieuw] = s[nieuw] / n[nieuw][:, None]; vol |= nieuw
    return v.reshape(-1, k)


def lees_uit(code, z, plek, normaal):
    """Zoals de videokaart het doet: per richting mengen op de logaritmische schaal, dan pas optellen."""
    a, uit = zes(normaal), np.zeros((len(plek), code.shape[1]))
    som = [np.zeros_like(uit) for _ in range(6)]
    for c, w in acht(plek, z):
        for r in range(6):
            som[r] += code[c + r] * w[:, None]
    for r in range(6):
        uit += uitpak(som[r]) * a[:, r, None]
    return uit


class Monsters:
    def __init__(self, map_):
        v = np.load(map_ / 'plekken.npz')
        self.plek, self.normaal, self.groep, self.hemel = v['plek'], v['normaal'].astype(np.float32), v['groep'], v['hemel'].astype(np.float32)
        self.normaal /= np.maximum(np.linalg.norm(self.normaal, axis=1, keepdims=True), 1e-6)
        self.standen = {f.stem: np.load(f) for f in sorted(map_.glob('*.npz')) if f.stem not in ('plekken', 'lampen')}
        self.richting = {k: s['richting'] for k, s in self.standen.items()}
        self.goed = np.all([s['goed'] for s in self.standen.values()], 0)
        self.binnen = np.array([zone_van(g) == 'binnen' for g in GROEPEN])[self.groep]
        self.lampen = map_ / 'lampen.npz'

    def zon(self, naam):
        return self.standen[naam]['zon'].astype(np.float32)

    def zone(self, naam):
        return self.goed & (self.binnen == (naam == 'binnen'))


# ---------------------------------------------------------------- welke standen (hetzelfde als in weerlicht.js)
def op_vlak(r):
    x, y, z = r
    l, h = np.hypot(x, z), np.arccos(np.clip(y, -1, 1))
    return np.array([x / l * h, z / l * h]) if l > 1e-9 else np.zeros(2)


def kruis(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def mengsel(q, P):
    n, beste, ver = len(P), None, np.inf
    for a in range(n):
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                o = kruis(P[a], P[b], P[c])
                if abs(o) < 1e-6:
                    continue
                m = np.linalg.solve(2 * np.array([P[b] - P[a], P[c] - P[a]]), [P[b] @ P[b] - P[a] @ P[a], P[c] @ P[c] - P[a] @ P[a]])
                r = np.linalg.norm(P[a] - m)
                if any(np.linalg.norm(P[i] - m) < r - 1e-9 for i in range(n) if i not in (a, b, c)):
                    continue
                w = np.array([kruis(q, P[b], P[c]), kruis(P[a], q, P[c]), kruis(P[a], P[b], q)]) / o
                if (w >= -1e-9).all():
                    return [(i, x) for i, x in zip((a, b, c), w) if x > 1e-6]
                for i, j in ((a, b), (b, c), (c, a)):
                    d = P[j] - P[i]; t = np.clip((q - P[i]) @ d / (d @ d), 0, 1); v = np.linalg.norm(P[i] + d * t - q)
                    if v < ver - 1e-12:
                        ver, beste = v, [(k, x) for k, x in ((i, 1 - t), (j, t)) if x > 1e-6]
    return beste


DAK = 0.5                                                                  # maat van een vak in de dakkaart (m)
GEEN_DAK = ('draad', 'mast', 'loof', 'naald', 'gras', 'heester', 'rail', 'bord', 'paal', 'lamp', 'stam')


def dakkaart(vorm):
    """Van boven gezien: hoe hoog ligt het dak? Daaronder valt geen regen. Elk vak is verdeeld in 16 stukjes, en het dak ligt waar de helft daarvan
    minstens zo hoog reikt: een draad of een mast houdt niets tegen. Geeft de kaart in stappen van 1/4 m, en zijn hoek."""
    rng, groepen = np.random.default_rng(5), [g for g in vorm.v['groepen'] if g['ni'] and not any(x in g['naam'] for x in GEEN_DAK)]
    grens = [vorm.hoeken(g)[0] for g in groepen]
    laag, hoog = np.floor(np.min([p.min(0) for p in grens], 0)) - 1, np.ceil(np.max([p.max(0) for p in grens], 0)) + 1
    fijn = DAK / 4
    maat = np.ceil((hoog - laag)[[0, 2]] / DAK).astype(int)
    top = np.full(maat * 4, laag[1], np.float32)
    for g in groepen:
        a = vorm.vlak(g)
        for _ in range(int(np.ceil(a * 200 / 1e6))):                        # 200 plekken per m2, dus ruim 3 per stukje
            p, n, _, _ = vorm.plekken(g, 1_000_000 if a * 200 > 1e6 else int(a * 200) + 1000, rng)
            p = p[np.abs(n[:, 1]) > 0.15]
            i = np.floor((p[:, [0, 2]] - laag[[0, 2]]) / fijn).astype(int)
            np.maximum.at(top, (i[:, 0], i[:, 1]), p[:, 1])
    vak = np.sort(top.reshape(maat[0], 4, maat[1], 4).transpose(0, 2, 1, 3).reshape(*maat, 16), 2)[:, :, 8]
    return np.clip(np.round((vak - laag[1]) * 4), 0, 255).astype(np.uint8), laag


def bollen(vorm):
    """De lampbollen aan de masten: plek, straal en hoe fel ze zijn. Een natte straat weerspiegelt ze."""
    uit, gloed = [], [0, 0, 0]
    for g in vorm.v['groepen']:
        if not g['naam'].startswith('buiten_lamp_') or 'opaal' in g['naam'] or not g['ni'] or not max(g['gloed'] or [0]):
            continue
        # De koplampen in de fietsenstalling delen het materiaal met de masten.
        # Alleen de bollen boven 3 m tellen voor de spiegeling op de natte straat.
        pos, _, idx = vorm.hoeken(g)
        hoog = pos[idx, 1] > 3
        if np.any(hoog.any(axis=1) != hoog.all(axis=1)):
            raise ValueError(f"{g['naam']} heeft een lampvlak over de grens van 3 m")
        idx = idx[hoog.all(axis=1)]
        if not len(idx):
            continue
        bol, gloed = [], g['gloed']
        for q in np.unique(np.round(pos[np.unique(idx)], 2), axis=0):
            for b in bol:
                if np.linalg.norm(b[0] / b[1] - q) < 0.6:
                    b[0] += q; b[1] += 1
                    break
            else:
                bol.append([q.astype(float), 1])
        a, b, c = (pos[idx[:, k]] for k in range(3))
        vlak = float(np.linalg.norm(np.cross(b - a, c - a), axis=1).sum())
        straal = float(np.sqrt(vlak / len(bol) / (4 * np.pi)))
        uit += [np.round([*(b[0] / b[1]), straal], 3).tolist() for b in bol]
    return dict(gloed=[round(float(x), 3) for x in gloed], bollen=uit)


def pak(map_, vorm_, uit):
    M, vorm = Monsters(map_), Vorm(vorm_)
    bak = np.array(vorm.v['zon']['richting']); bak /= np.linalg.norm(bak)
    namen = [k for k in M.richting if not k.startswith('t')]               # t1, t2 ...: alleen om te toetsen
    nu = next(k for k in namen if M.richting[k] @ bak > 0.9999)
    zones, uit = maak_zones(vorm), Path(uit)
    uit.mkdir(parents=True, exist_ok=True)
    schrijf = lambda naam, d: (uit / naam).write_bytes((lambda c: c.compress(d) + c.flush())(zlib.compressobj(9, zlib.DEFLATED, -15)))
    code, lamp, deel, van, info = {k: [] for k in namen}, [], {}, 0, []
    for zone, z in zones.items():
        wie = M.zone(zone); p, n = M.plek[wie], M.normaal[wie]
        for k in namen:
            code[k].append(raster(z, p, n, M.zon(k)[wie])[z['waar']])
        if M.lampen.exists():
            heel, lampen = M.hemel[wie] @ LUM, np.load(M.lampen)['hemel'].astype(np.float32)[wie] @ LUM
            q, m, e = p, n, np.stack([heel, lampen], 1)
            if zone == 'buiten' and (map_ / 'extra' / 'grond.npz').exists():
                g = np.load(map_ / 'extra' / 'grond.npz')
                q, m = np.concatenate([p, g['plek']]), np.concatenate([n, g['normaal'].astype(np.float32)])
                e = np.concatenate([e, np.stack([g['hemel'].astype(np.float32) @ LUM, g['lampen'] @ LUM], 1)])
            r = raster(z, q, m, e)
            lamp.append(np.clip(r[:, 1] / np.maximum(r[:, 0], 1e-6), 0, 1)[z['waar']])
            deel[zone] = round(float(np.clip(lampen.sum() / heel.sum(), 0, 1)), 4)
        else:
            lamp.append(np.zeros(len(z['waar'])))
        info.append(dict(naam=zone, cel=z['cel'], laag=np.round(z['laag'], 4).tolist(), maat=z['maat'].tolist(), van=van, tot=van + len(z['waar']), blokken=z['blokken'].tolist()))
        van += len(z['waar'])
    code = {k: np.concatenate(v) for k, v in code.items()}
    schrijf('weer_vast.bin', np.concatenate([z['waar'] for z in zones.values()]).astype(np.uint32).tobytes() + np.round(np.sqrt(np.concatenate(lamp)) * 255).astype(np.uint8).tobytes() + inpak(code[nu] @ LUM).tobytes())
    for k in namen:
        schrijf(f'weer_{k}.bin', inpak(code[k]).tobytes())
    dak, hoek = dakkaart(vorm)
    schrijf('weer_dak.bin', dak.T.tobytes())                                # rijen langs x, zoals een textuur
    (uit / 'weer.json').write_text(json.dumps(dict(past_op=[], lampen=bollen(vorm), dak=dict(hoek=hoek.tolist(), cel=DAK, maat=list(dak.shape), stap=0.25), zon=vorm.v['zon'], vakken=van, zones=info, lampDeel=deel, standen=[dict(naam=k, richting=M.richting[k].tolist(), bestand=f'weer_{k}.bin') for k in namen])))
    print(f"{len(namen)} standen, {van} vakken, blokken {[len(z['blokken']) for z in info]}, lampen {deel}, {sum(f.stat().st_size for f in uit.glob('weer*')) / 1e6:.1f} MB")


def past(vorm_, delen):
    """Hoort het raster in <delen> bij het model daar? Dan komt de bouw van dat model in weer.json, en neemt delen_site.mjs het weer mee.
    Het raster is grof, dus fijnere ornamenten mogen (met een LET OP). Nieuwe of verdwenen muren niet, en een andere zon in de bak ook niet."""
    vorm, inhoud, w = Vorm(vorm_), json.loads((delen / 'inhoud.json').read_text()), json.loads((delen / 'weer.json').read_text())
    fout = []
    if not zelfde_zon(vorm.v['zon'], inhoud['zon']) or not set(vorm.groepen) <= set(inhoud['groepen']):
        fout.append(f'{vorm_} en {delen} zijn niet hetzelfde model')
    if not zelfde_zon(w.get('zon'), inhoud['zon']):
        fout.append('de zon in de bak is een andere dan die van het raster')
    waar = np.frombuffer(zlib.decompress((delen / 'weer_vast.bin').read_bytes(), -15)[:w['vakken'] * 4], np.uint32)
    nieuw, rng = maak_zones(vorm), np.random.default_rng(11)
    for z in w['zones']:
        z = dict(z, laag=np.array(z['laag']), maat=np.array(z['maat']))
        vol = np.zeros((*z['maat'], 6), bool); vol.reshape(-1)[waar[z['van']:z['tot']]] = True
        ruim = np.pad(vol, ((1, 1), (1, 1), (1, 1), (0, 0)))
        ruim = np.any([np.roll(ruim, (i, j, k), (0, 1, 2)) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)], 0)[1:-1, 1:-1, 1:-1].reshape(-1)      # zoals zoek() in weerlicht.js
        blok = np.zeros(z['maat'] // BLOK + 2, bool); blok[tuple(np.array(z['blokken']).T)] = True
        overal, vlak, mist = ruim.reshape(-1, 6).any(1), 0.0, 0.0
        for g in vorm.v['groepen']:                                         # per onderdeel: een nieuw gebouwtje valt in het geheel niet op
            if not g['ni'] or zone_van(g['naam']) != z['naam']:
                continue
            p, n, _, _ = vorm.plekken(g, 20_000, rng)
            q = np.floor((p - z['laag']) / z['cel'] - 0.5).astype(int)
            erin = ((q >= 0) & (q + 1 < z['maat'])).all(1)
            erin[erin] = blok[tuple((q[erin] // BLOK).T)]
            acht_ = list(acht(p[erin], z))
            mis = ((~erin).sum() + sum((gew * ~overal[c // 6]).sum() for c, gew in acht_)) / len(p)
            kant = sum((gew * (zes(n[erin]) * ~ruim[c[:, None] + np.arange(6)]).sum(1)).sum() for c, gew in acht_) / len(p)
            opp = vorm.vlak(g); vlak += opp; mist += kant * opp
            if mis > 0.02:
                fout.append(f"{g['naam']}: {mis * 100:.0f}% ligt waar het raster geen licht heeft")
            elif kant > 0.02:                                               # een nieuw ornament op een kale muur: de plek klopt, maar geen muur wees daar omlaag
                print(f"LET OP {g['naam']}: {kant * 100:.0f}% wijst een kant op waarvoor het raster daar geen licht heeft; die vlakken missen weerkaatst zonlicht")
        if mist > 0.01 * vlak:
            fout.append(f"{z['naam']}: {mist / vlak * 100:.1f}% van het oppervlak wijst een kant op waarvoor het raster geen licht heeft")
        nu = nieuw[z['naam']]                                               # andersom: raster waar geen model meer is
        plek = np.stack(np.unravel_index(np.flatnonzero(vol.any(3)), z['maat']), 1) * z['cel'] + z['laag']
        i = np.round((plek - nu['laag']) / nu['cel']).astype(int); er = ((i >= 0) & (i < nu['maat'])).all(1)
        raakt = np.zeros(nu['maat'].prod() * 6, bool); raakt[nu['waar']] = True
        er[er] = raakt.reshape(*nu['maat'], 6).any(3)[tuple(i[er].T)]
        print(f"{z['naam']}: {(~er).mean() * 100:.1f}% van de vakken raakt het model niet meer")
        if (~er).mean() > 0.05:
            fout.append(f"{z['naam']}: {(~er).mean() * 100:.0f}% van het raster hoort bij muren die er niet meer zijn")
    if fout:
        sys.exit('het raster past niet, bereken het opnieuw (weerproef/LEESMIJ.md):\n  ' + '\n  '.join(fout))
    w['past_op'] = sorted({*w.get('past_op', []), inhoud['gebouwd']})
    (delen / 'weer.json').write_text(json.dumps(w))
    print('past op de bouw van', inhoud['gebouwd'])


def zelfde_zon(a, b):
    alles = lambda z: np.array([*z['richting'], *z['kleur'], z['sterkte']])
    return bool(a and b) and np.allclose(alles(a), alles(b), rtol=1e-3, atol=1e-3)


def toets(map_, vorm_, wie):
    """Hoeveel stop scheelt het gemengde raster met de volledige berekening, met het hemellicht van de bak erbij?"""
    M, zones = Monsters(map_), maak_zones(Vorm(vorm_))
    bak = max(M.richting, key=lambda k: M.richting[k] @ np.array(json.loads((vorm_ / 'vorm.json').read_text())['zon']['richting']))
    vakken = {}
    def vak(zone, k):
        if (zone, k) not in vakken:
            q = M.zone(zone); q = q & HELFT; vakken[zone, k] = inpak(raster(zones[zone], M.plek[q], M.normaal[q], M.zon(k)[q]))
        return vakken[zone, k]
    HELFT = np.random.default_rng(1).random(len(M.plek)) < 0.5                # de ene helft vult het raster, de andere toetst
    for m in wie:
        namen = [k for k in M.richting if k != m and k not in wie]
        mix = [(namen[i], w) for i, w in mengsel(op_vlak(M.richting[m]), [op_vlak(M.richting[k]) for k in namen])]
        print(m, 'uit', ', '.join(f'{k} {w:.2f}' for k, w in mix))
        for zone, z in zones.items():
            q = M.zone(zone) & ~HELFT; echt, h, nu = M.zon(m)[q], M.hemel[q], M.zon(bak)[q]
            c = inpak(sum(uitpak(vak(zone, k)) * w for k, w in mix)); p, n = M.plek[q], M.normaal[q]
            grond = lees_uit(inpak(uitpak(vak(zone, bak)) @ LUM)[:, None], z, p, n)[:, 0]
            e = lees_uit(c, z, p, n) * np.clip((nu @ LUM + 1e-3) / (grond + 1e-3), 0.25, 4)[:, None]
            tot = (echt + h) @ LUM; s = np.abs(np.log2((e + h) @ LUM + 2e-3) - np.log2(tot + 2e-3)); zie = tot > 0.01; fel = tot > np.quantile(tot[zie], .9) / 8
            nietsdoen = np.abs(np.log2((nu + h) @ LUM + 2e-3) - np.log2(tot + 2e-3))
            print(f'   {zone:7} helft binnen {np.median(s[zie]):.2f}, lichte plekken 95% {np.quantile(s[fel], .95):.2f}, alles 95% {np.quantile(s[zie], .95):.2f} stop   (lichtkaart van nu laten staan: {np.quantile(nietsdoen[zie], .95):.2f})')


if __name__ == '__main__':
    doe, *w = sys.argv[1:]
    if doe == 'monster':
        monster(Path(w[0]), w[1])
    elif doe == 'lampen':
        lampen(Path(w[0]), w[1])
    elif doe == 'grond':
        grond(Path(w[0]), Path(w[1]), w[2])
    elif doe == 'pak':
        pak(Path(w[0]), Path(w[1]), w[2])
    elif doe == 'past':
        past(Path(w[0]), Path(w[1]))
    elif doe == 'toets':
        toets(Path(w[0]), Path(w[1]), w[2:])
