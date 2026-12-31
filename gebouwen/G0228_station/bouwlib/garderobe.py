"""B7-01. Tweede deur van de hal en kamer in de noordvleugel van Nijmegen.

N3 (4.RGD 983.3, november 1935) voor het grondplan. Eén dicht blad op de
bestaande dorpel. Het plan van 1892 (HUA 959-3203) suggereert vakken en
schuine hoeken. Hun uitvoering en gebruik in de jaren dertig zijn onzeker.
Alle losse inrichting kan in interieur.toml vervallen. Geen opening in de kap.
"""
from pathlib import Path
import tomllib

from .geo import Stelsel, houtrichting

EIK = "eiken_bureau"
LICHT = "eiken_licht"
DONKER = "eiken_donker"
BESLAG = "beslag"
PLEISTER = "kalk"


def uitsparing(m):
    """Alleen het binnenvlak van de garderobe. Het gat in de schil krijgt
    zijn eigen afgewerkte kopwand met negge in kamer(). Zo stoppen ook de
    uitstekende gevelplint, waterslag en speklagen buiten de kamer.
    """
    with Path(__file__).resolve().parents[1].joinpath("interieur.toml").open("rb") as f:
        g = tomllib.load(f)["garderobe"]
    if not g["aan"]:
        return []
    a, b = g["y_m"]
    return [dict(u=(a+b)/2-m["y_voorgevel_m"], b=b-a, z0=m["hoogte_vloer_m"],
                 z1=g["balklaag_m"][0], soort="gat")]


def _kozijn(p):
    kop = p.data["kopwanden"]
    m = kop["deuren"]
    y, b, vorm = m["noord"][1]
    if vorm != "timpaan":
        raise ValueError("B7-01 verwacht het tweede rechte kozijn in de noordwand")
    half = b/2-m["kozijn_m"]
    voorkant = p.h-kop["vlak_m"]+m["diepte_m"][1]
    return voorkant, y-half, y+half, p.z+m["hoogte_m"][0]-m["kozijn_m"]


def binnen(p, x, y, z):
    """Pasproef voor alleen de eigen kamer, inclusief het korte stuk in de negge."""
    g = p.data["garderobe"]
    eps = 2.e-5
    west = p.m["x_rechts_m"]
    if x < west-eps:
        blad, l, r, dek = _kozijn(p)
        return blad-eps <= x and l-eps <= y <= r+eps and p.z-eps <= z <= dek+eps
    return (x <= g["achterwand_m"]+.12+eps and g["gangwand_m"]-eps <= y <= g["y_m"][1]+.16+eps
            and p.z-.08-eps <= z <= g["balklaag_m"][1]+eps)


def _lijst(B, st, a, b, z0, z1, mat, profiel):
    """Geprofileerd kader rond een paneel. Profiel van de buitenkant naar het veld."""
    oud = None
    for i, d in profiel:
        kring = [st.p(u, z, d) for u, z in
                 ((a+i,z0+i), (b-i,z0+i), (b-i,z1-i), (a+i,z1-i))]
        if oud:
            for j in range(4):
                B.vlak(mat, [oud[j-1], oud[j], kring[j], kring[j-1]])
        oud = kring
    return oud


def _buis(B, mat, pad, r, n):
    for a, b in zip(pad, pad[1:]):
        B.staaf(mat, a, b, r, n)


