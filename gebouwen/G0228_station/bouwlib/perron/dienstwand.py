"""De wandvoeten en de dag onder de eilandzijde van de bagagegang (3217, 3219, 3220 L–L)."""
import math

AFRONDING = 0.006  # C, kleine gebroken kant op de bestaande versnijding. Nul geeft een scherpe hoek.


def voetstuk(K, a, b, z, boven, breed, rond, kop0, kop1):
    """Profiel dwars op de muur. Laat de rug en de onderzijde vrij van dubbele vlakken."""
    profiel = [(0, z), (breed, z)]
    if rond:
        for i in range(5):
            hoek = i * math.pi / 8
            profiel.append((breed - rond + rond * math.cos(hoek), boven - rond + rond * math.sin(hoek)))
    else:
        profiel.append((breed, boven))
    profiel.append((0, boven))
    K.gedraaid(0).plaat(profiel, a, b, "baksteen", rand=lambda p, q: max(p[1], q[1]) > z and max(p[0], q[0]) > 0,
                       voor=kop1, achter=kop0)


def bouw(t, W, x0, x1, y0, licht, g0, g1):
    d = t.d
    spoor = d["plafond"]["spoor"]
    smal, einde, h = spoor["bagage_tot_x_m"], spoor["y_m"][1], spoor["onder_m"]
    vloer, grens = d["vloer"]["bagage_h_m"], d["vloer"]["tunnel_m"][-1][0]
    rb, rh = d["plafond"]["bagage"]["rand_m"]
    N = t.kader("y", smal, -1)
    # De steen van de gespiegelde perronmuur begint bij 'einde'. De vloer reikt nog 80 mm verder.
    if grens > einde:
        for K in (W, N):
            K.vlak([(einde, vloer, 0), (grens, vloer, 0), (grens, h, 0), (einde, h, 0)], "baksteen")
    r = AFRONDING if t.fijn else 0
    # Bij de dag eindigen de opstanden vlak tegen de wangen van de vier afstappen.
    voetstuk(W, y0, g0, vloer, rh, rb, r, False, False)
    voetstuk(W, g1, einde, vloer, rh, rb, r, False, True)
    voetstuk(t.kader("y", x1, -1), y0, licht, vloer, rh, rb, r, False, False)
    voetstuk(N, licht, einde, vloer, rh, rb, r, True, True)
