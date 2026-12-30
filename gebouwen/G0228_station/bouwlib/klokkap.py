"""B1-11. Eerste vak onder het dwarsdak aan de pleinzijde.
Gordingen volgens HUA 959-3204. Verbindingen en afwerking zijn proefmaten.
Geen doorgang bij de klok en geen vloer op het gewelf.
"""
from math import hypot, sin, cos, pi

HOUT = "kaal_hout"
IJZER = "gietijzer"
ASSEN = (1.01, 2.00, 3.12, 4.24)


def maat(dak, yv):
    r = dak.r
    xk, zk = r["dwarsdak_knik_m"]
    nok = r["hoogte_dwarsnok_m"]
    xg, zg = r["dwarsdak_half_m"], r["dwarsdak_goot_m"]
    eerste = min(y-a["dakje_m"]/2 for a in r["dwarsdakkapellen"] for y in a["y_m"])
    y1 = dak.y0+min(eerste-.06, dak.voor(dak.dwars_[1][0])-.05)
    return dak.y0+yv, y1, xk, nok, (nok-zk)/xk, (zk-zg)/(xg-xk)


def bouw(B, dak, yv):
    y0, y1, knik, nok, helling, voet = maat(dak, yv)
    fijn = B.detail == 2 and not getattr(B, "web", False) and B.rijk
    breed = dak.wand-.10
    if y1-y0 < 2 or not ASSEN[-1]+.10 < knik < breed:
        raise ValueError("Controleer het eerste kapvak en de eerste dakkapel")
    hart = dak.xm
    def z(x, d=0):
        return nok-helling*min(knik, abs(x))-voet*max(0, abs(x)-knik)-d

    def balk(pad, a=y0, b=y1, mat=HOUT):
        # Profiel in de doorsnede. Een enkel vlak per zijde, met de kopse kanten apart.
        if sum(x*h-u*t for (x,t),(u,h) in zip(pad,pad[1:]+pad[:1])) < 0:
            pad = pad[::-1]
        q, r = [[(hart+x,y,h) for x,h in pad] for y in (a,b)]
        B.vlak(mat, q)
        B.vlak(mat, r[::-1])
        for i in range(len(pad)):
            B.vlak(mat, [q[i-1],r[i-1],r[i],q[i]])

    # De nokgording sluit met beide schuine kanten tegen het stel sporen.
    dek, spoor, gording, spant = .064, .254, .535, .85
    balk([(-.085,z(.085,spoor)),(0,z(0,spoor)),(.085,z(.085,spoor)),
          (.085,z(.085,gording)),(-.085,z(.085,gording))])
    for s in (-1, 1):
        for x in ASSEN:
            # De getekende hartmaat is de horizontale projectie van het schuine profiel.
            l, r = x-.069, x+.069
            balk([(s*l,z(l,spoor-.001)),(s*r,z(r,spoor-.001)), (s*r,z(r,gording)),
                  (s*l,z(l,gording))])
        # Tussen dakbeschot en gordingen. De stukken sluiten in verstek op de knik en nok.
        deel = (y1-y0-.26)/4
        for i in range(5):
            y = y0+.13+i*deel
            for l,r in ((0.,knik),(knik,breed)):
                balk([(s*l,z(l,dek-.001)),(s*r,z(r,dek-.001)),(s*r,z(r,spoor)),
                      (s*l,z(l,spoor))], y-.042, y+.042)
        # Achterste schuinbeen rust op een korte console van de zijmuur.
        y = y1-.13
        teen = knik-.12
        h = z(teen,spant)
        balk([(0,z(0,gording-.001)),(s*teen,z(teen,gording-.001)),(s*teen,h),
              (0,z(0,spant))], y-.083, y+.083)
        onder = h-.205
        balk([(s*(teen-.14),h),(s*(breed-.15),h),(s*(breed-.15),onder),
              (s*(teen-.113),onder),(s*(teen-.14),onder+.027)], y-.102,y+.102)
        # Driehoekige vulklos tussen het schuine been en de vlakke oplegging.
        balk([(s*(teen-.14),h),(s*teen,h),(s*(teen-.14),z(teen-.14,spant))],
             y-.082,y+.082)
        # Gesloten onderzijde. De velling van elke plank wijst naar de leien.
        for begin,eind in ((0.,knik),(knik,breed)):
            n = round(hypot(eind-begin, z(begin)-z(eind))/.185) if fijn else 1
            for i in range(n):
                u = begin+(eind-begin)*i/n
                v = begin+(eind-begin)*(i+1)/n
                rand = [(u,dek),(v,dek)]
                if fijn:
                    rand = [(u,dek-.004),(u+.002,dek),(v-.002,dek),(v,dek-.004)]
                for (a,d),(b,e) in zip(rand,rand[1:]):
                    B.vlak(HOUT,[(hart+s*a,y0,z(a,d)),(hart+s*a,y1,z(a,d)),
                                 (hart+s*b,y1,z(b,e)),(hart+s*b,y0,z(b,e))][::s])
    # Dubbele hanenbalk om het schuinbeen. Koppelbout en sluitringen aan weerszijden.
    y = y1-.13
    x = 1.65
    h = z(x, (gording+spant)/2)
    for k in (-1,1):
        a,b = sorted((y+k*.083, y+k*.128))
        B.doos(HOUT,hart-x-.13,a,h-.092,hart+x+.13,b,h+.092)
        if fijn:
            for s in (-1,1):
                def bout(r, maat, stap):
                    for i in range(stap):
                        t,u = 2*pi*i/stap, 2*pi*(i+1)/stap
                        def punt(a,l,d):
                            return (hart+s*x+l*cos(a), y+k*d, h+l*sin(a))
                        B.vlak(IJZER,[punt(t,r,maat[0]),punt(t,r,maat[1]),
                                       punt(u,r,maat[1]),punt(u,r,maat[0])][::k])
                        B.vlak(IJZER,[(hart+s*x,y+k*maat[1],h),punt(u,r,maat[1]),
                                       punt(t,r,maat[1])][::k])
                bout(.033,(.128,.134),16)
                bout(.021,(.134,.15),6)
