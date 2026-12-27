"""Rozetten in de hal: de grote en de kleine knop onder het gewelf en het roosje in de boogjes van de gaanderij.

Alle drie naar F65733 (1892). Assen van de knoppen: a langs de gordel, g in de lengte van de beuk, h omhoog, nul op de onderkant van de
rib. Bij het roosje loopt a langs de dikte van de muur en g naar het hart van de boog.

De knoppen zijn elk uit één massa gehakt. Een tabel geeft de straal van die massa per hoogte en hoek, afgelezen van de foto. Daarop ligt een
tekening, uitgerold op een cilinder, die er plooien, holten en boorgaten uit wegneemt. Getekend is een kwart: links en rechts zijn gelijk, en
voor en achter ook.
"""
import numpy as np

from ..perron.beeldhouw import Klei
from .blok import Blok
from .snijwerk import bewaar, veelhoek, voeg


def _trap(x, a, b):
    """0 bij a, 1 bij b, vloeiend ertussen."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _pool(P):
    """Afstand uit de as, hoek in graden en hoogte."""
    return np.hypot(P[..., 0], P[..., 1]), np.degrees(np.arctan2(P[..., 1], P[..., 0])), P[..., 2]


def _drie(x, steek):
    """Een bundel van drie ribben naast elkaar, op steek van elkaar; 0 tot 1."""
    q = x / steek
    return (0.5 + 0.5 * np.cos(2 * np.pi * q)) * (np.abs(q) < 1.5)


def _plek(hoek, straal, hoog):
    q = np.radians(hoek)
    return np.array([straal * np.cos(q), straal * np.sin(q), hoog])


def _ei(kl, hoek, straal, hoog, maat, k=0.004, weg=False):
    """Ellipsoïde op hoek en straal uit de as; maat = (naar buiten, opzij, omhoog)."""
    c, maat = _plek(hoek, straal, hoog), np.array(maat, float)
    co, si, m = np.cos(np.radians(hoek)), np.sin(np.radians(hoek)), max(maat) + k + 2 * kl.stap

    def d(P):
        x, y, z = np.moveaxis(P - c, -1, 0)
        q = np.stack([x * co + y * si, y * co - x * si, z], axis=-1) / maat
        a, b = np.linalg.norm(q, axis=-1), np.linalg.norm(q / maat, axis=-1)
        return np.where(b > 1e-9, a * (a - 1) / np.maximum(b, 1e-9), -min(maat))
    kl.vorm(c - m, c + m, d, k, weg)


def _op(punten, straal):
    """Punten (hoek in graden, hoogte) naar meters op de uitgerolde tekening."""
    return [(np.radians(q) * straal, h) for q, h in punten]


SCHELP_R = 0.22                              # de tekening van de schelp ligt op een cilinder met deze straal
# De dichte massa van de schelp in centimeters. Eerste kolom: hoogte onder de rib. Daarna de straal per hoek, van de gordel (0) naar de lengte van de beuk (90).
SCHELP_HOEK = (0, 11, 17, 24, 32, 40, 48, 56, 64, 73, 82, 90)
SCHELP = np.array([
    (6.0, 33.0, 33.0, 33.0, 33.0, 33.0, 33.0, 33.0, 33.0, 33.0, 33.0, 33.0, 33.0),
    (0.0, 32.5, 32.5, 32.5, 32.5, 32.5, 32.5, 32.4, 32.4, 32.3, 32.2, 32.2, 32.2),
    (-5.0, 31.8, 31.8, 31.8, 31.8, 31.8, 31.7, 31.6, 31.5, 31.3, 31.2, 31.2, 31.2),
    (-10.0, 31.2, 31.2, 31.2, 31.2, 31.1, 30.9, 30.6, 30.2, 29.7, 29.2, 28.9, 28.8),
    (-13.5, 30.3, 30.3, 30.3, 30.2, 30.1, 29.9, 29.4, 28.6, 27.6, 26.6, 26.0, 25.8),
    (-18.3, 27.4, 27.4, 27.3, 27.3, 27.2, 27.2, 27.0, 26.1, 24.7, 23.2, 22.2, 21.8),
    (-22.0, 24.3, 24.3, 24.2, 24.1, 24.0, 23.9, 23.8, 23.3, 22.4, 20.8, 19.8, 19.4),
    (-25.0, 21.8, 21.7, 21.6, 21.3, 21.2, 21.4, 21.3, 20.6, 19.4, 19.0, 18.8, 18.7),
    (-27.5, 20.3, 20.2, 19.9, 19.6, 19.6, 19.4, 18.9, 17.9, 17.0, 19.2, 20.0, 20.2),
    (-28.8, 19.9, 19.7, 19.3, 18.9, 18.7, 18.2, 17.5, 16.8, 16.1, 19.6, 20.6, 20.6),
    (-30.0, 19.8, 19.6, 18.9, 18.2, 17.7, 17.0, 16.4, 15.9, 15.4, 19.8, 20.6, 20.6),
    (-32.0, 20.0, 19.8, 18.8, 16.9, 16.1, 15.5, 15.2, 14.9, 14.7, 19.8, 20.6, 20.6),
    (-35.0, 20.5, 20.1, 18.4, 15.1, 14.2, 13.8, 13.6, 13.7, 14.0, 16.4, 17.0, 17.0),
    (-38.0, 20.4, 19.8, 17.2, 14.2, 13.6, 13.3, 13.2, 13.2, 13.0, 12.5, 12.0, 12.0),
    (-42.0, 18.7, 18.0, 14.9, 13.4, 13.2, 13.0, 13.0, 12.8, 12.3, 11.6, 11.2, 11.2),
    (-45.0, 16.6, 16.0, 13.7, 12.8, 12.6, 12.5, 12.5, 12.3, 11.8, 11.2, 10.8, 10.8),
    (-46.5, 14.4, 14.0, 12.4, 11.6, 11.5, 11.4, 11.4, 11.2, 10.8, 10.4, 10.0, 10.0)])[::-1] / 100


def _schelp():
    """Een kwart van de schelp, van de gordel (0 graden) tot de lengte van de beuk (90), uit de massa gehakt. Hoogte op de tekening = straal."""
    r = Blok((0, -0.465), (np.radians(90) * SCHELP_R, 0.10), 0.0010, 0.04)
    q, h = np.degrees(r.X / SCHELP_R), r.Y
    i, j = np.interp(h, SCHELP[:, 0], np.arange(len(SCHELP))), np.interp(q, SCHELP_HOEK, np.arange(len(SCHELP_HOEK)))
    a, b = np.minimum(i.astype(int), len(SCHELP) - 2), np.minimum(j.astype(int), len(SCHELP_HOEK) - 2)
    i, j, M = i - a, j - b, SCHELP[:, 1:]
    r.h = (M[a, b] * (1 - j) + M[a, b + 1] * j) * (1 - i) + (M[a + 1, b] * (1 - j) + M[a + 1, b + 1] * j) * i
    r.zacht(0.0045)
    op = lambda punten: _op(punten, SCHELP_R)

    def bundel(lijn, steek, hoog):
        """Rollen naast elkaar langs een lijn; steek = hart op hart langs de lijn."""
        d, t, _ = r._bij(op(lijn), [1.5 * v for v in steek])
        r.h += np.interp(t, np.linspace(0, 1, len(hoog)), hoog) * (0.5 + 0.5 * np.cos(3 * np.pi * d)) * (d < 1)

    # de schuine rib buigt over de knop naar de lengterichting en komt daar zijn spiegelbeeld tegen
    schuin = [(32, 0.10), (34.5, 0.04), (39.5, -0.05), (46, -0.125), (54, -0.190), (63.5, -0.238), (75, -0.264), (92, -0.271)]
    r.rug(op(schuin), [0.030, 0.028, 0.024], [0.004, 0.008, 0.007])
    # drie schuine sneden scheiden de lobben van de bladkrans; onderaan zijn ze diep en op de foto donker
    for lijn, breed, diep in (([(9.5, -0.110), (13.0, -0.180), (17.5, -0.234), (21.0, -0.262), (24.5, -0.291)], [0.0070, 0.0110, 0.0155, 0.0175, 0.0100], [0.003, 0.014, 0.031, 0.040, 0.014]),
                              ([(21.0, -0.110), (26.0, -0.185), (32.0, -0.242), (38.5, -0.270), (45.0, -0.293)], [0.0070, 0.0105, 0.0140, 0.0150, 0.0090], [0.003, 0.013, 0.025, 0.031, 0.012]),
                              ([(33.5, -0.060), (40.0, -0.140), (48.0, -0.202), (57.0, -0.241), (67.0, -0.274)], [0.0070, 0.0110, 0.0150, 0.0165, 0.0100], [0.004, 0.016, 0.030, 0.038, 0.014])):
        r.vouw(op(lijn), breed, diep)
    for lijn in ([(5.8, -0.120), (8.0, -0.200), (13.0, -0.290)], [(16.5, -0.120), (23.5, -0.210), (33.5, -0.292)], [(28.5, -0.100), (38.5, -0.200), (54.0, -0.288)]):       # elke lob bol, met een nerf
        r.rug(op(lijn), [0.014, 0.020, 0.018], [0.003, 0.010, 0.008])
        r.vouw(op(lijn), [0.0040, 0.0060, 0.0050], [0.002, 0.007, 0.004])
    bundel(schuin, [0.0125, 0.0115, 0.0100, 0.0095], [0.0050, 0.0055, 0.0055, 0.0045])
    # tussen de twee schuine ribben hangt een blad met staande plooien
    for a, b, diep in ((51.5, 55, 0.008), (57, 60, 0.015), (62.5, 65, 0.009), (68, 70.5, 0.017), (73.5, 75.2, 0.009), (79, 80, 0.016), (85, 85.5, 0.009)):
        r.vouw(op([(a, 0.085), ((a + b) / 2, -0.03), (b, -0.12), (b + 1.0, -0.185 - 0.0012 * (b - 60))]), [0.0080, 0.0120, 0.0110, 0.0060], [0.003, diep, diep, 0.004])
    # naast de gordelrib een spits blad dat tot op de schaal komt
    r.h += 0.0095 * _trap(r.binnen(op([(8.6, -0.322), (11.8, -0.345), (14.8, -0.380), (14.4, -0.425), (12.6, -0.452), (6.5, -0.455), (5.8, -0.400), (6.6, -0.350)])), -0.001, 0.007)
    r.vouw(op([(9.2, -0.345), (10.2, -0.385), (9.8, -0.440)]), [0.0030, 0.0050, 0.0050], [0.001, 0.004, 0.003])
    r.vouw(op([(5.2, -0.310), (5.0, -0.370), (5.2, -0.450)]), [0.0040, 0.0050, 0.0040], [0.003, 0.010, 0.006])
    r.h += 0.0035 * _drie(np.radians((q % 22.5) - 11.25) * 0.13, 0.0125) * _trap(h, -0.330, -0.410) * _trap(q, 27, 31)       # de hals: geribd, de bundels lopen door over de schaal
    # in de lengte van de beuk komt geen rib aan: daar staat het blad als een kap over een diepe holte, met een dubbele rand
    r.boor(op([(112, -0.300), (90, -0.298), (83.5, -0.301), (79.4, -0.314), (75.6, -0.335), (70.0, -0.352), (66.5, -0.364), (70, -0.385), (90, -0.392), (112, -0.385)]), 0.118, 0.004)
    r.boor(op([(112, -0.296), (90, -0.294), (84.0, -0.297), (80.2, -0.309), (78.0, -0.332), (78.5, -0.356), (90, -0.366), (112, -0.36)]), 0.062, 0.004)
    bundel([(92, -0.287), (83, -0.289), (78, -0.302), (74.0, -0.324), (68.5, -0.342), (61.5, -0.356), (54, -0.366)], [0.0090, 0.0090, 0.0085, 0.0070], [0.0060, 0.0065, 0.0065, 0.0010])
    r.klaar(0.0013)
    return r


@bewaar
def gewelfrozet(doel=34000):
    """Grote knop onder de kruin van een gordel, van boven naar beneden: een schelp, een ronde schaal en een kommetje met een korrelig hart.
    De gordel en de vier schuine ribben lopen over de schelp door. Ertussen hangt een krans van bladlobben, met een kap over een diepe holte
    aan de twee kanten waar geen rib aankomt. De schaal heeft een brede lip met zestien bundels van drie ribben, een scherpe kam en daarbinnen
    twaalf blaadjes. Omtrek en plooien zijn teruggerekend uit twee exemplaren op F65733. Die verschillen onderling tot 6 cm, zoals bij
    handwerk; het model houdt het midden."""
    kl = Klei((0, 0, -0.798), (0.364, 0.364, 0.300), 0.0026)           # tussen de gordels ligt het gewelf hoger dan in de kruin
    # een breed bord: buiten een bolle lip, op 17 cm uit het hart een scherpe kam, en daarbinnen een flauwe holte naar het kommetje
    schotel = [(0, -0.36), (0.086, -0.36), (0.087, -0.405), (0.100, -0.430), (0.130, -0.453), (0.166, -0.480), (0.202, -0.510), (0.227, -0.535), (0.238, -0.552),
               (0.236, -0.564), (0.226, -0.575), (0.208, -0.584), (0.190, -0.589), (0.177, -0.593), (0.171, -0.593), (0.167, -0.587), (0.157, -0.582), (0.140, -0.579), (0.120, -0.580),
               (0.101, -0.588), (0.084, -0.601), (0.071, -0.618), (0.063, -0.640), (0.060, -0.66), (0, -0.66)]
    kom = [(0, -0.63), (0.060, -0.63), (0.069, -0.654), (0.086, -0.673), (0.101, -0.693), (0.110, -0.713), (0.117, -0.727), (0.114, -0.737), (0.104, -0.740),
           (0.095, -0.734), (0.088, -0.722), (0.080, -0.718), (0.072, -0.726), (0.065, -0.739), (0.052, -0.748), (0.028, -0.754), (0, -0.756)]
    tek = _schelp()

    def schelp(P):
        r, t, h = _pool(P)
        rib = 0.0055 * _drie(r * np.radians(t), 0.0145) * _trap(h, -0.465, -0.445)                 # de gordelrib loopt met drie rollen door tot op de schaal
        return (r - rib - tek.op(np.radians(np.clip(t, 0, 90)) * SCHELP_R, np.clip(h, -0.4649, 0.0999))) * 0.62

    def schaal(P):
        r, t, h = _pool(P)
        q = (t % 22.5) - 11.25                                         # zestien bundels van drie, van de hals over de lip
        steek = np.minimum(0.0145 / np.maximum(r, 0.02), np.radians(4.6))
        s = np.radians(q) / steek
        lip = _trap(r, 0.168, 0.182)
        d = veelhoek(r, h, schotel) - 0.0036 * _drie(np.radians(q), steek) * np.maximum(lip, h > -0.50) - 0.0014 * (0.5 + 0.5 * np.cos(2 * np.pi * s)) * (np.abs(s) >= 1.5) * lip
        # in de holte twaalf blaadjes van drie vingers, met een oog tussen twee blaadjes
        a, hol = np.abs((t % 30) - 15), _trap(r, 0.166, 0.158) * _trap(r, 0.066, 0.092) * _trap(h, -0.53, -0.56)
        vinger = 0.0020 * np.exp(-((a - 5) / 1.7) ** 2) * _trap(r, 0.085, 0.120)
        naad = 0.0030 * np.exp(-((15 - a) / 2.2) ** 2) + 0.0070 * np.exp(-((15 - a) * np.radians(1) * r / 0.0075) ** 2 - ((r - 0.120) / 0.012) ** 2)
        top = 0.0018 * _trap(r, 0.150 - 0.008 * _trap(a, 4, 6), 0.160 - 0.008 * _trap(a, 4, 6))    # ronde toppen vlak voor de kam
        return (d + (vinger + naad + top) * hol) * 0.80

    def beker(P):
        r, t, h = _pool(P)
        return (veelhoek(r, h, kom) - 0.0035 * np.abs(np.cos(np.radians(8 * t))) ** 0.8 * _trap(r, 0.080, 0.105)) * 0.88

    kl.vorm((0, 0, -0.465), (0.364, 0.364, 0.300), schelp, 0.004)
    _ei(kl, 90, 0.135, -0.305, (0.056, 0.036, 0.032), 0.004, weg=True)      # achter de rand loopt de holte omhoog
    kl.vorm((0, 0, -0.67), (0.26, 0.26, -0.35), schaal, 0.003)
    kl.vorm((0, 0, -0.795), (0.14, 0.14, -0.62), beker, 0.004)
    for straal, n, z in ((0, 1, -0.757), (0.0145, 8, -0.7565), (0.028, 12, -0.7545), (0.041, 20, -0.7515), (0.0545, 24, -0.7460)):       # korrelig hart
        for q in np.radians((np.arange(n) + 0.5) * 360 / n):
            if np.cos(q) > -0.2 and np.sin(q) > -0.2:
                kl.bol((straal * np.cos(q), straal * np.sin(q), z), (0.0062,) * 3, 0.0015)
    kl.strijk(0.25)
    kl.ook_g()
    return kl.gaas(doel, gelijk=False)


KNOP_R = 0.145                               # hetzelfde voor de kleine knop
# Zijn dichte massa: hoogte onder de rib, en de straal recht voor de krul (0 graden), bij het blad (13 tot 51) en bij de steel (72 tot 90).
KNOP = np.array([(0.012, .138, .138, .138), (-0.010, .130, .130, .130), (-0.035, .127, .127, .127), (-0.070, .128, .128, .127), (-0.110, .134, .147, .129), (-0.145, .143, .161, .142), (-0.165, .149, .167, .152),
                  (-0.200, .151, .163, .156), (-0.235, .149, .158, .154), (-0.260, .145, .154, .149), (-0.280, .137, .148, .141), (-0.300, .126, .131, .128), (-0.320, .118, .118, .116), (-0.345, .111, .104, .098),
                  (-0.360, .100, .094, .085), (-0.375, .088, .084, .077), (-0.395, .072, .072, .068), (-0.420, .055, .055, .055)])[::-1]
KAP = [(0, -0.186), (8, -0.180), (19, -0.179), (31, -0.173), (43, -0.173), (52, -0.180), (60, -0.191), (66, -0.206), (70, -0.225)]      # bovenrand van het omgekrulde blad: hoek, hoogte


def _knopmassa(q, h):
    voor, blad, steel = (np.interp(h, KNOP[:, 0], KNOP[:, i]) for i in (1, 2, 3))
    return voor + (blad - voor) * _trap(q, 0, 13) + (steel - blad) * _trap(q, 51, 72)


def _knopblad():
    """Een kwart van de knop, van de krul (0 graden) tot de steel (90): zoveel gaat er van de massa af."""
    r = Blok((0, -0.425), (np.radians(90) * KNOP_R, 0.012), 0.0008, -0.055)
    r.h[:] = 0
    q, h = np.degrees(r.X / KNOP_R), r.Y
    op = lambda punten: _op(punten, KNOP_R)
    # hals: twee diepe groeven in het midden, ondiepe opzij
    aan = _trap(h, -0.182, -0.160) * _trap(h, 0.006, -0.010)
    for hoek, breed, diep in ((37.3, 0.0060, 0.0130), (55.2, 0.0060, 0.0130), (20, 0.0080, 0.0050), (69, 0.0075, 0.0060), (81, 0.0060, 0.0035), (6, 0.0060, 0.0035)):
        x = np.clip(np.abs(np.radians(q - hoek)) * KNOP_R / breed, 0, 1)
        r.h -= diep * (1 - x * x) ** 1.2 * aan
    # de kap: boven de rand ligt de rug van het blad lager
    boven = h - np.interp(q, *np.array(KAP).T)
    r.h -= 0.0150 * _trap(boven, -0.001, 0.005) * _trap(boven, 0.070, 0.022) * _trap(q, 1, 6) * _trap(q, 72, 66)
    r.rug(op([(61, -0.196), (61.5, -0.222), (59, -0.243)]), [0.0170, 0.0170], [-0.0080] * 2)
    r.h -= 0.0085 * _trap(q, 20.5, 14) * _trap(h, -0.176, -0.190) * _trap(h, -0.292, -0.262)                                                               # het stuk tussen de twee bladeren
    r.wal(op([(21, -0.275), (19.5, -0.248), (20, -0.222), (23, -0.201), (31, -0.186), (40, -0.183), (46, -0.186), (51.4, -0.195), (54.6, -0.210), (54, -0.228), (50, -0.244), (43.7, -0.254), (38.3, -0.260), (35.2, -0.270), (35.2, -0.284), (38, -0.297)]),
          [0.0080, 0.0090, 0.0100, 0.0115, 0.0125, 0.0120, 0.0110, 0.0095, 0.0085, 0.0085, 0.0085, 0.0085, 0.0080, 0.0075, 0.0070, 0.0060], [0.000, 0.003, 0.005, 0.006, 0.0065, 0.0065, 0.0065, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.005, 0.004, 0.002], k=0.003, voet=-0.006)
    # twee holten; de rand ertussen draait van de ene om de andere heen
    r.boor(op([(27.5, -0.206), (33, -0.196), (41, -0.194), (48, -0.199), (51, -0.213), (49.5, -0.232), (44.5, -0.247), (38, -0.249), (32.6, -0.253), (28.8, -0.268), (26.5, -0.245)]), -0.026, 0.0035)
    r.boor(op([(28.5, -0.210), (33.5, -0.203), (38, -0.207), (38, -0.222), (35, -0.238), (31, -0.252), (28.5, -0.240)]), -0.048, 0.004)
    r.boor(op([(46.6, -0.257), (53.8, -0.250), (61, -0.251), (65.8, -0.262), (67.6, -0.276), (66.2, -0.292), (61.5, -0.306), (55, -0.317), (47.5, -0.314), (43.4, -0.302), (40, -0.287), (41, -0.267)]), -0.026, 0.0035)
    r.boor(op([(54, -0.262), (61, -0.261), (64.5, -0.274), (62.5, -0.291), (57, -0.306), (50, -0.311), (49, -0.297), (52, -0.281)]), -0.050, 0.005)
    r.vouw(op([(27.8, -0.235), (28.1, -0.252), (30.3, -0.270), (32.6, -0.288), (36.9, -0.303), (39.4, -0.322), (43.3, -0.340), (46, -0.357)]), [0.0060, 0.0080, 0.0072, 0.0055, 0.0058, 0.0072, 0.0080, 0.0070], [0.014, 0.030, 0.028, 0.017, 0.015, 0.020, 0.020, 0.008])
    # de steel: tussen het blad en de steel een diepe naad, dan drie ribben
    r.vouw(op([(67.5, -0.190), (70.8, -0.217), (73.0, -0.258), (75.2, -0.288), (74.5, -0.312)]), [0.0045, 0.0065, 0.0070, 0.0060, 0.0040], [0.014, 0.030, 0.034, 0.028, 0.010])
    r.vouw(op([(83, -0.150), (83, -0.200), (83.5, -0.250), (84, -0.300), (85, -0.316)]), [0.0040, 0.0050, 0.0050, 0.0050, 0.0040], [0.002, 0.007, 0.008, 0.008, 0.002])
    r.boor(op([(92, -0.319), (84, -0.321), (80.5, -0.330), (81.5, -0.342), (92, -0.349)]), -0.028, 0.004)                                                  # het hol onder de steel
    r.rug(op([(73, -0.318), (75, -0.340), (82, -0.357), (92, -0.361)]), [0.0100, 0.0100], [0.0080] * 2)                                                  # met een rand eronder
    r.berg(op([(60, -0.342)])[0], (0.032, 0.0200), 0.0090, k=0.006, voet=-0.002)                                                                         # punt van het blad
    # tussen de twee bladeren, en de rand van de krul
    r.vouw(op([(0, -0.165), (0, -0.200), (0, -0.240), (0, -0.282)]), [0.0050, 0.0080, 0.0100, 0.0130], [0.004, 0.018, 0.024, 0.026])
    d = r.binnen(op([(-20, -0.298), (-8, -0.290), (8, -0.290), (20, -0.298), (27.5, -0.311), (30, -0.334), (26, -0.358), (15, -0.374), (0, -0.378), (-15, -0.374), (-30, -0.334)]))
    r.h -= 0.0090 * _trap(d, -0.002, 0.006) * _trap(h, -0.375, -0.335)
    r.vouw(op([(-4, -0.287), (4, -0.287), (12, -0.290), (19, -0.296), (25, -0.306), (28.9, -0.321), (30.2, -0.339), (27.1, -0.358), (17.6, -0.373), (4, -0.383), (-4, -0.383)]), [0.0085, 0.0088, 0.0085, 0.0075, 0.0070], [0.020, 0.026, 0.024, 0.018, 0.014])
    r.klaar(0.0011)
    return r


def _krul():
    """De krul onder het blad, van voren: een bolle schijf met een groef die naar een diep oog links van het midden draait."""
    r = Blok((-0.09, -0.395), (0.09, -0.275), 0.0008, -0.040)
    r.h[:] = 0
    op = lambda p: [(0.0121 * x, -0.332 + 0.0092 * y) for x, y in p]
    r.vouw(op([(-5.4, 0.6), (-4.8, 2.2), (-3.2, 3.2), (-1.0, 3.2), (1.4, 2.7), (2.8, 1.0), (2.9, -1.2), (1.8, -3.0), (-0.4, -3.4), (-2.4, -2.4)]),
           [0.0070, 0.0085, 0.0085, 0.0085, 0.0070, 0.0065, 0.0070, 0.0085, 0.0080, 0.0075], [0.014, 0.020, 0.020, 0.020, 0.011, 0.008, 0.012, 0.020, 0.016, 0.014])
    for (x, y), m, diep in (((-1.9, -0.5), (0.0175, 0.0155), -0.040), ((-5.1, 1.6), (0.0105, 0.0100), -0.030), ((-5.2, -1.7), (0.0110, 0.0085), -0.030)):
        r.boorgat(op([(x, y)])[0], m, diep, 0.003)
    r.klaar(0.0011)
    return r


@bewaar
def gewelfknop(doel=24000):
    """Kleine knop op de kruising van twee diagonalen: de sluitring, een geribde hals en vier bladeren die naar buiten omkrullen, elk met twee
    diepe holten, een S-vormige rand en een parel. Tussen de bladeren zit om en om een krul en een steel, en onderaan een bloem met twaalf
    lobben. Teruggerekend uit drie exemplaren op F65733; van het vooraanzicht recht op de krul is geen scherp beeld (C)."""
    kl = Klei((-0.215, -0.215, -0.485), (0.215, 0.215, 0.180), 0.0025, spiegel=False)
    ring = [(0, 0.20), (0.195, 0.20), (0.195, 0.122), (0.191, 0.112), (0.181, 0.106), (0.176, 0.094), (0.172, 0.088), (0.170, 0.070), (0.163, 0.054), (0.159, 0.048), (0.160, 0.036), (0.155, 0.029), (0.147, 0.026), (0.141, 0.012), (0.134, -0.006), (0, -0.006)]
    knop = [(0, -0.35), (0.050, -0.35), (0.066, -0.360), (0.078, -0.372), (0.086, -0.388), (0.087, -0.404), (0.081, -0.419), (0.069, -0.430), (0.053, -0.436), (0.038, -0.434), (0.029, -0.438), (0.0265, -0.449), (0.021, -0.460), (0.012, -0.467), (0, -0.470)]
    tek, voluut = _knopblad(), _krul()

    def romp(P):
        r, t, h = _pool(P)
        a = np.abs(t)
        q = np.where(a > 90, 180 - a, a)                               # links en rechts, voor en achter gelijk
        s = np.where(a > 90, t - 180 * np.sign(t), t)                  # de krul niet gespiegeld maar omgedraaid
        d = r - _knopmassa(q, h) - tek.op(np.radians(q) * KNOP_R, np.clip(h, -0.4249, 0.0119))
        return (d - voluut.op(np.radians(np.clip(s, -35, 35)) * KNOP_R, np.clip(h, -0.3949, -0.2751))) * 0.72

    def bloem(P):
        r, t, h = _pool(P)
        lob = 1 - np.abs(np.cos(np.radians(6 * (t - 6)))) ** 0.55       # twaalf lobben, elk met een ondiepe nerf
        return (veelhoek(r, h, knop) + 0.0105 * lob * _trap(r, 0.036, 0.062) + 0.0025 * np.exp(-((((t - 21) % 30) - 15) / 3.4) ** 2) * _trap(r, 0.050, 0.070)) * 0.78
    kl.vorm((-0.215, -0.215, -0.010), (0.215, 0.215, 0.18), lambda P: veelhoek(np.hypot(P[..., 0], P[..., 1]), P[..., 2], ring) * 0.95, 0)
    kl.vorm((-0.215, -0.215, -0.42), (0.215, 0.215, 0.008), romp, 0.003)
    kl.vorm((-0.1, -0.1, -0.485), (0.1, 0.1, -0.345), bloem, 0.004)
    vier = lambda q: (q, 180 - q, 180 + q, 360 - q)
    # boorgaten: diep in de holten en de krul, ondiepe putjes in de hals en de steel
    for q, r, h, m in ((52, 0.092, -0.384, (0.026, 0.0270, 0.0165)), (75, 0.094, -0.412, (0.016, 0.0075, 0.0070)), (60.7, 0.156, -0.213, (0.028, 0.0088, 0.0088)),
                       (11, 0.148, -0.201, (0.016, 0.0085, 0.0085)), (10.5, 0.144, -0.262, (0.016, 0.0095, 0.0095)), (13, 0.134, -0.024, (0.018, 0.0125, 0.0105)), (16, 0.144, -0.108, (0.013, 0.0095, 0.0210)),
                       (83, 0.153, -0.212, (0.013, 0.0058, 0.0100)), (84, 0.149, -0.254, (0.013, 0.0058, 0.0100)), (84.5, 0.137, -0.289, (0.013, 0.0058, 0.0085)),
                       (68.5, 0.130, -0.042, (0.013, 0.0062, 0.0085)), (68.5, 0.130, -0.080, (0.013, 0.0062, 0.0080)), (68.5, 0.131, -0.112, (0.013, 0.0062, 0.0080)), (69, 0.141, -0.143, (0.016, 0.0068, 0.0085))):
        for p in vier(q):
            _ei(kl, p, r, h, m, 0.004, weg=True)
    for q, r, h, m in ((43.6, 0.150, -0.222, 0.0100), (43.5, 0.134, -0.282, 0.0130), (54, 0.083, -0.386, 0.0105), (11, 0.143, -0.201, 0.0050)):
        for p in vier(q):
            _ei(kl, p, r, h, (m,) * 3, 0.002)
    kl.strijk(0.25)
    return kl.gaas(doel, gelijk=False)


HANGT, HART = 42, (0.102, 0.067)            # de roos: graden voorover, en het hart van zijn achterkant (uit de dagkant, boven de punt van de schouder)


def _roos(doel):
    kl = Klei((0, -0.035, -0.010), (0.084, 0.195, 0.240), 0.0020)
    co, si = np.cos(np.radians(HANGT)), np.sin(np.radians(HANGT))
    omtrek = [(0, -0.170), (0.034, -0.170), (0.034, -0.066), (0.044, -0.052), (0.060, -0.034), (0.070, -0.013), (0.0735, 0.007), (0.0725, 0.018), (0.065, 0.029), (0.052, 0.038),
              (0.037, 0.041), (0.027, 0.037), (0.021, 0.028), (0, 0.027)]

    def eigen(P):                                                      # opzij, omhoog in het vlak van de roos, naar voren
        g, h = P[..., 1] - HART[0], P[..., 2] - HART[1]
        return P[..., 0], g * si + h * co, g * co - h * si

    def blaadjes(P):
        a, b, w = eigen(P)
        r, t = np.hypot(a, b), np.arctan2(a, b)
        diep = np.interp(r, [0.018, 0.034, 0.056, 0.074], [0.003, 0.0075, 0.0100, 0.0115]) * _trap(w, -0.030, 0.0)
        return (veelhoek(r, w, omtrek) + diep * (1 - np.abs(np.cos(8 * t)) ** 0.75)) * 0.75

    def hart(P):
        a, b, w = eigen(P)
        return (np.sqrt(a * a + b * b + ((w - 0.030) * 0.95) ** 2) - 0.0165) * 0.95
    kl.vorm((0, -0.035, -0.01), (0.084, 0.195, 0.24), blaadjes, 0)
    kl.vorm((0, 0.09, -0.01), (0.03, 0.195, 0.095), hart, 0.0015)
    kl.strijk(0.30)
    return kl.gaas(doel, gelijk=False)


def _rol(doel):
    """Liggend rolletje onder de voet van de boog; de bovenste laag houdt op de voorkant met een randje op."""
    kl = Klei((0, -0.035, 0.105), (0.046, 0.165, 0.290), 0.0020)
    g0, h0 = 0.108, 0.166
    neus = [(g0 + r * np.cos(t), h0 + r * np.sin(t)) for r, van, tot in ((0.044, 105, 0), (0.039, -5, -90)) for t in np.radians(np.linspace(van, tot, 12))]
    omtrek = [(-0.03, 0.29), (0.050, 0.29), (0.051, 0.262), (0.056, 0.240), (0.068, 0.222), (0.082, 0.213)] + neus + [(-0.03, h0 - 0.039)]

    def rol(P):
        a, g, h = np.moveaxis(P, -1, 0)
        return np.maximum(veelhoek(g, h, omtrek) - 0.0015 * _trap(a, 0.022, 0.032), a - 0.034) * 0.8
    kl.vorm((0, -0.035, 0.105), (0.046, 0.165, 0.29), rol, 0)
    kl.strijk(0.35)
    return kl.gaas(doel, gelijk=False)


@bewaar
def gaanderijroos(doel=(3400, 900)):
    """Roos met een rolletje erboven, op de punt van de schouder waar het kwartboogje van de gaanderij in de grote boog overgaat (F65733).
    Zestien bolle blaadjes om een knopje. De roos hangt schuin voorover: het knopje ligt op de foto onder het midden en de blaadjes staan
    bovenaan dichter opeen dan onderaan. Assen: langs de dikte van de muur, naar het hart van de boog, omhoog; nul onder aan de punt."""
    return voeg(_roos(doel[0]), _rol(doel[1]))
