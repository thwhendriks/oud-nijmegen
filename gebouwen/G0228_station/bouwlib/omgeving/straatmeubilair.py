"""E5. Kiosk en verlichting."""
import math
from mathutils import Vector
from ..geo import Stelsel, gevel
from .tramhuisje import plaats_bij_spoor


def lantaarn(B, x, y, h=13.2, h_lamp=10.9, armen=3):
    """Hoge lichte lichtmast met drie gebogen armen en bollen, zoals op GN8177 op het eiland."""
    B.paal("gietijzer", x, y, 0, 2.2, 0.32, 10, r1=0.24)
    B.paal("gietijzer", x, y, 2.2, 2.6, 0.24, 10, r1=0.13)
    B.paal("paal_wit", x, y, 2.6, h, 0.13, 8, r1=0.07)
    B.ring("gietijzer", x, y, 0.16, h, 0.16, h + 0.2, 8)
    B.ring("gietijzer", x, y, 0.16, h + 0.2, 0.0, h + 0.38, 8)
    for k in range(armen):
        a = 2 * math.pi * k / armen + 0.25
        c, s = math.cos(a), math.sin(a)
        # gebogen arm: vanaf de mast omhoog en naar buiten, de lamp hangt aan het eind
        pts = [(0.0, h_lamp - 1.6), (0.5, h_lamp - 0.6), (0.8, h_lamp + 0.55), (1.1, h_lamp + 0.75), (1.35, h_lamp + 0.55)]
        for (r0, z0), (r1, z1) in zip(pts[:-1], pts[1:]):
            B.staaf("gietijzer", (x + r0 * c, y + r0 * s, z0), (x + r1 * c, y + r1 * s, z1), 0.028)
        B.staaf("gietijzer", (x, y, h_lamp + 1.5), (x + 0.8 * c, y + 0.8 * s, h_lamp + 0.55), 0.018)
        ex, ey = x + 1.35 * c, y + 1.35 * s
        B.staaf("gietijzer", (ex, ey, h_lamp + 0.55), (ex, ey, h_lamp + 0.25), 0.02)
        B.ring("gietijzer", ex, ey, 0.05, h_lamp + 0.25, 0.2, h_lamp + 0.12, 8)
        B.ring("lamp", ex, ey, 0.2, h_lamp + 0.12, 0.17, h_lamp - 0.12, 8)
        B.ring("lamp", ex, ey, 0.17, h_lamp - 0.12, 0.0, h_lamp - 0.3, 8)


def kiosk(B, cx, cy, b=2.0, h=3.1):
    """Kleine kiosk met klok in een gebogen bekroning, naast het tramhuisje (GN8177, F93148)."""
    s = b / 2
    for (o, n) in (((cx - s, cy - s, 0), (0, -1, 0)), ((cx + s, cy - s, 0), (1, 0, 0)), ((cx + s, cy + s, 0), (0, 1, 0)), ((cx - s, cy + s, 0), (-1, 0, 0))):
        st = Stelsel(o, n)
        ops = [dict(u=b / 2, b=b - 0.5, z0=1.0, z1=h - 0.6, glas="glas", delen=2, sier=False, kozijn="houtwerk", diepte=0.06, kalf=[h - 1.1])]
        gevel(B, st, "houtwerk", 0, b, 0, h, ops, [], diepte=0.06)
    B.doos("houtwerk", cx - s - 0.15, cy - s - 0.15, h, cx + s + 0.15, cy + s + 0.15, h + 0.12)
    # gebogen bekroning met klok, naar de straat gekeerd
    st = Stelsel((cx, cy - s - 0.05, 0), (0, -1, 0))
    seg = 12
    boogp = [st.p(0.75 * math.cos(math.pi * k / seg), h + 0.12 + 0.85 * math.sin(math.pi * k / seg), 0.0) for k in range(seg + 1)]
    B.vlak("houtwerk", boogp)
    B.vlak("houtwerk", [p + Vector((0, 0.5, 0)) for p in boogp[::-1]])
    for i in range(seg):
        B.vlak("zink", [boogp[i], boogp[i + 1], boogp[i + 1] + Vector((0, 0.5, 0)), boogp[i] + Vector((0, 0.5, 0))][::-1])
    B.vlak("wijzerplaat_wit", [st.p(0.3 * math.cos(2 * math.pi * k / 16), h + 0.5 + 0.3 * math.sin(2 * math.pi * k / 16), 0.02) for k in range(16)])
    B.vlak("gietijzer", [st.p(-0.012, h + 0.5, 0.03), st.p(0.012, h + 0.5, 0.03), st.p(0.012, h + 0.74, 0.03), st.p(-0.012, h + 0.74, 0.03)])
    B.vlak("gietijzer", [st.p(0, h + 0.488, 0.03), st.p(0.17, h + 0.56, 0.03), st.p(0.17, h + 0.584, 0.03), st.p(0, h + 0.512, 0.03)])


def bouw_straatmeubilair(B, o):
    if "kiosk" in o:
        k = o["kiosk"]
        begin = B.merk()
        kiosk(B, 0, 0, k["breedte_m"], k["hoogte_m"])
        plaats_bij_spoor(B, begin, k)
    for l in o["lantaarns"]:
        lantaarn(B, *l)
