"""Schildert de acht nissen van de kopwanden en het wapenveld naast de voorgevel na (B1.2.1): eigen werk.

Er staat geen stuk foto in. Vorm, plaats en toon zijn afgelezen op F65729, F65730 en HUA 152534 en 152535,
rechtgetrokken op het wandvlak. De kleuren zijn een keuze: de foto's zijn zwart-wit. Wat bron is en wat
invulling, staat per vak in het dossier B1.2.1.
Maten in meters: u vanaf de linkerkant van de nis zoals je ervoor staat, h boven de onderkant van de nis.
Kleuren zijn lineair. Gebruik: python3 maak.py [naam ...] (vraagt Pillow en numpy).
"""
import sys
from math import cos, pi, sin
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HIER = Path(__file__).parent
FIJN, GROF = 280, 2                         # pixels per meter; daarvoor zoveel keer groter getekend
HOOG = 3.65                                 # onderkant van de nis tot de kruin van de boog

LUCHT = ((.095, .125, .155), (.21, .24, .245), (.52, .455, .315))
WATER, WATER_DIEP = (.33, .37, .36), (.20, .245, .25)
VER, GROEN, LOOF = (.085, .10, .085), (.045, .055, .022), (.10, .115, .04)
STEEN, DAK, LICHT = (.115, .092, .064), (.090, .046, .031), (.26, .22, .155)
IJZER, HUID = (.012, .012, .011), (.36, .19, .11)
OKER, OKER_LICHT, OKER_DIEP = (.34, .285, .185), (.56, .49, .35), (.125, .095, .052)
ROOD, ROOD_LICHT, ROOD_DIEP = (.075, .024, .019), (.17, .070, .050), (.020, .007, .006)


def srgb(kleur):
    a = np.clip(np.asarray(kleur, float), 0, 1)
    return np.where(a <= .0031308, a*12.92, 1.055*np.maximum(a, 1e-9)**(1/2.4)-.055)*255


def tint(kleur):
    return tuple(int(v) for v in srgb(kleur).round())


def vloeiend(punten, stuk=10):
    """Vloeiende lijn door de punten (Catmull-Rom)."""
    p = [np.array(q, float) for q in punten]
    if len(p) < 3:
        return p
    p = [2*p[0]-p[1], *p, 2*p[-1]-p[-2]]
    uit = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, stuk, endpoint=False):
            uit.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return [*uit, p[-2]]


class Doek:
    def __init__(self, breed, hoog=HOOG, zaad=1, grond=(.2, .2, .2)):
        self.s, self.b, self.h = FIJN*GROF, breed, hoog
        self.im = Image.new("RGB", (round(breed*self.s), round(hoog*self.s)), tint(grond))
        self.d = ImageDraw.Draw(self.im)
        self.kans = np.random.default_rng(zaad)
        self.ruis = sum(self.wolk(*q) for q in ((3, 14, .5), (9, 60, .3), (40, 300, .35)))

    def wolk(self, nx, ny, kracht):
        klein = Image.fromarray(self.kans.uniform(-1, 1, (ny, nx)).astype(np.float32))
        return np.asarray(klein.resize(self.im.size, Image.BICUBIC))*kracht

    def px(self, punten):
        return [(u*self.s, (self.h-h)*self.s) for u, h in punten]

    def lucht(self, laag, hoog=HOOG, kleuren=LUCHT):
        """Verloop van de kim naar boven, met vegen wolk."""
        h = (self.h-(np.arange(self.im.height)+.5)/self.s-laag)/(hoog-laag)
        h = np.clip(h[:, None]+self.ruis*.10, 0, 1)
        a = np.stack([np.interp(h, (0, .42, 1), [k[i] for k in kleuren[::-1]]) for i in range(3)], 2)
        self.im.paste(Image.fromarray(srgb(a).astype(np.uint8)))
        for _ in range(12):
            u, y, l = self.kans.uniform(0, self.b), self.kans.uniform(laag+.1, laag+1.3), self.kans.uniform(.35, 1.1)
            t = (y-laag)/(hoog-laag)
            k = np.array([np.interp(t, (0, .42, 1), [q[i] for q in kleuren[::-1]]) for i in range(3)])
            self.zacht([([(u-l/2, y), (u, y+self.kans.uniform(.005, .03)), (u+l/2, y+.004)], self.kans.uniform(.03, .08))], tuple(k*self.kans.uniform(1.10, 1.32)), .045, .5)
        self.toets(1100, (0, self.b, laag-.05, hoog), .30, .045, .035, .04, .16)
        self.vervaag(7)

    def zacht(self, lijnen, kleur, waas, dekking=1.):
        """Lijnen met een vervloeiende rand: wolken en de glans en schaduw van plooien."""
        mal = Image.new("L", self.im.size)
        d = ImageDraw.Draw(mal)
        for punten, dik in lijnen:
            p = vloeiend(punten)
            q, n = self.px(p), len(p)-1
            for i in range(n):
                r = max(1, dik*self.s/2*(1-.75*abs(2*(i+.5)/n-1)**2))
                d.line([q[i], q[i+1]], 255, round(2*r))
                d.ellipse((q[i][0]-r, q[i][1]-r, q[i][0]+r, q[i][1]+r), 255)
        mal = mal.filter(ImageFilter.GaussianBlur(waas*self.s)).point(lambda v: int(v*dekking))
        self.im.paste(Image.new("RGB", self.im.size, tint(kleur)), (0, 0), mal)

    def vervaag(self, r, vak=None):
        u0, u1, h0, h1 = vak or (0, self.b, 0, self.h)
        k = (max(0, int(u0*self.s)), max(0, int((self.h-h1)*self.s)), min(self.im.width, int(u1*self.s)), min(self.im.height, int((self.h-h0)*self.s)))
        self.im.paste(self.im.crop(k).filter(ImageFilter.GaussianBlur(r)), k[:2])

    def vlek(self, punten, kleur, onder=None, ruw=.010, korrel=.35, zacht=1.2):
        """Vlak met een geschilderde rand en een verloop van boven naar onder."""
        ver = [(-.05 if u <= 0 else self.b+.05 if u >= self.b else u, -.05 if h <= 0 else h) for u, h in punten]
        rand = []
        for a, b in zip(ver, [*ver[1:], ver[0]]):
            lang = float(np.hypot(b[0]-a[0], b[1]-a[1]))
            n = max(1, int(lang/.012)) if ruw else 1
            golf = np.interp(np.linspace(0, 1, n+1), np.linspace(0, 1, max(2, int(lang/.045))+1), self.kans.normal(0, ruw, max(2, int(lang/.045))+1))
            dwars = np.array((a[1]-b[1], b[0]-a[0]))/max(lang, 1e-9)
            for k in range(n):
                rand.append(np.array(a)+(np.array(b)-a)*k/n+(dwars*golf[k] if k else 0))
        rand = self.px(rand)
        x, y = zip(*rand)
        x0, x1 = max(0, int(min(x))-6), min(self.im.width, int(max(x))+6)
        y0, y1 = max(0, int(min(y))-6), min(self.im.height, int(max(y))+6)
        if x1 <= x0 or y1 <= y0:
            return
        mal = Image.new("L", (x1-x0, y1-y0))
        ImageDraw.Draw(mal).polygon([(a-x0, b-y0) for a, b in rand], 255)
        t = np.linspace(0, 1, y1-y0)[:, None, None]
        a = np.asarray(kleur)*(1-t)+np.asarray(onder or kleur)*t
        a = a*np.exp(korrel*self.ruis[y0:y1, x0:x1, None])
        self.im.paste(Image.fromarray(srgb(a).astype(np.uint8)), (x0, y0), mal.filter(ImageFilter.GaussianBlur(zacht)))

    def lijn(self, punten, dik, kleur, taps=0, recht=False):
        """Penseelstreek; taps maakt de uiteinden dun."""
        p = [np.array(q, float) for q in punten] if recht else vloeiend(punten)
        q, n = self.px(p), len(p)-1
        kleur = tint(kleur)
        for i in range(n):
            t = (i+.5)/n
            w = dik*self.s*(1-taps*abs(2*t-1)**1.6)
            self.d.line([q[i], q[i+1]], kleur, max(1, round(w)))
            r = w/2
            if r > 1:
                self.d.ellipse((q[i][0]-r, q[i][1]-r, q[i][0]+r, q[i][1]+r), kleur)

    def bol(self, u, h, r, kleur, plat=1):
        (x, y), r = self.px([(u, h)])[0], r*self.s
        self.d.ellipse((x-r, y-r*plat, x+r, y+r*plat), tint(kleur))

    def toets(self, n, vak, lang=.05, dik=.012, spreid=.22, hoek=0, los=.25):
        """Verftoetsen die de kleur onder het penseel meenemen."""
        u0, u1, h0, h1 = vak
        bron = self.im.load()
        for u, h, w, g, l in zip(self.kans.uniform(u0, u1, n), self.kans.uniform(h0, h1, n), self.kans.normal(hoek, los, n),
                                 np.exp(self.kans.normal(0, spreid, n)), self.kans.uniform(.4, 1.2, n)):
            x, y = self.px([(u, h)])[0]
            c = bron[min(self.im.width-1, max(0, int(x))), min(self.im.height-1, max(0, int(y)))]
            dx, dy = cos(w)*l*lang*self.s/2, -sin(w)*l*lang*self.s/2
            self.d.line((x-dx, y-dy, x+dx, y+dy), tuple(int(min(255, v*g**.45)) for v in c), max(1, round(dik*self.s)))

    def spiegel(self):
        """Neem de linkerhelft gespiegeld over naar rechts."""
        half = self.im.width//2
        self.im.paste(self.im.crop((0, 0, half, self.im.height)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (self.im.width-half, 0))

    def bewaar(self, naam, licht=1., mat=.06):
        """licht vermenigvuldigt de lineaire toon van het hele vak, naar de meting op de foto. mat is de sluier van
        kalkverf en stof: daardoor loopt het donker niet dicht."""
        a = np.asarray(self.im.resize((round(self.b*FIJN), round(self.h*FIJN)), Image.LANCZOS)).astype(np.float32)/255
        a = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)*licht
        a = srgb(a*(1-mat)+np.array((.36, .34, .30))*mat)
        a *= 1+self.kans.normal(0, .022, a.shape[:2])[:, :, None]          # korrel van de muur
        pad = HIER / f"{naam}.jpg"
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(pad, quality=84, optimize=True)
        print(f"{naam}: {round(self.b*FIJN)} x {round(self.h*FIJN)}, {pad.stat().st_size/1000:.0f} kB")