def deur(B, st, z, a, b, dek, m):
    """Gesloten eiken paneeldeur in het bestaande kozijn, twee bewerkte zijden.

    De voorzijde volgt kopdeur. De zichtbare kopse kant, sponning,
    kamerzijde, paumelles en kruk aan die zijde zijn reconstructie C.
    """
    fijn = B.rijk and B.detail > 1
    stijl, midden = m["stijl_m"]
    d = -m["diepte_m"][1]
    rug, voet, boven = d-.045, z+.019, dek-.002
    hart = (a+b)/2
    l, r = a+.0025, b-.0025
    velden = [(l+stijl, hart-midden/2), (hart+midden/2, r-stijl)]
    regels = [(max(voet,z+i), min(boven,z+j)) for i, j in m["regels_m"]]
    for u, v in ((l, l+stijl), (hart-midden/2, hart+midden/2), (r-stijl, r)):
        B.sdoos(st, EIK, u, v, voet, boven, rug, d, rug=True)
    for u, v in velden:
        for i, j in regels:
            B.sdoos(st, EIK, u, v, i, j, rug+.001, d-.001, rug=True)
        for (_, h), (k, _) in zip(regels, regels[1:]):
            # Rondom gevat paneel, beide gezichten met een versteklijst.
            for s, vlak in ((1, d), (-1, rug)):
                profiel = [(0, vlak), (.008, vlak-s*.009), (.018, vlak-s*.017)]
                if fijn:
                    profiel = [(0, vlak), (.005, vlak+s*.002), (.009, vlak-s*.002),
                               (.015, vlak-s*.015), (.023, vlak-s*.018), (.031, vlak-s*.014)]
                if s < 0:
                    # De terugliggende lijst aan de kamerzijde heeft de omgekeerde normaal.
                    merk = B.merk()
                rand = _lijst(B, st, u, v, h, k, EIK, profiel)
                B.vlak(EIK, rand)
                if s < 0:
                    for _, pts in B.v[merk:]:
                        pts.reverse()
    # De aanslag sluit de kier boven en langs het blad, met 4 mm vrij boven de steen.
    for u, v in ((a, a+.012), (b-.012, b)):
        B.sdoos(st, EIK, u, v, voet-.004, dek-.012, d, d+.012, rug=True)
    B.sdoos(st, EIK, a, b, dek-.012, dek, d, d+.012, rug=True)
    u, h = b-stijl/2, z+m["kruk_m"]
    n = 12 if fijn else 5
    for s, vlak in ((1, d), (-1, rug)):
        B.sdoos(st, BESLAG, u-.020, u+.020, h-.137, h+.036, vlak, vlak+s*.005, rug=True)
        B.staaf("messing", st.p(u,h,vlak+s*.005), st.p(u,h,vlak+s*.050), .011, n)
        B.staaf("messing", st.p(u+.010,h,vlak+s*.050), st.p(u-.110,h,vlak+s*.050), .011, n)
        if fijn:
            for hoogte in (h+.025, h-.126):
                B.staaf("messing", st.p(u,hoogte,vlak+s*.005), st.p(u,hoogte,vlak+s*.008), .003, 6)
            B.sdoos(st, DONKER, u-.004, u+.004, h-.092, h-.073, vlak+s*.005, vlak+s*.006, rug=True)
    for hoogte in (.29, 1.14, 2.01):
        B.sdoos(st, BESLAG, l, l+.038, z+hoogte-.047, z+hoogte+.047, rug, rug-.003, rug=True)
        B.staaf(BESLAG, st.p(l+.004,z+hoogte-.052,rug-.006),
                st.p(l+.004,z+hoogte+.052,rug-.006), .006, n)


def _vloer(B, x0, x1, y0, y1, z):
    # De breedte van de vloerdelen volgt bij benadering het hout van de wachtkamer.
    # De donkere naden liggen in hetzelfde loopvlak en delen uitsluitend randen.
    n = round((y1-y0)/.17)
    for i in range(n):
        a, b = (y0+(y1-y0)*j/n for j in (i,i+1))
        naad = .002 if i < n-1 and B.rijk and B.detail > 1 else 0
        B.vlak(f"planken_{(i+i//3)%3}", [(x0,a,z), (x1,a,z), (x1,b-naad,z), (x0,b-naad,z)])
        if naad:
            B.vlak("planken_naad", [(x0,b-naad,z), (x1,b-naad,z), (x1,b,z), (x0,b,z)])
    B.vlak(DONKER, [(x0,y1,z-.08), (x1,y1,z-.08), (x1,y0,z-.08), (x0,y0,z-.08)])
    rand = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i in range(4):
        a, b = rand[i-1], rand[i]
        B.vlak(DONKER, [(*a,z-.08), (*b,z-.08), (*b,z), (*a,z)])


