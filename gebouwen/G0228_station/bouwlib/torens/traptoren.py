"""Traptoren naast de middenbouw (A4): schacht en klokverdieping, met de spits uit spits.py.

Dossier: boom/A_buitenkant/A4_traptoren/. Sleutels: [traptoren] in gebouw.toml.
"""
import math
from .spits import spits, bekroning, dakkapelletjes


def traptoren(B, cx, cy, r, z_kraag, z_goot, z_spits, z_top, seg=16, mat="baksteen", steen="natuursteen", dak="lei_spits",
              r_boven=None, band_stap=0.56, a0=0.0, a1=2 * math.pi):
    rb = r_boven or r + 0.2
    schacht(B, cx, cy, r, rb, z_kraag, z_goot, seg, mat, steen, band_stap, a0, a1)
    profiel = spits(B, "traptoren", cx, cy, rb, z_goot, z_spits, dak)
    if B.detail >= 2:
        bekroning(B, "traptoren", cx, cy, profiel, z_goot, z_spits, z_top)
        dakkapelletjes(B, cx, cy, profiel, z_goot)


def schacht(B, cx, cy, r, rb, z_kraag, z_goot, seg, mat, steen, band_stap, a0, a1):
    """Ronde schacht met uitkragende bovenbouw, speklagen, tandlijst en spleetramen."""
    B.ring(mat, cx, cy, r, 0, r, z_kraag - 0.5, seg, a0, a1)
    B.ring(steen, cx, cy, r, z_kraag - 0.5, rb, z_kraag, seg, a0, a1)
    B.ring(mat, cx, cy, rb, z_kraag, rb, z_goot, seg)
    # gootlijst: blijft onder de voet van de spits, die op 959-3205 maar 0,155 m oversteekt
    B.ring(steen, cx, cy, rb, z_goot - 0.25, rb + 0.12, z_goot, seg)
    if B.detail >= 1:
        z = 1.2
        while z < z_kraag - 0.7:
            B.ring(steen, cx, cy, r + 0.025, z, r + 0.025, z + 0.14, seg, a0, a1)
            z += band_stap
        z = z_kraag + 0.25
        while z < z_goot - 0.4:
            B.ring(steen, cx, cy, rb + 0.025, z, rb + 0.025, z + 0.14, seg)
            z += band_stap
    if B.detail >= 2:
        # tandlijst onder de uitkraging
        n = seg * 2
        for k in range(n):
            if k % 2:
                continue
            b0 = 2 * math.pi * k / n
            b1 = 2 * math.pi * (k + 1) / n
            if not (a0 - 1e-6 <= b0 <= a1 + 1e-6):
                continue
            rr = r + 0.1
            pts0 = [(cx + rr * math.cos(b0), cy + rr * math.sin(b0)), (cx + rr * math.cos(b1), cy + rr * math.sin(b1))]
            B.vlak(steen, [(*pts0[0], z_kraag - 1.0), (*pts0[1], z_kraag - 1.0), (*pts0[1], z_kraag - 0.5), (*pts0[0], z_kraag - 0.5)])
        # spleetramen
        for (zv, hv) in ((z_kraag * 0.38, 1.1), (z_kraag * 0.68, 1.1), (z_kraag + (z_goot - z_kraag) * 0.35, 1.0)):
            # niet boven de gootlijst: daar staat de ingezwenkte voet van de spits, die het raam niet bedekt
            hv = min(hv, z_goot - 0.25 - zv)
            if hv < 0.05:
                continue
            for ang in (-math.pi / 2 - 0.5, -math.pi / 2 + 0.6):
                rr = (rb if zv > z_kraag else r) + 0.03
                w = 0.14 / rr
                B.vlak("glas", [(cx + rr * math.cos(ang - w), cy + rr * math.sin(ang - w), zv), (cx + rr * math.cos(ang + w), cy + rr * math.sin(ang + w), zv),
                                (cx + rr * math.cos(ang + w), cy + rr * math.sin(ang + w), zv + hv), (cx + rr * math.cos(ang - w), cy + rr * math.sin(ang - w), zv + hv)])
