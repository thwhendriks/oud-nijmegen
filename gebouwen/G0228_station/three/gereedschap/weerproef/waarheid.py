"""Zet de volledige berekening van een zonnestand klaar als lichtkaart voor de proef, om naast een kandidaat te leggen.

  python waarheid.py <map z_...> <uit> <hemelDeel r,g,b> <zonKleur r,g,b>      (de getallen staan in de uitvoer van meet.mjs)
"""
import json, sys
from pathlib import Path
import numpy as np

van, uit = Path(sys.argv[1]), Path(sys.argv[2])
deel, kleur = (np.array([float(x) for x in a.split(',')], np.float32) for a in sys.argv[3:5])
v = json.loads((van / 'vorm.json').read_text())
straal = np.array(v['zon']['kleur'], np.float32) * v['zon']['sterkte']
uit.mkdir(exist_ok=True)
lijst = []
for g in v['groepen']:
    f = van / f"licht_{g['naam']}.bin"
    if g['soort'] != 'lm' or not f.exists():
        continue
    d = np.fromfile(f, np.float16).reshape(g['px'], g['px'], 8).astype(np.float32)
    e, vol = d[..., :3] * deel + d[..., 4:7] * kleur / straal, d[..., 3] > 0.99
    for _ in range(6):                      # een rand om elk eiland, anders zie je naden
        s, n = np.zeros_like(e), np.zeros(vol.shape, np.float32)
        for as_ in (0, 1):
            for r in (-1, 1):
                s += np.roll(e * vol[..., None], r, as_); n += np.roll(vol, r, as_)
        nieuw = ~vol & (n > 0); e[nieuw] = s[nieuw] / n[nieuw][:, None]; vol |= nieuw
    np.concatenate([e, np.ones_like(e[..., :1])], 2).astype(np.float16).tofile(uit / f"waar_{g['naam']}.bin")
    lijst.append([g['naam'], g['px']])
(uit / 'waar.json').write_text(json.dumps(lijst))
print(lijst)