def _wandhout(B, st, a, b, z):
    """Geschilderde schroten, plint, verstijfde bovenrand en eiken deklijst."""
    fijn = B.rijk and B.detail > 1
    if b-a < .05:
        return
    B.sdoos(st, DONKER, a, b, z, z+.136, 0, .032)
    B.sdoos(st, EIK, a, b, z+.136, z+.157, 0, .037)
    B.sdoos(st, "wandverf", a, b, z+.157, z+.993, 0, .016)
    if fijn:
        n = max(1, round((b-a)/.102))
        for i in range(1, n):
            u = a+(b-a)*i/n
            B.vlak("wandnaad", [st.p(v,h,.017) for v,h in
                               ((u-.0015,z+.157),(u+.0015,z+.157),(u+.0015,z+.993),(u-.0015,z+.993))])
    B.sdoos(st, "wandverf", a, b, z+.993, z+1.039, 0, .030)
    B.sdoos(st, EIK, a, b, z+1.039, z+1.060, 0, .045)


def _schil(B, p, g):
    x, e = p.m["x_rechts_m"], g["achterwand_m"]
    a, b = g["y_m"]
    laag, top = g["balklaag_m"]
    z = p.z
    _vloer(B, x, e, a, b, z)
    # Gangwand 4,51–4,77. De vereenvoudigde telegraafkamer begint op 8,143.
    B.doos(PLEISTER, x, g["gangwand_m"], z, e+.12, a, top)
    B.doos(PLEISTER, x, b, z, e+.12, b+.16, top)
    B.doos(PLEISTER, e, a, z, e+.12, b, top)
    B.doos(PLEISTER, x, a, laag, e, b, top)
    # Gepleisterde achterzijde van de halwand, met een volledig uitgevoerde negge.
    front, l, r, dek = _kozijn(p)
    for u, v, onder in ((a,l,z), (r,b,z), (l,r,dek)):
        B.vlak(PLEISTER, [(x,u,onder), (x,v,onder), (x,v,laag), (x,u,laag)])
    B.vlak(EIK, [(front,l,z+.015), (front,l,dek), (x,l,dek), (x,l,z+.015)])
    B.vlak(EIK, [(front,r,z+.015), (x,r,z+.015), (x,r,dek), (front,r,dek)])
    B.vlak(EIK, [(front,l,dek), (front,r,dek), (x,r,dek), (x,l,dek)])
    drempel = front+.020
    B.vlak("planken_1", [(drempel,l,z), (x,l,z), (x,r,z), (drempel,r,z)])
    for u, teken in ((l, 1), (r, -1)):
        rand = [(drempel,u,z), (drempel,u,z+.015), (x,u,z+.015), (x,u,z)]
        B.vlak(DONKER, rand[::teken])
    for u, v in ((l-.088,l), (r,r+.088)):
        B.doos(EIK, x, u, z, x+.030, v, dek)
        B.doos("lijst", x+.030, u+.008, z+.153, x+.039, v-.008, dek)
    B.doos(EIK, x, l-.088, dek, x+.030, r+.088, dek+.088)
    B.doos("lijst", x, l-.110, dek+.088, x+.056, r+.110, dek+.113)
    # De buitenste lagen van de lambrisering stoppen vrij van het hout om de deur.
    for st, lengte in ((Stelsel((e,a,0),(0,1,0)),e-x), (Stelsel((x,b,0),(0,-1,0)),e-x),
                       (Stelsel((e,b,0),(-1,0,0)),b-a)):
        _wandhout(B, st, .016, lengte-.016, z)
    st = Stelsel((x,0,0),(1,0,0))
    _wandhout(B, st, a+.016, l-.088, z)
    _wandhout(B, st, r+.088, b-.016, z)
    # Doorlopende kroonlijst, in verstek. Hoogte afgeleid van de andere vleugelkamers.
    vorige = None
    profiel = [(0,.18), (.033,.18), (.033,.142), (.060,.126), (.093,.045), (.134,.032), (.134,0)]
    for i, h in profiel:
        rand = [(x+i,a+i,laag-h),(e-i,a+i,laag-h),(e-i,b-i,laag-h),(x+i,b-i,laag-h)]
        if vorige:
            for j in range(4):
                B.vlak(PLEISTER, [vorige[j], vorige[j-1], rand[j-1], rand[j]])
        vorige = rand