# --- wat in meer vakken terugkomt ---

def hek(w, spijlen, boven=.865, van=0, tot=None, dik=.02, onder=(.03, .09)):
    """De geschilderde balustrade: bovenregel, spijlen en een lagere regel."""
    tot = tot or w.b
    for u in spijlen:
        w.lijn([(u, onder[1]-.01), (u, boven)], dik, IJZER, recht=True)
        w.lijn([(u+dik*.35, onder[1]), (u+dik*.35, boven)], .003, (.07, .07, .065), recht=True)
    w.lijn([(van, boven), (tot, boven)], .03, IJZER, recht=True)
    w.lijn([(van, boven+.012), (tot, boven+.012)], .004, (.10, .10, .09), recht=True)
    w.lijn([(0, sum(onder)/2), (w.b, sum(onder)/2)], onder[1]-onder[0], (.045, .04, .032), recht=True)


def doek(w, rand, plooien, kleur, licht, diep):
    """Draperie over de balustrade. Elke plooi is een ronde rug: licht van boven, een zachte schaduw eronder."""
    onder = w.im.copy()
    w.vlek(rand, kleur, tuple(v*.62 for v in kleur), ruw=.003, korrel=.30)
    half = tuple(.5*a+.5*b for a, b in zip(kleur, licht))
    w.zacht([([(u, h-d*3.0) for u, h in p], d*4.2) for p, d in plooien], diep, .026, .80)
    w.zacht([([(u, h-d*1.5) for u, h in p], d*1.8) for p, d in plooien], diep, .010, .60)
    w.zacht([([(u, h+d*.5) for u, h in p], d*2.6) for p, d in plooien], half, .016, .70)
    w.zacht([([(u, h+d*.4) for u, h in p], d*.9) for p, d in plooien], licht, .009, .55)
    for p, d in plooien:                                            # fijnere plooitjes ertussen
        k = w.kans.uniform(.3, .9)
        w.zacht([([(u+.02, h-d*(3.2+k)) for u, h in p[:-1]], d*.8)], half, .010, .35)
    mal = Image.new("L", w.im.size)
    ImageDraw.Draw(mal).polygon(w.px([(-.05 if u <= 0 else w.b+.05 if u >= w.b else u, h) for u, h in rand]), 255)
    w.im.paste(onder, (0, 0), mal.filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: 255-v))
    top = max(h for _, h in rand)
    w.lijn(sorted(tuple(q) for q in rand if q[1] > top-.022), .008, tuple(.5*a+.5*b for a, b in zip(kleur, licht)), recht=True)


def onder_kam(kam, u, h, r):
    """Blijft een boom of een huis onder de rand van de heuvel?"""
    return kam is None or h+r < np.interp(u, *zip(*kam))


def huizen(w, u0, u1, h0, h1, n, licht=1., kam=None):
    """Een stad op een helling: daken en gevels, achteraan het hoogst en het vaagst."""
    waas = np.array((.075, .078, .070))
    for h in np.sort(w.kans.uniform(h0, h1, n))[::-1]:
        ver = .15+.45*(h-h0)/(h1-h0)
        u, b, t = w.kans.uniform(u0, u1), w.kans.uniform(.045, .115), w.kans.uniform(.030, .060)
        if not onder_kam(kam, u+b/2, h, t*.5):
            continue

        def meng(kleur, k):
            return tuple((np.array(kleur)*k*(1-ver)+waas*ver)*licht)
        gevel = meng(LICHT if w.kans.random() < .28 else STEEN, w.kans.uniform(.45, 1.15))
        w.vlek([(u, h-t), (u, h), (u+b, h), (u+b, h-t)], gevel, tuple(v*.6 for v in gevel), ruw=.0015, korrel=.2)
        dak = meng(DAK if w.kans.random() < .6 else (.050, .046, .042), w.kans.uniform(.5, 1.2))
        top = t*w.kans.uniform(.7, 1.2)
        nok = [(u+b*.5, h+top)] if w.kans.random() < .45 else [(u+b*.22, h+top), (u+b*.78, h+top)]
        w.vlek([(u-.004, h-.002), *nok, (u+b+.004, h-.002)], dak, ruw=.0015, korrel=.2)
    w.vervaag(1.3, (u0-.1, u1+.1, h0-.1, h1+.1))


