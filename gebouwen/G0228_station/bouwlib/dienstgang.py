"""B7-02, gang langs de garderobe. Zie interieur.toml en B7-02/v1/Verslag.md.

Deur, glas, doek en aansluitende muren hebben elk één eigenaar. Het eerste
deurblad komt in de bestaande kopwand, de vitrage uit kamers.kamers. B7-01
en B7-03 leveren de lange muur, B8-07 de kop met deur aan het andere eind.
"""
from pathlib import Path
import tomllib

from . import garderobe as hout
from .geo import Stelsel, houtrichting


def uitsparing(m):
    """Houd ook de plint en speklagen uit de negge van de gang."""
    with Path(__file__).resolve().parents[1].joinpath("interieur.toml").open("rb") as f:
        d = tomllib.load(f)["dienstgang"]
    if not d["aan"]:
        return []
    a, b = d["y_m"]
    return [dict(u=(a+b)/2-m["y_voorgevel_m"], b=b-a, z0=m["hoogte_vloer_m"],
                 z1=d["balklaag_m"][0], soort="gat")]


def venster(vleugel, typen, d):
    """Zelfde oorspronkelijke maten als vensters._ramen, ook zonder actieve schil."""
    x = vleugel["assen_m"][0]
    if abs(x-d["raamas_m"]) > .001 or vleugel["as_soort"][0] != "raam" or vleugel.get("peil_m", 0):
        raise ValueError("Controleer het eerste raam in de rechtervleugel voor B7-02")
    soort = vleugel["vensters"]["begane_grond"]
    t = typen[soort] if isinstance(soort, str) else soort
    y = vleugel["y_voorgevel_m"] + vleugel["voorgevel"]["veld_m"] + t["glas_diep_m"]
    return x, y, t


def kozijn(p):
    kop = p.data["kopwanden"]
    m = kop["deuren"]
    y, breedte, vorm = m["noord"][0]
    if vorm != "timpaan":
        raise ValueError("B7-02 verwacht het eerste rechte kozijn in de noordwand")
    half = breedte/2-m["kozijn_m"]
    return (p.h-kop["vlak_m"]+m["diepte_m"][1], y-half, y+half,
            p.z+m["hoogte_m"][0]-m["kozijn_m"])


def binnen(p, x, y, z):
    d = p.data["dienstgang"]
    a, b = d["y_m"]
    eps = 2.e-5
    if x < p.m["x_rechts_m"]-eps:
        voor, l, r, dek = kozijn(p)
        return x >= voor-eps and l-eps <= y <= r+eps and p.z-eps <= z <= dek+eps
    if y < a-eps:
        as_, glas, t = p.gangraam
        laag, hoog = t["raam_m"]
        return (y >= glas-eps and abs(x-as_) <= t["kozijn_m"]+eps
                and laag-.06-eps <= z <= hoog+eps)
    return (x <= d["einde_m"]+eps and y <= b+eps and
            p.z-.08-eps <= z <= d["balklaag_m"][1]+eps)


def _hal(B, p, x, a, b, top):
    z = p.z
    voor, l, r, dek = kozijn(p)
    dorpel = voor+.020
    west = Stelsel((x,0,0), (1,0,0))
    for u, v, laag in ((a,l,z), (r,b,z), (l,r,dek)):
        B.vlak("kalk", [west.p(u,laag), west.p(v,laag), west.p(v,top), west.p(u,top)])
    # Kopstuk en beide dagkanten sluiten op het achtervlak van het bestaande
    # kozijn. De stenen drempel komt uit kopdeur en loopt 20 mm verder door.
    B.vlak(hout.EIK, [(voor,l,dek), (voor,r,dek), (x,r,dek), (x,l,dek)])
    for y, teken in ((l,1), (r,-1)):
        rand = [(voor,y,z+.015), (voor,y,dek), (x,y,dek), (x,y,z),
                (dorpel,y,z), (dorpel,y,z+.015)]
        # Twee vierhoeken voor de sprong van de steen in de dagkant.
        B.vlak(hout.EIK, [rand[0],rand[1],rand[2],(x,y,z+.015)][::teken])
        B.vlak(hout.DONKER, [rand[4],rand[5],(x,y,z+.015),rand[3]][::teken])
    B.vlak("planken_1", [(dorpel,l,z), (x,l,z), (x,r,z), (dorpel,r,z)])
    for u, v in ((l-.088,l), (r,r+.088)):
        B.sdoos(west,hout.EIK,u,v,z,dek,0,.030)
        B.sdoos(west,"lijst",u+.010,v-.010,z+.157,dek,.030,.039)
        B.sdoos(west,hout.DONKER,u,v,z,z+.157,.030,.048)
    B.sdoos(west,hout.EIK,l-.088,r+.088,dek,dek+.088,0,.030)
    B.sdoos(west,"lijst",l-.110,r+.110,dek+.088,dek+.113,0,.056)
    hout._wandhout(B,west,a+.045,l-.088,z)
    hout._wandhout(B,west,r+.088,b-.045,z)