def _profiel(B, mat, ringen):
    """Gesloten meubelvorm. Ringen van onder naar boven, van bovenaf linksom."""
    B.vlak(mat, ringen[0][::-1])
    for oud, nieuw in zip(ringen, ringen[1:]):
        for i in range(len(oud)):
            B.vlak(mat, [oud[i-1], oud[i], nieuw[i], nieuw[i-1]])
    B.vlak(mat, ringen[-1])


def _hoekig(a, b, c, d, z, k):
    return [(x,y,z) for x,y in ((a+k,c), (b-k,c), (b,c+k), (b,d-k),
                                 (b-k,d), (a+k,d), (a,d-k), (a,c+k))]


def _poot(B, x, y, z, fijn):
    maten = [(0,.048,.005), (.103,.048,.005), (.118,.040,.006),
             (.143,.040,.013), (.816,.040,.013), (.831,.040,.004),
             (.842,.044,.004), (.865,.044,.004), (.875,.040,.004), (.975,.040,.004)]
    if not fijn:
        maten = [maten[i] for i in (0,1,3,4,9)]
    _profiel(B, EIK, [_hoekig(x-r,x+r,y-r,y+r,z+h,k) for h,r,k in maten])


def _balie(B, z, fijn):
    """Eén werkbank geheel binnen de kamer. Een vrije strook langs het perroneinde."""
    a,b,c,d = 16.35, 16.98, 5.075, 6.925
    lagen = [(.975,.012), (.983,0), (1.008,0), (1.017,.003), (1.025,.012)]
    if not fijn:
        lagen = [lagen[i] for i in (0,1,4)]
    _profiel(B, EIK, [_hoekig(a+i,b-i,c+i,d-i,z+h,.093-i*.58) for h,i in lagen])
    # Zes stijlen dragen het blad. Regels liggen tussen de kopblokken.
    xs, ys = (16.46, 16.87), (5.20,6.00,6.80)
    for x in xs:
        for y in ys:
            _poot(B, x, y, z, fijn)
        for u, v in zip(ys, ys[1:]):
            B.doos(EIK, x-.022, u+.040, z+.879, x+.022, v-.040, z+.975)
    for y in ys:
        for h, k in ((.170,.228), (.879,.975)):
            B.doos(EIK, xs[0]+.040, y-.020, z+h, xs[1]-.040, y+.020, z+k)
    # Verzonken voorpanelen met omlijsting. De werkzijde blijft toegankelijk.
    st = Stelsel((xs[0],0,0),(-1,0,0))
    for u,v in zip(ys,ys[1:]):
        l, r = -v+.040, -u-.040
        B.sdoos(st, EIK, l,r,z+.155,z+.221,-.020,.020,rug=True)
        B.sdoos(st, "lijst", l,r,z+.221,z+.879,-.013,.003,rug=True)
        _lijst(B,st,l,r,z+.221,z+.879, EIK, [(0,.003),(.019,.025),(.049,.025),(.068,.003)])
        # Ondiepe lade met gebogen handgreep en beslag in het schort.
        y = (u+v)/2
        B.doos(DONKER,16.56,y-.309,z+.730,16.884,y+.309,z+.872)
        B.doos(EIK,16.884,y-.338,z+.717,16.916,y+.338,z+.874)
        for t in (y-.084, y+.084):
            B.staaf(BESLAG, (16.916,t,z+.802), (16.923,t,z+.802), .017, 10 if fijn else 5)
        _buis(B, BESLAG, [(16.923,y-.084,z+.802), (16.955,y-.084,z+.802),
                         (16.955,y+.084,z+.802), (16.923,y+.084,z+.802)], .006, 7 if fijn else 4)
    if fijn:
        # Voetrail met drie beugels, aan de voorste stijlen bevestigd.
        for y in ys:
            B.staaf("brons", (16.420,y,z+.189), (16.271,y,z+.189), .012, 8)
        B.staaf("messing", (16.27,5.18,z+.189), (16.27,6.82,z+.189), .018, 12)