def bos(w, u0, u1, h0, h1, n, kleur=LOOF, maat=.03, kam=None):
    """Loof als boomkronen: per kroon toetsen van donker onderin naar licht linksboven."""
    for h in np.sort(w.kans.uniform(h0, h1, max(6, n//7)))[::-1]:
        u, r, g = w.kans.uniform(u0, u1), maat*w.kans.uniform(1.0, 2.1), w.kans.uniform(.75, 1.2)
        if not onder_kam(kam, u, h, r*.45):
            continue
        for i in range(44):
            a, t = w.kans.uniform(0, 2*pi), w.kans.uniform(0, 1)**.6
            du, dh = t*cos(a), t*sin(a)*.72
            k = g*(.38+.75*max(0, .42+.42*dh-.22*du+.25*i/44))
            w.bol(u+du*r, h+dh*r, maat*w.kans.uniform(.12, .27), tuple(v*k for v in kleur), .75)
    w.vervaag(2.2, (u0-.1, u1+.1, h0-.1, h1+.1))


def schud(w, kleur, laag, hoog):
    k = w.kans.uniform(laag, hoog)
    return tuple(v*k for v in kleur)


def rimpels(w, n, vak, kleur, lang=.16):
    for u, h in zip(w.kans.uniform(vak[0], vak[1], n), w.kans.uniform(vak[2], vak[3], n)):
        l = lang*w.kans.uniform(.3, 1)
        w.lijn([(u-l/2, h), (u, h+.004), (u+l/2, h)], .007, schud(w, kleur, .8, 1.2), .9)


def gras(w, vak, n, kleur=GROEN):
    for u in w.kans.uniform(vak[0], vak[1], n):
        h, s = w.kans.uniform(.4, 1)*(vak[3]-vak[2]), w.kans.normal(0, .05)
        w.lijn([(u, vak[2]), (u+s*.4, vak[2]+h*.6), (u+s, vak[2]+h)], .007, schud(w, kleur, .3, 1.5), .6)


# --- de vakken ---

def noord_1():
    """Stad met twee torens boven de rivier; figuur op de balustrade en een draperie (F65729)."""
    w = Doek(1.65, zaad=11)
    w.lucht(1.95, kleuren=((.065, .085, .105), (.143, .163, .167), (.364, .319, .220)))
    toren = (.032, .030, .028)

    def spits(u, delen, kleur=toren):
        links = [(u-b, h) for h, b in delen]
        w.vlek([*links, *[(u+b, h) for h, b in delen[::-1]]], kleur, ruw=.0015, korrel=.25, zacht=.8)
        w.vlek([(u-b, h) for h, b in delen]+[(u-b*.55, h) for h, b in delen[::-1]], tuple(v*2.1 for v in kleur), ruw=.001, korrel=.2)

    # de grote toren: romp, trans met open lantaarn, spits met peer
    spits(.87, [(2.05, .165), (2.36, .165)])
    for u in (.735, .775, .815, .90, .94, .98):
        w.lijn([(u, 2.10), (u, 2.33)], .008, (.012, .011, .01), recht=True)
    spits(.865, [(2.36, .125), (2.50, .118)])
    for u in (.79, .845):
        w.vlek([(u-.018, 2.385), (u-.018, 2.45), (u, 2.475), (u+.018, 2.45), (u+.018, 2.385)], (.19, .165, .115), ruw=.001)
    for s in (-1, 1):
        w.lijn([(.87+s*.158, 2.34), (.87+s*.158, 2.43)], .012, toren, recht=True)
    spits(.865, [(2.50, .128), (2.525, .118), (2.60, .078), (2.69, .058), (2.75, .036), (2.775, .024), (2.80, .036), (2.845, .038), (2.88, .022), (2.905, .008), (2.99, .003)])
    # de kleinere rechts ervan
    spits(1.34, [(2.12, .118), (2.40, .112)])
    for s in (-1, 1):
        w.lijn([(1.34+s*.10, 2.38), (1.34+s*.10, 2.47)], .012, toren, .6, True)
    spits(1.33, [(2.40, .075), (2.52, .058), (2.62, .040), (2.665, .018), (2.70, .030), (2.735, .022), (2.77, .008), (2.86, .003)])
    # heuvel met kerk en huizen
    heuvel = [(0, 1.99), (.34, 2.00), (.44, 2.05), (.54, 2.10), (.72, 2.11), (1.05, 2.14), (1.2, 2.17), (1.65, 2.20)]
    w.vlek([(0, 1.1), *heuvel, (1.65, 1.1)], (.105, .105, .083), (.090, .098, .062))
    w.vlek([(.40, 1.92), (.54, 2.10), (.90, 2.10), (.96, 1.92)], (.13, .10, .08), ruw=.003)
    for u in (.60, .78):
        w.vlek([(u-.055, 1.94), (u, 2.04), (u+.055, 1.94)], (.22, .19, .145), ruw=.002)
    huizen(w, .02, 1.55, 1.62, 2.05, 95, 1.6, heuvel)
    w.vlek([(.30, 1.735), (.30, 1.765), (.70, 1.785), (.70, 1.755)], (.19, .165, .12), ruw=.003)
    bos(w, 0, 1.65, 1.36, 1.66, 420, (.115, .130, .075), .028)
    # kade, schuiten en de rivier
    w.vlek([(0, 1.30), (.60, 1.33), (1.30, 1.29), (1.65, 1.29), (1.65, 1.17), (0, 1.19)], (.20, .195, .155), ruw=.006)
    for u in (.74, .86, .97, 1.10):
        w.vlek([(u-.05, 1.215), (u-.01, 1.262), (u+.05, 1.225), (u+.04, 1.205)], (.25, .22, .16), ruw=.004)
    w.vlek([(0, 1.06), (0, 1.155), (.70, 1.15), (1.65, 1.11), (1.65, .8), (0, .8)], WATER_DIEP, WATER, ruw=.004, korrel=.15)
    w.vlek([(0, 1.19), (0, 1.29), (.38, 1.285), (.44, 1.23), (.70, 1.21), (.70, 1.18)], (.020, .019, .016), ruw=.004)
    w.vlek([(0, 1.13), (0, 1.19), (1.30, 1.17), (1.30, 1.12)], (.040, .038, .030), ruw=.004)
    w.vlek([(0, 0), (0, 1.10), (1.65, 1.08), (1.65, 0)], tuple(v*.86 for v in WATER), WATER, ruw=.004, korrel=.13)
    rimpels(w, 60, (0, 1.65, .1, 1.05), WATER_DIEP, .10)
    w.toets(1800, (0, 1.65, .1, 1.95), .05, .010, .10)
    w.vervaag(1.6)
    hek(w, (.207, .43, .634, .84, 1.05), .885)
    doek(w, [*[tuple(q) for q in vloeiend([(.235, .90), (.33, .72), (.45, .53), (.60, .33), (.78, .175), (1.0, .10), (1.3, .085), (1.65, .08)])], (1.65, .90)],
         [([(.35, .89), (.47, .74), (.60, .55), (.72, .38), (.84, .24), (1.0, .15)], .020),
          ([(.46, .88), (.62, .80), (.85, .72), (1.05, .69), (1.25, .71), (1.52, .82)], .022),
          ([(.55, .85), (.75, .66), (.98, .535), (1.2, .54), (1.4, .62), (1.58, .78)], .024),
          ([(.73, .51), (.9, .42), (1.02, .36), (1.17, .40), (1.32, .49), (1.5, .62)], .018),
          ([(.88, .30), (1.08, .26), (1.25, .30), (1.42, .42), (1.62, .63)], .020),
          ([(1.05, .19), (1.25, .20), (1.42, .25), (1.62, .45)], .018)], OKER, OKER_LICHT, OKER_DIEP)
    figuur(w, 1.445, .885, (.66, .62, .54), .185)
    w.bewaar("noord_1", 1.05)


def figuur(w, u, h, hemd, half, kleed=(.035, .028, .022), hoed=False, rug=False):
    """Halve figuur die met de armen op de balustrade leunt."""
    diep = tuple(v*.55 for v in hemd)
    romp = [(u-half*.55, h), (u-half*.72, h+.18), (u-half*.50, h+.29), (u-.03, h+.33), (u+.03, h+.33), (u+half*.50, h+.29), (u+half*.72, h+.18), (u+half*.55, h)]
    w.vlek(romp, hemd if rug else kleed, tuple(v*.7 for v in (hemd if rug else kleed)), ruw=.003, korrel=.25)
    for s in (-1, 1):
        x = [(u+s*half*a, h+b) for a, b in ((.40, .305), (.66, .270), (.86, .165), (1.0, .055), (.93, .008), (.45, .000), (-.12, .012), (-.10, .055), (.42, .072), (.62, .095), (.50, .175))]
        w.vlek(x, hemd, tuple(v*.72 for v in hemd), ruw=.003, korrel=.2)
        w.lijn([(u+s*half*.47, h+.24), (u+s*half*.55, h+.15), (u+s*half*.62, h+.09), (u+s*half*.30, h+.066)], .012, diep, .4)
        for a, b in ((.74, .20), (.84, .13), (.74, .045)):
            w.lijn([(u+s*half*(a-.12), h+b+.012), (u+s*half*(a+.08), h+b-.010)], .009, diep, .7)
    if not rug:
        w.bol(u+half*.14, h+.036, .017, HUID, .8)
        w.bol(u-half*.12, h+.030, .017, tuple(v*.8 for v in HUID), .8)
    if rug:
        for t in (-.45, -.15, .2, .5):
            w.lijn([(u+half*t, h+.28), (u+half*t*.8, h+.14), (u+half*t*.6, h+.03)], .010, diep, .8)
        w.lijn([(u-half*.55, h+.10), (u, h+.085), (u+half*.55, h+.10)], .016, diep, .5)
    w.lijn([(u, h+.31), (u, h+.35)], .040, tuple(v*.7 for v in HUID), recht=True)
    w.bol(u, h+.385, .038, (.02, .014, .010) if rug else HUID, 1.25)
    if not rug:
        w.vlek([(u+.006, h+.42), (u+.036, h+.41), (u+.034, h+.36), (u+.008, h+.335)], tuple(v*.55 for v in HUID), ruw=.001)
    if not rug:
        w.vlek([(u-.045, h+.375), (u-.045, h+.43), (u, h+.452), (u+.045, h+.43), (u+.047, h+.36), (u+.028, h+.41), (u-.02, h+.415)], (.016, .011, .008), ruw=.002)
    if hoed:
        w.lijn([(u-.085, h+.415), (u, h+.425), (u+.085, h+.415)], .020, (.022, .018, .013), .5)
        w.vlek([(u-.045, h+.42), (u-.035, h+.475), (u+.035, h+.475), (u+.045, h+.42)], (.030, .024, .017), ruw=.002)
    w.vervaag(1.9, (u-half*1.2, u+half*1.2, h-.02, h+.5))


def noord_2():
    """Stad met een slanke spits; op de rivier een schuit (F65729 rechts, 152534 links)."""
    w = Doek(1.53, zaad=12)
    w.lucht(1.86, kleuren=((.055, .075, .097), (.124, .145, .152), (.304, .271, .189)))
    w.vlek([(1.028, 1.9), (1.030, 2.06), (1.048, 2.075), (1.100, 2.39), (1.108, 2.39), (1.158, 2.075), (1.172, 2.06), (1.172, 1.9)], (.036, .037, .036), ruw=.0015, zacht=.8)
    w.lijn([(1.065, 1.93), (1.068, 2.07), (1.098, 2.30)], .010, (.085, .085, .075), .5, True)
    for u in (1.085, 1.13):
        w.lijn([(u, 1.98), (u, 2.03)], .014, (.012, .012, .012), .4, True)
    heuvel = [(0, 1.87), (.40, 1.86), (.75, 1.87), (.95, 1.90), (1.2, 1.95), (1.35, 2.02), (1.53, 2.05)]
    w.vlek([(0, 1.2), *heuvel, (1.53, 1.2)], (.042, .046, .034), (.030, .034, .018))
    huizen(w, .45, 1.45, 1.55, 1.88, 65, 1., heuvel)
    bos(w, 0, 1.53, 1.38, 1.62, 330, (.055, .062, .026), .03)
    bos(w, 0, .60, 1.55, 1.86, 170, (.050, .058, .032), .032, heuvel)
    w.vlek([(0, 1.27), (0, 1.44), (.5, 1.42), (1.53, 1.36), (1.53, 1.27)], (.13, .125, .09), ruw=.010)
    w.vlek([(0, 0), (0, 1.30), (1.53, 1.29), (1.53, 0)], WATER_DIEP, tuple(v*.92 for v in WATER), ruw=.004, korrel=.15)
    rimpels(w, 70, (0, 1.53, .1, 1.25), WATER_DIEP, .12)
    # schuit links, met de romp donker op het water; kade met een lichte boot rechts
    w.vlek([(.03, 1.15), (.02, 1.215), (.12, 1.20), (.26, 1.205), (.37, 1.235), (.33, 1.16), (.18, 1.135)], (.022, .018, .014), ruw=.003)
    w.vlek([(.15, 1.20), (.16, 1.245), (.27, 1.25), (.28, 1.205)], (.05, .038, .026), ruw=.003)
    w.lijn([(.55, 1.29), (.9, 1.285), (1.30, 1.27)], .020, (.030, .028, .022), .3)
    w.vlek([(.96, 1.275), (.98, 1.315), (1.05, 1.305), (1.06, 1.27)], (.32, .29, .22), ruw=.003)
    w.toets(1800, (0, w.b, .1, 1.9), .05, .010, .10)
    w.vervaag(1.6)
    # licht, puntig: een zeil of een doek aan een mast
    w.vlek([(1.225, .88), (1.29, 1.05), (1.335, 1.18), (1.35, .88)], (.40, .37, .29), ruw=.003)
    w.vlek([(1.36, .88), (1.345, 1.18), (1.385, 1.02), (1.43, .88)], (.30, .275, .22), ruw=.003)
    w.lijn([(1.34, .87), (1.34, 1.20)], .010, (.05, .035, .022), recht=True)
    w.lijn([(1.26, .89), (1.30, 1.02), (1.33, 1.14)], .008, (.16, .145, .11), .6)
    hek(w, (.24, .46, .67, .88, 1.09, 1.295), .862)
    # donker en rond met een dikke kop: een loop of een stam die voor de balustrade ligt
    w.vlek([(.98, .84), (1.0, .91), (1.05, .925), (1.09, .895), (1.30, .86), (1.53, .82), (1.53, .645), (1.30, .69), (1.08, .755), (1.02, .75)], (.030, .025, .016), (.012, .010, .008), ruw=.003)
    w.lijn([(1.03, .895), (1.10, .872), (1.32, .83), (1.53, .785)], .014, (.085, .072, .045), .5)
    w.lijn([(1.095, .90), (1.075, .83), (1.09, .755)], .012, (.010, .008, .006), .3)
    w.lijn([(1.14, .74), (1.22, .68), (1.27, .60), (1.295, .53)], .012, (.05, .042, .03), .6)
    w.bewaar("noord_2", 1.45)


def noord_3():
    """Brede bocht in de rivier tussen lage oevers, met een lichte steiger voorin (F65729, 152534, 152535)."""
    w = Doek(1.53, zaad=13)
    w.lucht(1.64, kleuren=((.022, .030, .039), (.077, .091, .097), (.264, .232, .160)))
    heuvel = [(0, 1.66), (.45, 1.69), (.88, 1.71), (1.10, 1.76), (1.32, 1.82), (1.53, 1.86)]
    w.vlek([(0, 1.45), *heuvel, (1.53, 1.2), (.9, 1.3)], (.050, .055, .048), (.055, .060, .042))
    w.lijn([(1.115, 1.75), (1.115, 1.795)], .016, (.03, .03, .025), recht=True)
    bos(w, 1.0, 1.53, 1.45, 1.83, 210, (.050, .056, .034), .028, heuvel)
    w.vlek([(1.20, 1.50), (1.21, 1.575), (1.24, 1.59), (1.27, 1.50)], (.20, .18, .135), ruw=.003)
    # het verre water: van links achter de landtong langs naar rechts voor
    w.vlek([(0, 1.555), (.30, 1.55), (.55, 1.50), (.80, 1.40), (1.10, 1.375), (1.53, 1.37), (1.53, 1.02), (0, 1.02)], (.155, .172, .165), (.24, .262, .245), ruw=.004, korrel=.14)
    w.lijn([(.86, 1.37), (1.0, 1.375), (1.14, 1.365)], .022, (.055, .058, .040), .6)
    w.vlek([(0, 1.05), (0, 1.475), (.12, 1.475), (.32, 1.46), (.58, 1.45), (.70, 1.39), (.78, 1.33), (.95, 1.28), (1.17, 1.265), (1.20, 1.25),
            (1.08, 1.22), (1.13, 1.19), (1.08, 1.15), (.80, 1.13), (.45, 1.10)], (.030, .036, .018), (.040, .044, .022), ruw=.007)
    bos(w, 0, .66, 1.12, 1.42, 240, (.045, .055, .022), .028)
    w.lijn([(1.14, 1.205), (1.24, 1.208), (1.34, 1.20)], .022, (.035, .036, .024), .6)
    w.vlek([(0, 0), (0, 1.02), (1.53, 1.06), (1.53, 0)], (.17, .185, .165), (.215, .232, .215), ruw=.005, korrel=.22)
    w.vlek([(0, .80), (0, 1.0), (.55, 1.0), (.68, .86), (.80, .70), (.66, .55), (.60, .80)], (.030, .030, .020), ruw=.006)
    rimpels(w, 60, (0, 1.53, .1, .8), (.08, .088, .078), .14)
    w.toets(1800, (0, w.b, .1, 1.7), .05, .010, .10)
    w.vervaag(1.6)
    # lichte steiger of beschoeiing met donkere hoekjes in de bovenrand
    w.vlek([(.58, .985), (.62, 1.015), (.74, 1.035), (1.53, 1.045), (1.53, .87), (.74, .87)], (.40, .375, .30), (.34, .315, .25), ruw=.003, korrel=.12)
    for u in (.69, .80, .935, 1.075, 1.225, 1.36, 1.475):
        w.vlek([(u-.042, 1.045), (u+.042, 1.045), (u, .975)], (.030, .026, .018), ruw=.002)
        w.lijn([(u, .98), (u, 1.06)], .008, (.02, .017, .012), recht=True)
    # twee boomstammen of planken en een roeiboot, achter de spijlen
    for h in (.68, .565):
        w.lijn([(0, h+.01), (.30, h), (.66, h-.01)], .034, (.040, .034, .022), .3)
    w.lijn([(.70, .82), (.74, .70), (.72, .55)], .055, (.030, .026, .018), .3)
    w.vlek([(.62, .60), (.80, .575), (1.0, .545), (1.26, .525), (1.18, .445), (.95, .455), (.72, .50)], (.026, .020, .014), ruw=.003)
    w.lijn([(.66, .595), (.95, .55), (1.24, .522)], .010, (.12, .095, .06), .5)
    w.lijn([(.84, .66), (.94, .63), (1.03, .62)], .016, (.05, .042, .028), .6)
    hek(w, (.26, .47, .67, .89, 1.09, 1.30), .845)
    w.bewaar("noord_3", 1.1)


def noord_4():
    """Heuvels met een lichte strook water, draperie van links (152535 en een streepje op 152534). Grotendeels ingevuld."""
    w = Doek(1.90, zaad=14)
    w.lucht(1.98, kleuren=((.050, .067, .087), (.115, .137, .145), (.32, .28, .195)))
    heuvel = [(0, 2.13), (.35, 2.10), (.8, 2.02), (1.2, 1.96), (1.6, 1.93), (1.9, 1.98)]
    w.vlek([(0, 1.0), *heuvel, (1.9, 1.0)], (.050, .058, .046), (.055, .060, .030))
    w.vlek([(0, 1.84), (.7, 1.90), (1.4, 1.88), (1.9, 1.84), (1.9, 1.76), (1.1, 1.80), (0, 1.74)], (.105, .110, .065), ruw=.010)
    bos(w, 0, 1.9, 1.76, 1.98, 260, (.052, .060, .034), .028, heuvel)
    w.vlek([(.35, 1.60), (.9, 1.655), (1.5, 1.64), (1.9, 1.60), (1.9, 1.54), (1.2, 1.555), (.35, 1.54)], (.23, .25, .235), ruw=.006, korrel=.15)
    w.vlek([(0, 1.0), (0, 1.34), (.7, 1.36), (1.4, 1.33), (1.9, 1.30), (1.9, .8), (0, .8)], (.22, .245, .235), (.30, .335, .32), ruw=.006, korrel=.16)
    bos(w, 0, 1.9, 1.38, 1.54, 330, (.050, .058, .024), .03)
    w.vlek([(0, 0), (0, .95), (1.9, .95), (1.9, 0)], (.17, .19, .18), ruw=.004, korrel=.18)
    rimpels(w, 70, (0, 1.9, .1, 1.3), WATER_DIEP, .13)
    w.toets(1800, (0, w.b, .1, 1.95), .05, .010, .10)
    w.vervaag(1.6)
    hek(w, (1.36, 1.575, 1.79), .885)
    doek(w, [(0, .90), (1.66, .90), *[tuple(q) for q in vloeiend([(1.66, .90), (1.58, .72), (1.46, .53), (1.31, .33), (1.10, .175), (.80, .10), (.4, .085), (0, .08)])]],
         [([(1.55, .89), (1.43, .74), (1.30, .55), (1.17, .38), (1.03, .24), (.85, .15)], .020),
          ([(1.44, .88), (1.25, .79), (1.0, .70), (.70, .66), (.38, .72), (.06, .85)], .022),
          ([(1.34, .84), (1.12, .64), (.85, .51), (.55, .52), (.3, .62), (.05, .78)], .024),
          ([(1.12, .46), (.90, .37), (.68, .36), (.42, .45), (.10, .66)], .018),
          ([(.95, .25), (.68, .22), (.42, .28), (.04, .52)], .020)], ROOD, ROOD_LICHT, ROOD_DIEP)
    w.bewaar("noord_4", 1.2)


def zuid_1():
    """Donkere draperie met daarboven een leunende figuur (F65730, rechter twee derde; de rest ingevuld)."""
    w = Doek(1.65, zaad=21)
    w.lucht(1.72, kleuren=((.060, .082, .108), (.105, .128, .142), (.26, .225, .15)))
    heuvel = [(0, 1.86), (.4, 1.80), (.9, 1.72), (1.65, 1.70)]
    w.vlek([(0, 1.1), *heuvel, (1.65, 1.1)], (.045, .052, .040), (.040, .046, .024))
    bos(w, 0, 1.65, 1.45, 1.78, 380, (.052, .060, .034), .030, heuvel)
    w.vlek([(0, 0), (0, 1.42), (.8, 1.40), (1.65, 1.42), (1.65, 0)], (.080, .092, .080), (.115, .125, .10), ruw=.006, korrel=.25)
    rimpels(w, 60, (0, 1.65, .95, 1.4), (.055, .062, .055), .18)
    w.toets(1800, (0, w.b, .9, 1.75), .05, .010, .10)
    w.vervaag(1.6)
    doek(w, [(0, .95), (1.65, .95), (1.65, .05), (0, .05)],
         [([(.05, .90), (.40, .87), (.72, .82), (.97, .61), (1.09, .57), (1.26, .64), (1.51, .84)], .022),
          ([(.10, .80), (.40, .66), (.70, .55), (.90, .45), (1.10, .41), (1.35, .50), (1.58, .72)], .020),
          ([(.05, .60), (.35, .42), (.70, .30), (1.05, .26), (1.35, .33), (1.60, .52)], .022),
          ([(.15, .34), (.50, .19), (.95, .14), (1.35, .19), (1.60, .32)], .018)], ROOD, ROOD_LICHT, ROOD_DIEP)
    w.lijn([(0, .955), (1.65, .955)], .014, ROOD_LICHT, recht=True)
    w.lijn([(0, .065), (1.65, .065)], .05, (.030, .026, .020), recht=True)
    figuur(w, 1.32, .95, (.165, .145, .115), .235, (.040, .036, .032))
    w.bewaar("zuid_1", 1.15)


def zuid_2():
    """De rivier tussen zuid_1 en zuid_3. Op geen foto te zien, op een hoekje gras na: ingevuld."""
    w = Doek(1.53, zaad=22)
    w.lucht(1.70, kleuren=((.060, .082, .108), (.105, .128, .142), (.27, .235, .155)))
    w.vlek([(0, 1.4), (0, 1.72), (.5, 1.70), (1.0, 1.72), (1.53, 1.69), (1.53, 1.4)], (.055, .065, .058), (.045, .052, .030))
    bos(w, 0, 1.53, 1.50, 1.66, 280, (.055, .063, .038), .022, [(0, 1.70), (1.53, 1.68)])
    w.vlek([(0, 0), (0, 1.50), (.7, 1.48), (1.53, 1.46), (1.53, 0)], (.17, .19, .18), (.25, .275, .26), ruw=.004, korrel=.16)
    rimpels(w, 110, (0, 1.53, .1, 1.45), (.12, .14, .135), .18)
    w.vlek([(.2, 1.30), (.6, 1.33), (1.05, 1.30), (.6, 1.28)], (.045, .050, .030), ruw=.005)
    w.toets(1800, (0, w.b, .1, 1.7), .05, .010, .10)
    w.vervaag(1.6)
    hek(w, (.24, .46, .67, .88, 1.09, 1.31))
    gras(w, (0, 1.53, .02, .24), 230)
    w.bewaar("zuid_2", 1.25)


def zuid_3():
    """Ronde toren op een begroeide hoogte aan de rivier; gras voor de balustrade (F65730)."""
    w = Doek(1.53, zaad=23)
    w.lucht(1.72, kleuren=((.072, .098, .125), (.115, .140, .150), (.25, .22, .155)))
    toren = [(.845, 1.78), (.850, 2.02), (.828, 2.045), (.832, 2.095), (.86, 2.108), (.975, 2.108), (1.003, 2.095), (1.006, 2.045), (.985, 2.02), (.990, 1.78)]
    w.vlek(toren, (.042, .036, .029), ruw=.002, zacht=.8)
    w.vlek([(.845, 1.78), (.850, 2.02), (.832, 2.045), (.836, 2.09), (.88, 2.10), (.89, 1.78)], (.066, .056, .043), ruw=.002)
    w.lijn([(.832, 2.04), (.92, 2.032), (1.003, 2.04)], .010, (.020, .016, .012), .3)
    w.lijn([(.925, 1.93), (.925, 1.965)], .012, (.012, .010, .008), recht=True)
    w.vlek([(0, 1.4), (0, 1.69), (.40, 1.695), (.55, 1.74), (.55, 1.4)], (.040, .048, .040), (.030, .036, .020))
    w.vlek([(0, 0), (0, 1.46), (.6, 1.45), (1.53, 1.45), (1.53, 0)], (.19, .21, .195), (.25, .27, .25), ruw=.004, korrel=.15)
    w.vlek([(.13, 1.33), (.16, 1.375), (.42, 1.395), (.50, 1.35), (.42, 1.31), (.20, 1.31)], (.045, .048, .032), ruw=.005)
    w.lijn([(.08, 1.175), (.25, 1.165), (.55, 1.18)], .022, (.050, .052, .036), .5)
    w.vlek([(.40, 1.70), (.52, 1.76), (.62, 1.83), (.76, 1.80), (.90, 1.83), (1.02, 1.81), (1.10, 1.895), (1.25, 1.93), (1.40, 1.985), (1.53, 1.99),
            (1.53, .87), (.86, .90), (.75, 1.03), (.60, 1.12), (.52, 1.25), (.42, 1.40), (.37, 1.55)], (.028, .033, .017), (.022, .025, .012), ruw=.009)
    bos(w, .42, .82, 1.15, 1.74, 460, (.080, .090, .050), .026)
    bos(w, .80, 1.50, .98, 1.88, 420, (.038, .045, .020), .032)
    w.vlek([(.77, 1.655), (.78, 1.685), (1.0, 1.68), (1.0, 1.65)], (.105, .095, .068), ruw=.003)
    w.vlek([(1.065, 1.665), (1.07, 1.71), (1.17, 1.71), (1.17, 1.665)], (.14, .125, .09), ruw=.003)
    w.vlek([(.90, 1.20), (.93, 1.27), (1.14, 1.26), (1.17, 1.20)], (.008, .007, .005), ruw=.004)
    for u in (1.0, 1.07, 1.15):
        w.vlek([(u-.022, 1.14), (u, 1.175), (u+.022, 1.14)], (.09, .08, .05), ruw=.004)
    rimpels(w, 40, (0, .7, .95, 1.4), (.14, .16, .15), .15)
    for h, a, b in ((.78, .62, 1.25), (.59, .42, 1.30), (.55, .62, 1.05), (.42, .45, 1.0), (.33, .65, 1.2)):
        w.lijn([(a, h), ((a+b)/2, h+.012), (b, h-.004)], .018, (.075, .080, .060), .8)
    w.vlek([(1.36, .42), (1.33, .60), (1.38, .80), (1.53, .84), (1.53, .20), (1.44, .25)], (.026, .030, .016), ruw=.012)
    w.toets(1800, (0, w.b, .1, 1.9), .05, .010, .10)
    w.vervaag(1.6)
    w.lijn([(0, .90), (.40, .902), (.84, .908)], .014, (.33, .33, .29), recht=True)
    hek(w, (.247, .466, .684, .90, 1.125, 1.34), .865, dik=.027)
    w.vlek([(0, 0), (0, .12), (.4, .10), (.9, .11), (1.53, .16), (1.53, 0)], (.030, .035, .020), ruw=.010)
    gras(w, (0, 1.53, .06, .29), 260, (.040, .048, .022))
    w.bewaar("zuid_3", 1.3)


def zuid_4():
    """Bomen boven een vlak land, een figuur op de rug gezien en een draperie (F65730; het linker derde ingevuld)."""
    w = Doek(1.90, zaad=24)
    w.lucht(1.75, kleuren=((.050, .067, .085), (.090, .107, .113), (.20, .18, .128)))
    w.vlek([(0, 1.5), (0, 1.76), (.3, 1.75), (.58, 1.78), (.67, 1.93), (.75, 1.96), (.82, 2.12), (.95, 2.21), (1.035, 2.22), (1.06, 2.375), (1.12, 2.41),
            (1.28, 2.44), (1.45, 2.58), (1.62, 2.60), (1.78, 2.72), (1.90, 2.74), (1.90, 1.5)], (.022, .028, .014), (.028, .032, .016), ruw=.014)
    bos(w, .75, 1.9, 1.80, 2.38, 520, (.036, .044, .019), .04)
    w.vlek([(0, .8), (0, 1.77), (.6, 1.77), (1.2, 1.72), (1.9, 1.74), (1.9, .8)], (.036, .040, .022), (.065, .070, .042), ruw=.008)
    for h, k in ((1.65, .8), (1.50, 1.7), (1.46, 1.9), (1.36, 1.0), (1.22, 1.4), (1.08, 1.7), (.98, 1.5)):
        w.lijn([(0, h), (.6, h-.01), (1.2, h+.012), (1.9, h+.02)], .035, tuple(v*k for v in (.055, .060, .036)), .3)
    w.toets(2200, (0, w.b, .9, 1.75), .10, .010, .22, .02, .08)
    # lichte takken, waaiervormig uit een punt
    for u, h, d in ((.88, 1.94, .012), (.93, 1.97, .014), (1.0, 2.0, .022), (1.06, 1.99, .016), (1.13, 1.98, .014), (1.20, 1.95, .010)):
        w.lijn([(1.0, 1.78), ((1.0+u)/2+.005, (1.78+h)/2-.01), (u, h)], d, (.17, .16, .12), .5)
    bos(w, .92, 1.22, 1.90, 2.0, 40, (.20, .19, .14), .014)
    hek(w, (1.75,), .85, van=1.62)
    w.vlek([(1.64, .10), (1.66, .80), (1.9, .80), (1.9, .10)], (.080, .085, .066), ruw=.004)
    hek(w, (1.80,), .85, van=1.62)
    doek(w, [(0, .86), (.6, .855), (1.2, .86), (1.70, .875), (1.68, .60), (1.66, .30), (1.62, .06), (0, .06)],
         [([(.05, .80), (.35, .74), (.63, .735), (.97, .65), (1.42, .71), (1.66, .83)], .020),
          ([(.05, .66), (.35, .60), (.64, .57), (1.03, .45), (1.32, .57), (1.60, .78)], .022),
          ([(.10, .52), (.45, .50), (.72, .49), (1.0, .35), (1.22, .37), (1.47, .54), (1.68, .80)], .024),
          ([(.12, .34), (.45, .34), (.75, .30), (.97, .215), (1.22, .21), (1.48, .33), (1.66, .56)], .018)], tuple(v*.6 for v in ROOD), tuple(v*.55 for v in ROOD_LICHT), ROOD_DIEP)
    w.lijn([(0, .865), (.8, .862), (1.68, .885)], .018, tuple(v*.6 for v in ROOD_LICHT), recht=True)
    figuur(w, 1.485, .865, (.29, .27, .22), .20, hoed=True, rug=True)
    w.bewaar("zuid_4", 1.75)


def wapen():
    """Gekroonde dubbele adelaar met hartschild, tussen krullen, planten en bandwerk (F65729).
    De linkerhelft is van de foto overgenomen op een raster van 0,1 m en daarna gespiegeld, zoals het origineel."""
    w = Doek(1.577, 4.26, zaad=31)
    w.im.paste(Image.fromarray(srgb(np.array((.47, .42, .325))*np.exp(.11*w.ruis)[:, :, None]).astype(np.uint8)))
    m, bruin, inkt, wit = w.b/2+.008, (.29, .235, .155), (.095, .068, .045), (.62, .57, .47)
    zand, aar, glans, omtrek = (.39, .33, .235), (.285, .225, .145), (.43, .365, .265), (.165, .125, .082)

    def pen(p, dik, kleur=aar, taps=.25, rand=.008, om=omtrek):
        """Streek met een donkere omtrek en een lichte rug, zoals het lijstwerk is geschaduwd."""
        w.lijn(p, dik+rand, om, taps)
        w.lijn(p, dik-rand*.4, kleur, taps)
        w.lijn([(u+.004, h+dik*.16) for u, h in p], dik*.16, tuple(.5*a+.5*b for a, b in zip(kleur, glans)), .7)

    def krul(u, h, r, draai, begin, toeren=1.6, dik=.022, kleur=bruin):
        p = [(u+r*(1-.86*t)*cos(begin+draai*2*pi*toeren*t), h+r*(1-.86*t)*sin(begin+draai*2*pi*toeren*t)) for t in np.linspace(0, 1, 40)]
        w.lijn(p, dik, kleur, .35, True)

    def ring(u, h, r):
        w.bol(u, h, r, inkt)
        w.bol(u, h, r*.62, wit)
        w.bol(u, h, r*.25, inkt)

    def loof(p, dik, n, lob, kleur=bruin, om=inkt):
        """Blad: een nerf met lobben aan weerszijden, die naar de punt kleiner worden."""
        q = vloeiend(p, 12)
        for i in range(n):
            k = int((i+.6)/n*(len(q)-2))
            a, r = q[k], np.array(q[k+1])-np.array(q[k])
            r = r/max(1e-9, float(np.hypot(*r)))
            l = lob*(1-.65*i/n)
            for s in (-1, 1):
                e = np.array(a)+r*l*.8+np.array((-r[1], r[0]))*s*l
                w.lijn([a, (np.array(a)+e)/2+r*l*.12, e], l*.62, om, .55)
                w.lijn([a, (np.array(a)+e)/2+r*l*.12, e], l*.36, kleur, .55)
        w.lijn(p, dik, om, .6)

    # --- lijst en bandwerk langs de rand ---
    w.lijn([(.014, .05), (.014, 2.95)], .014, bruin, recht=True)
    w.lijn([(.014, 3.27), (.014, 3.95)], .014, inkt, recht=True)
    w.lijn([(0, .010), (m, .010)], .016, bruin, recht=True)
    w.lijn([(.014, 3.27), (.07, 3.22), (.14, 3.19), (.143, 3.10)], .013, inkt, recht=True)
    w.vlek([(0, 3.58), (.05, 3.55), (.10, 3.51), (.142, 3.45), (.136, 3.38), (.07, 3.42), (0, 3.47)], bruin, inkt, ruw=.003)
    w.vlek([(0, 2.225), (.10, 2.215), (.165, 2.16), (.182, 2.06), (.165, 1.97), (.138, 1.90), (.13, 1.75), (.075, 1.76), (.05, 1.83), (0, 1.85)], zand, bruin, ruw=.003)
    w.lijn([(0, 2.225), (.10, 2.213), (.165, 2.16), (.182, 2.06), (.165, 1.97), (.138, 1.90), (.13, 1.75)], .013, inkt)
    krul(.075, 2.135, .072, 1, 1.5, 1.7, .024, inkt)
    for u, h, r in ((.106, 1.988, .034), (.044, 1.90, .032), (.094, 1.842, .021)):
        ring(u, h, r)
    for u, h, r in ((.090, 1.78, .018), (.106, 1.66, .021), (.125, 2.445, .020), (.094, 1.262, .018)):
        w.bol(u, h, r, inkt)
    w.vlek([(0, 1.63), (.06, 1.575), (.138, 1.54), (.138, 1.385), (.08, 1.36), (0, 1.33)], bruin, inkt, ruw=.003)
    w.lijn([(.03, 1.56), (.10, 1.52), (.11, 1.41), (.04, 1.38)], .010, zand)
    w.lijn([(.238, 1.74), (.256, 1.60), (.254, 1.54), (.222, 1.50), (.226, 1.40), (.250, 1.325), (.205, 1.285), (.163, 1.256)], .012, bruin, .3)

    # --- boven: krullen onder de boog, en de pluim op de kroon ---
    krul(.355, 3.785, .125, -1, 2.55, 1.75, .030, bruin)
    w.lijn([(.255, 3.80), (.245, 3.88), (.29, 3.955), (.36, 3.99)], .034, bruin, .5)
    w.lijn([(.185, 3.69), (.24, 3.735), (.255, 3.80)], .030, inkt, .5)
    w.lijn([(.10, 3.83), (.16, 3.76), (.21, 3.69), (.30, 3.665)], .016, bruin, .4)
    w.lijn([(.525, 3.885), (.62, 3.885), (.71, 3.905), (m, 3.955)], .026, inkt, .4)
    w.lijn([(.665, 4.05), (.640, 4.005), (.652, 3.945), (.61, 3.895)], .022, inkt, .4)
    w.lijn([(.55, 3.968), (.60, 3.966), (.65, 3.962)], .014, inkt, .5)
    w.lijn([(.57, 4.09), (.66, 4.10), (m, 4.075)], .016, bruin, .4)
    for p, n, lob in (([(.70, 3.50), (.69, 3.58), (.655, 3.665)], 5, .040), ([(.68, 3.485), (.60, 3.53), (.53, 3.555)], 5, .036), ([(.58, 3.49), (.50, 3.525), (.41, 3.535)], 5, .030)):
        loof(p, .016, n, lob)
    loof([(m, 3.46), (m, 3.60), (m, 3.745)], .018, 7, .046)
    for u, d in ((.40, .045), (.455, .055), (.515, .060), (.575, .060), (.635, .055)):       # lobben onder de arm
        krul(u, 3.405, d*.62, 1, 1.2, .9, .011, inkt)
    pen([(.72, 3.455), (.62, 3.475), (.50, 3.482), (.40, 3.474), (.318, 3.432), (.284, 3.375), (.308, 3.332), (.345, 3.345), (.343, 3.375)], .044, (.13, .095, .062), .30, .010, inkt)
    w.vlek([(.70, 3.45), (.735, 3.405), (.70, 3.36), (.735, 3.325), (m, 3.32), (m, 3.45)], bruin, zand, ruw=.002)
    w.lijn([(.705, 3.385), (m, 3.383)], .030, inkt)
    w.lijn([(.735, 3.425), (m, 3.428)], .012, wit)
    w.lijn([(.665, 3.325), (.71, 3.355), (.74, 3.33)], .016, inkt, .5)

    # --- plant op de zijkant ---
    loof([(.148, 2.83), (.20, 2.955), (.29, 3.055), (.42, 3.125)], .026, 7, .046)
    loof([(.155, 2.80), (.25, 2.853), (.40, 2.878)], .017, 7, .042)
    loof([(.140, 2.84), (.110, 2.95), (.065, 3.08)], .016, 6, .036)
    loof([(.143, 2.84), (.138, 2.96), (.126, 3.085)], .014, 5, .026)
    w.lijn([(.146, 2.86), (.143, 2.76), (.136, 2.66)], .020, inkt, .3)
    for u, h, r in ((.27, 2.925, .022), (.235, 2.90, .015), (.045, 2.985, .016), (.075, 2.80, .014)):
        w.bol(u, h, r, inkt)

    # --- onder het schild: ranken, palmen en de voluten ---
    w.vlek([(0, 1.03), (.055, 1.14), (.128, 1.206), (.128, 1.09), (.07, 1.05)], zand, bruin, ruw=.003)
    w.lijn([(0, 1.03), (.055, 1.14), (.128, 1.206)], .010, omtrek)
    loof([(.250, 1.13), (.255, 1.19), (.275, 1.265)], .030, 5, .036)
    w.lijn([(.075, .93), (.098, 1.012), (.163, 1.046), (.262, 1.042)], .022, omtrek, .3)
    w.bol(.266, 1.043, .021, omtrek)
    krul(.150, .985, .046, -1, 1.6, 1.1, .014)
    w.lijn([(.30, 1.09), (.352, 1.045), (.355, .985), (.322, .93)], .014, bruin, .5)
    for p in ([(.29, .69), (.27, .75), (.225, .785)], [(.29, .70), (.305, .75), (.30, .80)], [(.29, .70), (.37, .765), (.475, .785)], [(.29, .695), (.37, .72), (.45, .715)],
              [(.29, .69), (.375, .685), (.435, .625)], [(.29, .685), (.34, .645), (.385, .60)], [(.285, .69), (.30, .63), (.345, .575)], [(.28, .69), (.215, .71), (.172, .64)]):
        pen(p, .020, bruin, .7, .007)
    w.lijn([(.285, .70), (.255, .61), (.256, .52)], .018, omtrek, .3)
    for p in ([(.135, .70), (.10, .75), (.045, .755)], [(.135, .70), (.12, .77), (.09, .81)], [(.135, .70), (.07, .70), (.02, .665)], [(.135, .69), (.10, .64), (.05, .605)], [(.14, .69), (.135, .62), (.11, .56)]):
        pen(p, .018, bruin, .7, .007)
    w.vlek([(.02, .53), (.19, .43), (.245, .395), (.215, .31), (.12, .34), (.02, .42)], wit, zand, ruw=.003)
    w.lijn([(0, .54), (.10, .475), (.19, .425), (.25, .40)], .020, omtrek, .3)
    w.lijn([(0, .425), (.07, .37), (.14, .325)], .018, omtrek, .4)
    w.vlek([(.262, .42), (.362, .552), (.432, .525), (.40, .45), (.385, .38)], bruin, zand, ruw=.003)
    w.vlek([(.44, .46), (.505, .43), (.52, .33), (.49, .33), (.47, .40)], bruin, zand, ruw=.003)
    # de voluut: een lichte band die zich oprolt, in een donker vlak
    w.vlek([(.17, .25), (.20, .36), (.29, .405), (.40, .385), (.47, .30), (.56, .24), (.60, .33), (.62, .45), (.682, .45), (.665, .31), (.60, .195), (.52, .10), (.38, .075), (.24, .09), (.17, .15)], bruin, zand, ruw=.003)
    spiraal = [(.335+(.118-.100*t)*cos(3.35-2*pi*2.35*t), .245+(.118-.100*t)*sin(3.35-2*pi*2.35*t)) for t in np.linspace(0, 1, 70)]
    w.lijn(spiraal, .022, wit, recht=True)
    w.lijn([(.219, .235), (.25, .165), (.34, .125), (.45, .15), (.535, .235), (.585, .34), (.618, .44)], .020, wit, .2)
    w.vlek([(.0, .30), (.055, .27), (.095, .22), (.06, .17), (0, .16)], bruin, zand, ruw=.004)
    w.lijn([(.03, .10), (.12, .075), (.22, .055)], .016, bruin, .5)
    krul(.735, .105, .045, 1, .3, 1.1, .018, omtrek)

    # --- voetstuk onder de punt van het schild ---
    w.vlek([(.585, 1.13), (.64, 1.09), (.71, 1.045), (m, 1.02), (m, .80), (.75, .805), (.69, .775), (.63, .81), (.665, .90), (.66, 1.0)], zand, (.33, .26, .16), ruw=.002)
    w.lijn([(.59, 1.11), (.625, 1.06), (.675, 1.02), (.695, .955), (.672, .885), (.625, .845), (.565, .855), (.537, .905), (.565, .945), (.605, .93), (.60, .895)], .026, omtrek, .3)
    w.lijn([(.545, .835), (.61, .80), (.685, .775), (.745, .808), (m, .822)], .032, omtrek, .3)
    w.lijn([(.71, 1.0), (.75, .985), (m, .98)], .010, bruin)

    # --- schild en de linkerhelft van de adelaar ---
    kant = [tuple(q) for q in vloeiend([(.199, 2.495), (.197, 2.35), (.200, 2.225), (.207, 2.10), (.231, 1.90), (.269, 1.725), (.3125, 1.5625), (.3875, 1.40), (.50, 1.2375), (.5875, 1.135), (.68, 1.065), (m, 1.022)])]
    w.vlek([*kant, (m, 2.495)], (.45, .40, .305), (.55, .495, .385), ruw=0, korrel=.10)
    w.lijn(kant, .017, omtrek, recht=True)
    w.lijn([(.199, 2.495), (m, 2.495)], .010, omtrek, recht=True)
    # slagpennen van boven naar onder; de onderste hangen bijna recht omlaag
    for p, d in (([(.46, 2.215), (.375, 2.30), (.320, 2.39), (.303, 2.485)], .066), ([(.46, 2.20), (.37, 2.215), (.29, 2.245), (.232, 2.305)], .050),
                 ([(.46, 2.15), (.38, 2.155), (.31, 2.145), (.240, 2.137)], .052), ([(.46, 2.09), (.39, 2.075), (.32, 2.045), (.248, 2.048)], .052),
                 ([(.47, 2.05), (.41, 2.0), (.345, 1.94), (.265, 1.922)], .054), ([(.48, 2.01), (.435, 1.94), (.385, 1.845), (.298, 1.792)], .058),
                 ([(.50, 1.98), (.468, 1.86), (.462, 1.72), (.412, 1.638), (.338, 1.610)], .064), ([(.54, 1.95), (.508, 1.80), (.505, 1.62), (.475, 1.50), (.392, 1.448)], .066),
                 ([(.58, 1.92), (.560, 1.75), (.562, 1.58), (.515, 1.43)], .040), ([(.61, 1.88), (.603, 1.72), (.605, 1.50), (.592, 1.35)], .030)):
        pen(p, d, taps=.12)
    w.vlek([(.425, 2.02), (.44, 2.13), (.465, 2.225), (.515, 2.19), (.468, 2.135), (.442, 2.075), (.50, 2.012), (.56, 1.998), (.615, 2.025), (.65, 2.10), (m, 2.115),
            (m, 1.60), (.67, 1.62), (.625, 1.70), (.59, 1.84), (.50, 1.86), (.44, 1.93)], aar, ruw=.002)
    # hals en kop: snavel naar buiten, een kuifveer naar het midden
    kop = [(.418, 2.362), (.440, 2.408), (.468, 2.440), (.515, 2.468), (.553, 2.428), (.60, 2.412), (.712, 2.402), (.675, 2.368), (.725, 2.312), (.763, 2.21), (m, 2.105),
           (.648, 2.09), (.645, 2.212), (.602, 2.302), (.538, 2.355), (.468, 2.343), (.440, 2.345)]
    w.vlek(kop, aar, ruw=.001)
    w.lijn([*kop[:10], (m, 2.108)], .010, omtrek, recht=True)
    w.lijn([(.50, 2.012), (.56, 1.998), (.615, 2.025), (.648, 2.09), (.645, 2.212), (.602, 2.302), (.538, 2.355), (.468, 2.343), (.418, 2.362)], .010, omtrek)
    w.lijn([(.515, 2.19), (.468, 2.135), (.442, 2.075), (.50, 2.012)], .010, omtrek)
    w.lijn([(.430, 2.375), (.475, 2.385), (.505, 2.375)], .006, omtrek)
    w.bol(.492, 2.418, .012, wit)
    w.bol(.492, 2.418, .006, omtrek)
    for h in (2.31, 2.25, 2.19, 2.13, 2.07):                       # veren in de hals
        w.lijn([(.665+(2.31-h)*.10, h+.02), (.690+(2.31-h)*.16, h-.01), (.715+(2.31-h)*.18, h+.02)], .007, glans, .5)
    # poot en staart
    w.lijn([(.690, 1.61), (.688, 1.54), (.715, 1.46)], .016, omtrek, .3)
    for p in ([(.60, 1.32), (.55, 1.305), (.50, 1.294)], [(.60, 1.31), (.555, 1.28), (.522, 1.243)], [(.60, 1.30), (.585, 1.255), (.572, 1.215)], [(.60, 1.31), (.62, 1.265), (.628, 1.218)]):
        w.lijn(p, .020, omtrek, .6)
    pen([(.755, 1.445), (.68, 1.415), (.638, 1.365), (.645, 1.325)], .030, taps=.4)
    pen([(.742, 1.42), (.690, 1.33), (.684, 1.25), (.705, 1.185)], .036, taps=.3)
    pen([(.772, 1.43), (.737, 1.33), (.738, 1.23), (.758, 1.165), (m, 1.142)], .032, taps=.1)
    w.vlek([(.742, 1.56), (.738, 1.47), (.755, 1.42), (m, 1.41), (m, 1.57)], aar, ruw=.002)

    # --- kroon: donkere kap, banden met parels, de mijter en onder de lichte linten ---
    w.vlek([(.25, 2.505), (.30, 2.56), (.385, 2.615), (.44, 2.60), (.485, 2.505)], (.62, .57, .45), wit, ruw=.003)
    w.lijn([(.42, 2.645), (.345, 2.60), (.275, 2.528)], .013, bruin, .4)
    kap = (.075, .046, .033)
    w.vlek([(.394, 2.65), (.405, 2.74), (.44, 2.812), (.51, 2.892), (.575, 2.98), (.60, 3.01), (m, 3.01), (m, 2.50), (.492, 2.502), (.445, 2.585)], kap, tuple(v*.8 for v in kap), ruw=.002)
    w.lijn([(.394, 2.65), (.405, 2.74), (.44, 2.812), (.51, 2.892), (.575, 2.98)], .012, inkt)
    loof([(.455, 2.67), (.495, 2.75), (.545, 2.85)], .010, 5, .036, (.15, .095, .062))
    w.vlek([(.575, 2.98), (.625, 3.04), (.68, 3.10), (.719, 3.21), (.719, 3.30), (m, 3.30), (m, 2.70), (.745, 2.70), (.64, 2.965)], (.50, .43, .30), ruw=.002)
    w.lijn([(.575, 2.98), (.625, 3.04), (.68, 3.10), (.719, 3.21), (.719, 3.30)], .020, inkt, .1)
    w.lijn([(.600, 2.985), (.645, 2.89), (.685, 2.79), (.706, 2.695)], .058, inkt, 0)
    for u, h in ((.578, 2.955), (.602, 2.915), (.630, 2.872), (.650, 2.825), (.668, 2.778), (.682, 2.735)):
        w.bol(u, h, .0135, wit)
    w.lijn([(.655, 2.965), (.700, 2.86), (.735, 2.76), (.748, 2.715)], .036, (.66, .60, .46), .1)
    w.vlek([(.668, 2.996), (m, 2.996), (m, 2.80), (.755, 2.85), (.705, 2.945)], inkt, ruw=.001)
    w.lijn([(.700, 2.965), (.745, 2.88)], .010, glans, .3)
    w.vlek([(.742, 3.02), (.748, 3.065), (m, 3.092), (m, 2.99), (.758, 2.99)], inkt, ruw=.001)
    w.vlek([(.748, 3.125), (.765, 3.155), (m, 3.165), (m, 3.10), (.765, 3.10)], bruin, ruw=.001)
    for laag, dik, kleur in ((2.665, .016, glans), (2.637, .030, inkt), (2.607, .015, glans), (2.570, .055, inkt), (2.560, .012, wit)):
        t = np.linspace(0, 1, 9)
        w.lijn([(.478+(m-.478)*v, laag-.066*(1-v)**1.9) for v in t], dik, kleur)
    for v in np.linspace(.06, 1, 9):
        w.bol(.478+(m-.478)*v, 2.637-.066*(1-v)**1.9, .0095, wit)
    w.spiegel()
    m = w.b/2

    # --- op de as: parels, knoppen en het hartschild met de klimmende leeuw ---
    for h in (2.96, 2.92, 2.882):
        w.bol(m, h, .014, wit)
    w.bol(m, .908, .028, inkt, .85)
    w.bol(m, .318, .042, inkt, .7)
    w.lijn([(m-.032, .300), (m, .292), (m+.032, .300)], .010, wit, .5)
    hart = [(m-.194, 1.938), (m+.194, 1.938), (m+.172, 1.775), (m+.122, 1.65), (m+.072, 1.602), (m, 1.560), (m-.072, 1.602), (m-.122, 1.65), (m-.172, 1.775)]
    w.vlek(hart, (.55, .495, .385), ruw=0, korrel=.08)
    w.lijn([*hart, hart[0]], .012, bruin, recht=True)
    leeuw = (.27, .175, .105)
    dier = [(-.028, 1.897), (-.052, 1.884), (-.080, 1.868), (-.074, 1.850), (-.050, 1.846), (-.058, 1.826), (-.116, 1.850), (-.130, 1.834), (-.076, 1.792), (-.122, 1.780), (-.124, 1.760),
            (-.056, 1.758), (-.018, 1.728), (-.062, 1.704), (-.072, 1.640), (-.028, 1.636), (-.034, 1.674), (.010, 1.682), (.022, 1.652), (.000, 1.614), (.052, 1.610), (.066, 1.664), (.078, 1.712),
            (.060, 1.770), (.050, 1.832), (.036, 1.880), (.004, 1.902)]
    dier = [(m+u, h) for u, h in dier]
    w.lijn([(m+.066, 1.700), (m+.120, 1.715), (m+.094, 1.790), (m+.126, 1.848)], .014, inkt, .2)
    w.bol(m+.128, 1.856, .016, inkt, 1.3)
    w.vlek(dier, leeuw, ruw=0)
    w.lijn([*dier, dier[0]], .007, inkt, recht=True)
    for a, b in (((.030, 1.885), (.012, 1.850)), ((.046, 1.850), (.014, 1.822)), ((.046, 1.815), (.004, 1.800)), ((-.004, 1.890), (-.012, 1.862))):       # manen
        w.lijn([(m+a[0], a[1]), (m+b[0], b[1])], .008, inkt, .4)
    w.bol(m-.044, 1.873, .005, inkt)
    w.lijn([(m+.040, 1.770), (m+.020, 1.730)], .010, glans, .5)
    w.vervaag(1.1)
    w.bewaar("wapen", mat=.02)


VAKKEN = (noord_1, noord_2, noord_3, noord_4, zuid_1, zuid_2, zuid_3, zuid_4, wapen)
if __name__ == "__main__":
    for vak in VAKKEN:
        if len(sys.argv) < 2 or vak.__name__ in sys.argv[1:]:
            vak()