def _plein(B, p, x, e, y, top):
    as_, glas, t = p.gangraam
    koz, vrij, stijl = t["kozijn_m"], t["glas_m"], t["stijl_m"]/2
    l, r = as_-koz, as_+koz
    z = p.z
    voet, kop = t["raam_m"]
    (a,b), (c,d) = t["ruiten_m"]
    st = Stelsel((0,y,0), (0,1,0))
    # Geen opening naar de toren. De getekende uitsparing van 1892 valt
    # op een andere as dan de smalle strepen op de revisie van 1935.
    for u,v,laag,hoog in ((x,l,z,top),(r,e,z,top),(l,r,z,voet),(l,r,kop,top)):
        B.vlak("kalk", [st.p(-v,laag), st.p(-u,laag), st.p(-u,hoog), st.p(-v,hoog)])
    # De dagkant loopt door tot de binnenzijde van het bestaande timmerwerk.
    # Onder de terugliggende glaslat blijft ten minste 6 mm voor de eerste plooi vrij.
    for u, teken in ((l,1),(r,-1)):
        B.vlak(hout.EIK, [(u,glas,voet),(u,y,voet),(u,y,kop),(u,glas,kop)][::teken])
    B.vlak(hout.EIK, [(l,glas,kop),(l,y,kop),(r,y,kop),(r,glas,kop)])
    # Alleen de rug van het raam. De buitenschil levert al het glas.
    fijn = B.rijk and B.detail > 1
    rug = Stelsel((as_,glas,0), (0,1,0))
    for u,v,laag,hoog in ((-koz,-vrij,voet,kop), (vrij,koz,voet,kop), (-vrij,vrij,voet,a),
                          (-vrij,vrij,b,c), (-vrij,vrij,d,kop), (-stijl,stijl,a,b), (-stijl,stijl,c,d)):
        B.sdoos(rug,hout.LICHT,u,v,laag,hoog,0,.010)
    if fijn:
        for u,v in ((-vrij,-stijl),(stijl,vrij)):
            for laag,hoog in ((a,b),(c,d)):
                hout._lijst(B,rug,u-.012,v+.012,laag-.012,hoog+.012,hout.LICHT,
                            [(0,.010),(.004,.015),(.009,.015),(.012,.010)])
    # Massieve vensterbank met uitstekende neus, schort en blokken onder de stijlen.
    B.doos(hout.EIK,l,glas,voet-.043,r,y,voet)
    B.doos(hout.EIK,l-.112,y,voet-.043,r+.112,y+.069,voet)
    B.doos(hout.LICHT,l-.112,y+.069,voet-.034,r+.112,y+.079,voet-.006)
    B.doos("lijst",l-.093,y,voet-.124,r+.093,y+.038,voet-.043)
    for u,v in ((l-.078,l), (r,r+.078)):
        B.sdoos(st,hout.EIK,-v,-u,voet,kop,0,.024)
        B.sdoos(st,hout.LICHT,-v+.009,-u-.009,voet,kop,.024,.030)
    B.sdoos(st,hout.EIK,-r-.078,-l+.078,kop,kop+.078,0,.024)
    B.sdoos(st,"lijst",-r-.103,-l+.103,kop+.078,kop+.102,0,.053)
    hout._wandhout(B,st,-l+.112,-x,z)
    hout._wandhout(B,st,-e+.045,-r-.112,z)
    B.sdoos(st,hout.DONKER,-r-.112,-l+.112,z,z+.136,0,.032)
    B.sdoos(st,hout.EIK,-r-.112,-l+.112,z+.136,z+.157,0,.037)
    B.sdoos(st,"wandverf",-r-.112,-l+.112,z+.157,voet-.124,0,.016)
    if fijn:
        hout._lijst(B,st,-r+.008,-l-.008,z+.174,voet-.141,hout.EIK,
                    [(0,.016),(.006,.026),(.029,.026),(.041,.016)])


def kamer(B, p):
    d = p.data["dienstgang"]
    if not d["aan"]:
        return
    x, e = p.m["x_rechts_m"], d["einde_m"]
    a, b = d["y_m"]
    laag, top = d["balklaag_m"]
    if abs(b-p.data["garderobe"]["gangwand_m"]) > .0001:
        raise ValueError("B7-02 moet op de lange wand van B7-01 aansluiten")
    vorige = B.v
    B.kies("dienstgang")
    hout._vloer(B,x,e,a,b,p.z)
    B.doos("kalk",x,a,laag,e,b,top)
    _hal(B,p,x,a,b,laag)
    _plein(B,p,x,e,a,laag)
    # Hier alleen de betimmering vóór de gangwand. Houd de dag naar de chef vrij.
    hout._wandhout(B,Stelsel((0,b,0),(0,-1,0)),x,e-.045,p.z)
    vorige_rand = None
    for i, h in ((0,.18),(.033,.18),(.033,.142),(.060,.126),(.093,.045),(.134,.032),(.134,0)):
        rand = [(x+i,a+i,laag-h),(e-i,a+i,laag-h),(e-i,b-i,laag-h),(x+i,b-i,laag-h)]
        if vorige_rand:
            for j in range(4):
                B.vlak("kalk", [vorige_rand[j], vorige_rand[j-1], rand[j-1], rand[j]])
        vorige_rand = rand
    B.v[:] = houtrichting(B.v)
    B.v = vorige