def _rek(B, st, z, lengte, n, fijn, leggers=False):
    """Genummerde inhoud is onbekend. Blanke kaartjes achter een messing rand."""
    dik, diep, hart = .044, .415, (lengte-.044)/n
    hoogten = [.12,.60,1.08,1.56,2.04] if leggers else [.12,2.04]
    for i in range(n+1):
        u = i*hart
        B.sdoos(st, EIK, u,u+dik,z,z+2.080,0,.048,rug=True)
        B.sdoos(st, EIK, u,u+dik,z,z+2.080,diep-.048,diep,rug=True)
        if i in (0,n) or leggers:
            B.sdoos(st, "lijst", u+.012,u+.032,z+.075,z+2.077,.048,diep-.048,rug=True)
        if fijn:
            B.sdoos(st, EIK, u+.006,u+.038,z+.03,z+2.065,diep,diep+.006,rug=True)
    for i in range(n):
        a,b = i*hart+dik,(i+1)*hart
        u = (a+b)/2
        for h in hoogten:
            B.sdoos(st, LICHT,a,b,z+h-.034,z+h,.012,diep-.017,rug=True)
            B.sdoos(st, EIK,a,b,z+h-.046,z+h,diep-.017,diep,rug=True)
            if fijn and (leggers or h > 2):
                B.sdoos(st, BESLAG,u-.052,u+.052,z+h-.039,z+h-.006,diep,diep+.003,rug=True)
                B.sdoos(st, "papier",u-.044,u+.044,z+h-.033,z+h-.011,diep+.003,diep+.004,rug=True)
        if not leggers:
            # Tussen stijlen gevatte wandplank met een dubbele garderobehaak.
            B.sdoos(st, EIK,a,b,z+1.663,z+1.797,.005,.041,rug=True)
            B.sdoos(st, BESLAG,u-.022,u+.022,z+1.684,z+1.768,.041,.048,rug=True)
            for rij in (((1.731,.048),(1.760,.116),(1.816,.168),(1.850,.166)),
                        ((1.708,.048),(1.682,.096),(1.706,.124))):
                _buis(B, BESLAG, [st.p(u,z+h,d) for h,d in rij], .009, 7 if fijn else 4)
                h1,d1 = rij[-1]
                B.staaf("messing",st.p(u,z+h1,d1),st.p(u,z+h1+.012,d1),.012,8 if fijn else 4)
    B.sdoos(st,EIK,-.014,lengte+.014,z+2.080,z+2.117,-.002,diep+.018,rug=True)
    if fijn:
        B.sdoos(st,"lijst",-.007,lengte+.007,z+2.117,z+2.136,.008,diep+.009,rug=True)


def _koffer(B, x, y, z, breed, hoogte, mat, fijn):
    """Afgeronde reiskoffer met deksel, twee riemen en messing sloten, greep naar de kamer."""
    a,b,c,d = x-.159,x+.159,y-breed/2,y+breed/2
    slot = hoogte*.72
    for onder, boven in ((0,slot), (slot+.002,hoogte)):
        _profiel(B,mat,[_hoekig(a+i,b-i,c+i,d-i,z+h,.028)
                        for h,i in ((onder,.008),(onder+.009,0),(boven-.009,0),(boven,.008))])
    B.doos(DONKER, a+.014,c+.014,z+slot, b-.014,d-.014,z+slot+.002)
    for t in (y-.328*breed, y+.328*breed):
        B.doos(DONKER, a-.004,t-.014,z+.001, a,t+.014,z+hoogte)
        B.doos(DONKER, a-.004,t-.014,z+hoogte, b+.004,t+.014,z+hoogte+.004)
        B.doos(DONKER, b,t-.014,z+.001, b+.004,t+.014,z+hoogte)
        B.doos("messing", a-.009,t-.021,z+slot-.036, a-.004,t+.021,z+slot+.017)
    _buis(B, EIK, [(a,y-.074,z+slot-.062), (a-.035,y-.074,z+slot-.062),
                   (a-.035,y+.074,z+slot-.062), (a,y+.074,z+slot-.062)], .011, 8 if fijn else 4)
    if fijn:
        for t in (y-.074,y+.074):
            B.doos(BESLAG, a-.006,t-.018,z+slot-.085, a,t+.018,z+slot-.039)


