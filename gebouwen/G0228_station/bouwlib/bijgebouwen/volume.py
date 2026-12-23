"""Eenvoudig volume voor een bijgebouw, tot de getekende versie er is (D1, D2 en D3.1)."""
from ..geo import Stelsel, gevel, kroonlijst, nokkam, pinakel, speklagen, zadeldak_x, zadeldak_y
from ..station import ACHTER, LINKS, PLINT, RECHTS, VOOR, topgevel


def volume(B, v):
    """Eenvoudig bakstenen volume met zadeldak, voor de bijgebouwen: wanden met een rij vensters,
    op de kopse kanten een trapgevel. Omtrek en hoogten komen uit gebouw.toml."""
    x0, x1, y0, y1 = v["x0"], v["x1"], v["y0"], v["y1"]
    zg, zn = v["goot"], v["nok"]
    langs_x = v.get("nok_richting", "x") == "x"
    banden = [PLINT] + speklagen(1.3, zg - 0.7, stap=0.5)
    open_zijden = v.get("ramen", "VRAL")
    zr0, zr1 = 1.4, min(4.4, zg - 1.7)
    zijden = {"V": (Stelsel((x0, y0, 0), VOOR), x1 - x0), "R": (Stelsel((x1, y0, 0), RECHTS), y1 - y0),
              "A": (Stelsel((x1, y1, 0), ACHTER), x1 - x0), "L": (Stelsel((x0, y1, 0), LINKS), y1 - y0)}
    for code, (st, lengte) in zijden.items():
        kop = (code in "RL") if langs_x else (code in "VA")
        n = max(1, round(lengte / 3.4))
        ops = []
        if code in open_zijden:
            ops = [dict(u=(k + 0.5) * lengte / n, b=1.5, z0=zr0, z1=zr1, boog=0.45, glas="glas", delen=2, kalf=[zr1 - 0.9]) for k in range(n)]
        gevel(B, st, "baksteen", 0, lengte, 0, zg, ops, banden)
        if kop:
            raam = dict(u=lengte / 2, b=1.1, z0=zg + 0.8, z1=zg + (zn - zg) * 0.5, boog=0.3, glas="glas", delen=2, blok=False)
            topgevel(B, st, lengte / 2, lengte, zg, zn + 0.5, raam if code in open_zijden else None,
                     speklagen(zg + 0.3, zn, stap=0.5), top_breedte=0.8, trappen=v.get("trapgevels", False), trap_h=0.7)
            if B.detail >= 1 and v.get("trapgevels"):
                o = st.p(lengte / 2, 0, -0.15)
                pinakel(B, o.x, o.y, zn + 0.5, 0.45, 1.3)
        else:
            kroonlijst(B, st, 0, lengte, zg, hoogte=0.6)
    if langs_x:
        zadeldak_x(B, "lei", x0 + 0.05, x1 - 0.05, y0 - 0.25, y1 + 0.25, zg, zn)
        nokkam(B, (x0 + 0.3, (y0 + y1) / 2, zn), (x1 - 0.3, (y0 + y1) / 2, zn), h=0.3)
    else:
        zadeldak_y(B, "lei", x0 - 0.25, x1 + 0.25, y0 + 0.05, y1 - 0.05, zg, zn)
        nokkam(B, ((x0 + x1) / 2, y0 + 0.3, zn), ((x0 + x1) / 2, y1 - 0.3, zn), h=0.3)