def _hanglamp(B, plafond, fijn):
    """Losse inrichting C. Opaalglas en gedraaid beslag. Geen lichtbron in de scène."""
    x,y = 17.50,6.37
    n = 20 if fijn else 8
    reeks = [(0,.106),(.028,.106),(.064,.062),(.073,.062),(.090,.017),
             (1.846,.017),(1.861,.043),(1.915,.043),(1.991,.123),(2.012,.123)]
    for (h,r),(k,s) in zip(reeks,reeks[1:]):
        B.ring("brons",x,y,s,plafond-k,r,plafond-h,n)
    reeks = [(2.012,.120),(2.060,.180),(2.113,.206),(2.174,.208),
             (2.236,.176),(2.288,.114),(2.316,.040),(2.320,0)]
    for (h,r),(k,s) in zip(reeks,reeks[1:]):
        if s:
            B.ring("opaal",x,y,s,plafond-k,r,plafond-h,n)
        else:
            B.schijf("opaal",x,y,r,plafond-h,n)
            B.v[-1][1].reverse()


def _inhoud(B, z, fijn):
    for i,j,breed,h,mat in ((0,0,.661,.325,"lijst"), (2,1,.572,.267,"wandverf"),
                             (1,2,.621,.242,"eiken"), (2,3,.535,.215,"lijst")):
        _koffer(B,19.623,7.720-.022-(i+.5)*(2.68-.044)/3,z+.12+.48*j,breed,h,mat,fijn)
    boven = z+1.025
    # Ingebonden register met onbeschreven bladen. Een lage drukbel op de andere hoek.
    B.doos(DONKER,16.503,5.388,boven,16.817,5.809,boven+.008)
    B.doos("papier",16.513,5.394,boven+.008,16.807,5.803,boven+.032)
    B.doos("wandverf",16.503,5.388,boven+.032,16.817,5.809,boven+.040)
    B.doos(EIK,16.503,5.381,boven,16.817,5.394,boven+.040)
    B.doos("papier",16.575,5.507,boven+.040,16.735,5.687,boven+.041)
    n = 16 if fijn else 8
    for mat,h,r,k,s in ((DONKER,0,.085,.014,.085), ("messing",.014,.078,.028,.078),
                        ("messing",.028,.078,.066,.059), ("messing",.066,.059,.079,.014),
                        (BESLAG,.079,.014,.104,.014), (BESLAG,.104,.014,.110,.024)):
        B.ring(mat,16.60,6.585,r,boven+h,s,boven+k,n)
    B.schijf(BESLAG,16.60,6.585,.024,boven+.110,n)


def kamer(B, p):
    """Eén aanroep uit interieur.dozen, zowel voor de volledige als de lichte scène."""
    g = p.data["garderobe"]
    if not g["aan"]:
        return
    vorige = B.v
    B.kies("garderobe")
    _schil(B, p, g)
    if g["meubels"]:
        fijn = B.rijk and B.detail > 1
        z = p.z
        _balie(B,z,fijn)
        # Alle maten in het geijkte plan. De voorste gang langs het perroneinde blijft vrij.
        _rek(B, Stelsel((19.35,4.827,0), (0,1,0)), z, 1.94, 3, fijn)
        _rek(B, Stelsel((17.41,7.913,0), (0,-1,0)), z, 1.94, 4, fijn)
        _rek(B, Stelsel((19.853,7.72,0), (-1,0,0)), z, 2.68, 3, fijn, leggers=True)
        if g["invulling"]:
            _inhoud(B,z,fijn)
            _hanglamp(B,g["balklaag_m"][0],fijn)
    B.v[:] = houtrichting(B.v)
    B.v = vorige
