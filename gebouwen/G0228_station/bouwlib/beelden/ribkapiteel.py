"""Kapiteeltje onder een ribbenbundel in de hal (B1.4 en B1.5, 18 keer), naar F65731 en F65733 (1892), F65729 (1895) en HUA 152535.

Een masker met een open muil hangt voorover onder de middelste pijler van de bundel. Zijn tong loopt tot over de ring en eindigt in een
waaier van blad; daaronder zit een diep uitgehakt hart met een bloem, en aan elke kant hangt een blad tegen het zuiltje. Naast het masker draagt een kraagsteen met een grote
krul de zijpijler. Boven de sluitstenen is het kapiteel kort: daar begint onder de ring meteen de baksteen (F65729).

Assen: a = langs de muur (gespiegeld om 0), g = uit de muur met 0 in het hart van het zuiltje, h = omhoog met 0 op de bovenkant van de
dekplaat. F65733 kijkt er op gelijke hoogte naar en geeft de hoogten; F65731 en HUA 152535 kijken van onderen en geven daarmee de diepten.
"""
import math

import numpy as np

from ..perron.beeldhouw import Klei
from . import snijwerk as sn
from .blok import Blok

ACHTER = -0.12                                    # tot in de muur; bij de kopwanden tot tegen de aansluitplaat
SCHACHT = 0.1065
HALS = -0.600                                     # onderkant van de hals: daar begint de baksteen
DEK = 0.040
OMTREK = [(0.095, -0.036), (0.360, -0.036), (0.362, -0.095), (0.354, -0.145), (0.333, -0.192), (0.300, -0.226), (0.255, -0.245), (0.205, -0.250), (0.150, -0.243), (0.095, -0.262)]
OOG = np.array((0.257, -0.130))                   # hart van de krul
RUG = [(0.100, HALS), (0.100, -0.262), *OMTREK[-2:0:-1], (0.360, 0.0)]      # halve omtrek van onder naar boven, voor de plaat ertegenaan


def kelk(P):
    """Lijf onder het masker: van de schacht naar de dekplaat, bovenaan bijna vierkant."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    A = np.interp(h, [-0.290, -0.250, -0.180, -0.100, -0.036], [SCHACHT, 0.106, 0.108, 0.122, 0.140])
    G = np.interp(h, [-0.290, -0.250, -0.180, -0.100, -0.036], [SCHACHT, 0.110, 0.126, 0.144, 0.156])
    m = np.interp(h, [-0.290, -0.180, -0.036], [2.0, 2.4, 3.6])
    ro = (np.abs(a / A) ** m + np.abs(np.maximum(g, 0) / G) ** m) ** (1 / m)
    return np.maximum.reduce([(ro - 1) * 0.10, h + 0.030, -0.30 - h, ACHTER - g])


def kraagsteen(kl):
    """Kraagsteen onder een zijpijler: een plat lijf, een C-krul op de voorkant en blad langs de onderkant."""
    def lijf(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        return np.maximum.reduce([sn.veelhoek(a, h, OMTREK), g - 0.014, ACHTER - g])
    kl.vorm((0.05, ACHTER, -0.30), (0.40, 0.05, 0.0), lijf, k=0.006)
    # onderkant: een gelobd blad dat van de schacht naar buiten en omhoog loopt
    pad = [(0.104, -0.036, -0.242), (0.150, -0.036, -0.244), (0.205, -0.036, -0.250), (0.258, -0.036, -0.240), (0.306, -0.036, -0.208), (0.338, -0.036, -0.162), (0.354, -0.036, -0.112)]
    sn.blad(kl, pad, [(-0.05, 0, -1), (0, 0, -1), (0.08, 0, -1), (0.40, 0, -0.9), (0.72, 0, -0.68), (0.93, 0, -0.36), (1, 0, -0.05)],
            [(0, 0.050), (0.2, 0.061), (0.6, 0.064), (0.85, 0.058), (1, 0.030)], dik=0.014, onder=0.030, bol=0.10, nerf=0.004, steek=0.074, schuin=0.75, lob=0.26, diep=0.0075, k=0.005)
    # C-krul: van de schacht onderlangs naar buiten, over de kop en met een slag naar binnen
    krul = [(0.108, 0.030, -0.205), (0.135, 0.034, -0.222), (0.170, 0.036, -0.232), (0.215, 0.037, -0.234), (0.262, 0.037, -0.220)]
    krul += [(OOG[0] + x, 0.038, OOG[1] + y) for x, y in sn.spiraal((0, 0), 0.0660, 0.0155, -38, 1.62, 20, 0.72)]
    sn.lint(kl, krul, [(0, 1, 0)] * len(krul), 0.0090, 0.050)
    kl.bol((OOG[0], 0.020, OOG[1]), (0.0200, 0.0240, 0.0200), 0.002)
    # blad in de krul: een grote lob naar het oog en een smalle langs de kop, met boorgaten in de oksels
    for lijn, b in (([(0.112, 0.018, -0.214), (0.138, 0.030, -0.200), (0.170, 0.036, -0.180), (0.204, 0.035, -0.161), (0.230, 0.024, -0.152)], 0.0215),
                    ([(0.112, 0.018, -0.206), (0.132, 0.030, -0.178), (0.144, 0.034, -0.140), (0.152, 0.030, -0.104), (0.166, 0.020, -0.080)], 0.0150)):
        sn.blad(kl, lijn, (0, 1, 0), [(0, b * 0.5), (0.35, b * 0.9), (0.7, b), (0.92, b * 0.6), (1, b * 0.15)], dik=0.012, onder=0.030, bol=0.28, nerf=-0.0030, steek=0.036, schuin=0.7, lob=0.24, diep=0.003, k=0.003, wijd=0.12)
    for a, h, r in ((0.186, -0.112, 0.0125), (0.226, -0.182, 0.0095), (0.160, -0.146, 0.0080), (0.156, -0.246, 0.0075), (0.262, -0.240, 0.0075)):
        kl.worst([(a, 0.060, h), (a, -0.020, h)], [r * 1.1, r * 0.85], 0.002, weg=True)
    # klein blad onder de buitenhoek van de dekplaat
    kl.bol((0.352, 0.012, -0.066), (0.016, 0.026, 0.026), 0.006)
    kl.bol((0.361, 0.000, -0.108), (0.012, 0.018, 0.016), 0.005)


def masker(kl):
    """Dierenkop die voorover hangt. Het voorhoofd is een schild dat in een V van de hoeken van de dekplaat naar de neus loopt."""
    schild = [(-0.03, -0.184), (0.013, -0.179), (0.062, -0.135), (0.110, -0.089), (0.148, -0.052), (0.148, 0.03), (-0.03, 0.03)]

    def vlak(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        d = sn.veelhoek(a, h, schild)
        rand = np.clip((d + 0.024) / 0.009, 0, 1)
        f = np.interp(h, [-0.185, -0.100, -0.040], [0.163, 0.160, 0.164]) - 0.4 * a * a + 0.0085 * rand * rand * (3 - 2 * rand)      # opstaande rand langs de V
        return np.maximum.reduce([d + 0.002, (g - f) * 0.80, 0.05 - g, h + 0.030])
    kl.vorm((0.0, 0.04, -0.195), (0.16, 0.190, 0.0), vlak, k=0.007)
    # rozet van drie blaadjes op het voorhoofd, met boorgaten ertussen
    for q in (90, 210):
        c, s = 0.0150 * math.cos(math.radians(q)), 0.0150 * math.sin(math.radians(q))
        kl.bol((abs(c), 0.160, -0.094 + s), (0.0130, 0.0100, 0.0130), 0.004)
    kl.bol((0, 0.166, -0.094), (0.0060, 0.0070, 0.0060), 0.002)
    for q in (30, 270):
        c, s = 0.0205 * math.cos(math.radians(q)), 0.0205 * math.sin(math.radians(q))
        kl.worst([(abs(c), 0.182, -0.094 + s), (abs(c), 0.146, -0.094 + s)], [0.0068, 0.0052], 0.002, weg=True)
    # schedel, slapen en jukbeenderen
    kl.bol((0.020, 0.090, -0.215), (0.086, 0.062, 0.062), 0.012)
    kl.bol((0.070, 0.128, -0.212), (0.0270, 0.0290, 0.0240), 0.012)
    # ogen: driehoekige kassen in de hoek tussen schild en neus
    kl.worst([(0.030, 0.172, -0.186), (0.050, 0.164, -0.178), (0.064, 0.152, -0.166)], [0.0125, 0.0150, 0.0090], 0.004, weg=True)
    kl.bol((0.043, 0.137, -0.187), (0.0155, 0.0150, 0.0130), 0.002)
    kl.worst([(0.022, 0.157, -0.197), (0.038, 0.157, -0.203), (0.056, 0.149, -0.200), (0.072, 0.138, -0.186)], [0.0050, 0.0062, 0.0060, 0.0040], 0.005)
    kl.worst([(0.042, 0.162, -0.188), (0.042, 0.146, -0.189)], [0.0044, 0.0036], 0.001, weg=True)
    # neus: smal bij het schild, breed onderaan, met de neusgaten aan de onderkant
    kl.worst([(0, 0.160, -0.176), (0, 0.170, -0.204), (0, 0.180, -0.230)], [0.0125, 0.0150, 0.0190], 0.008)
    kl.worst([(0.008, 0.180, -0.233), (0.024, 0.170, -0.239), (0.034, 0.158, -0.240)], [0.0160, 0.0145, 0.0100], 0.006)
    kl.worst([(0.016, 0.190, -0.256), (0.017, 0.170, -0.240)], [0.0085, 0.0060], 0.002, weg=True)
    # snuit: twee dikke kussens die over de mondhoeken hangen
    kl.worst([(0.002, 0.166, -0.258), (0.022, 0.164, -0.259), (0.044, 0.151, -0.266), (0.062, 0.134, -0.281), (0.073, 0.118, -0.303)], [0.0140, 0.0185, 0.0200, 0.0175, 0.0110], 0.006)
    kl.worst([(0.050, 0.172, -0.246), (0.066, 0.154, -0.258), (0.080, 0.136, -0.278)], [0.0022, 0.0036, 0.0022], 0.004, weg=True)
    # open muil met de onderlip eromheen
    kl.bol((0, 0.140, -0.312), (0.0600, 0.0800, 0.0370), 0.004, weg=True)
    kl.bol((0, 0.100, -0.306), (0.0540, 0.0500, 0.0300), 0.004, weg=True)
    sn.lok(kl, [(0.070, 0.120, -0.292), (0.078, 0.124, -0.316), (0.073, 0.130, -0.342), (0.058, 0.136, -0.366), (0.040, 0.138, -0.384)], [(0.45, 1, 0.1), (0.45, 1, 0), (0.35, 1, -0.1), (0.2, 1, -0.2), (0, 1, -0.3)],
           [(0, 0.008), (0.3, 0.0125), (0.7, 0.0125), (1, 0.008)], dik=0.012, onder=0.045, strengen=2)
    # manen: twee lokken achter de wang, tot op de ring
    sn.lok(kl, [(0.088, 0.118, -0.222), (0.099, 0.112, -0.256), (0.103, 0.096, -0.296), (0.098, 0.082, -0.334), (0.100, 0.076, -0.364), (0.112, 0.068, -0.374)], [(0.7, 0.7, 0.1), (0.7, 0.7, 0), (0.75, 0.65, 0), (0.75, 0.65, 0), (0.75, 0.65, 0.1), (0.8, 0.6, 0.2)],
           [(0, 0.008), (0.25, 0.0150), (0.6, 0.0155), (0.85, 0.0100), (1, 0.0035)], dik=0.013, onder=0.050)
    sn.lok(kl, [(0.116, 0.070, -0.205), (0.126, 0.062, -0.244), (0.122, 0.044, -0.290), (0.114, 0.036, -0.330), (0.120, 0.030, -0.362), (0.130, 0.024, -0.368)], [(0.9, 0.4, 0)] * 6,
           [(0, 0.008), (0.25, 0.0140), (0.6, 0.0145), (0.85, 0.0095), (1, 0.0035)], dik=0.012, onder=0.050)
    for a, g, h in ((0.112, 0.092, -0.262), (0.106, 0.070, -0.318), (0.086, 0.112, -0.330)):
        n = np.array((a, g, 0)) / math.hypot(a, g)
        kl.worst([np.array((a, g, h)) + n * 0.03, np.array((a, g, h)) - n * 0.03], [0.0068, 0.0056], 0.002, weg=True)


def tong(kl, kort):
    """Lange tong uit de muil over de ring, met aan elke kant een lok. In de korte uitvoering houdt hij op de ring op."""
    sn.lok(kl, [(0.040, 0.084, -0.312), (0.046, 0.116, -0.314), (0.049, 0.137, -0.330), (0.050, 0.142, -0.354), (0.047, 0.142, -0.378), (0.050, 0.142, -0.396), (0.062, 0.132, -0.404)], [(0, 0.2, 1), (0.1, 0.4, 0.9), (0.3, 1, 0.4), (0.3, 1, 0), (0.3, 1, 0), (0.35, 1, 0), (0.45, 0.9, 0)],
           [(0, 0.016), (0.25, 0.0160), (0.6, 0.0140), (0.85, 0.0100), (1, 0.0035)], dik=0.012, onder=0.040, strengen=2)
    pad = [(0, 0.070, -0.312), (0, 0.110, -0.310), (0, 0.142, -0.321), (0, 0.150, -0.346), (0, 0.147, -0.368), (0, 0.149, -0.388), (0, 0.142, -0.412), (0, 0.128, -0.440), (0, 0.120, -0.470), (0, 0.117, -0.498), (0, 0.114, -0.511)]
    N = [(0, 0.1, 1), (0, 0.3, 1), (0, 0.8, 0.6), (0, 1, 0.1), (0, 1, 0), (0, 1, 0), (0, 1, -0.2), (0, 1, -0.3), (0, 1, 0), (0, 1, 0), (0, 1, 0)]
    breed = [(0, 0.034), (0.25, 0.036), (0.42, 0.031), (0.58, 0.029), (0.72, 0.026), (0.88, 0.016), (1, 0.004)]
    if kort:
        pad, N, breed = [*pad[:6], (0, 0.143, -0.404)], N[:7], [(0, 0.034), (0.35, 0.036), (0.7, 0.031), (0.9, 0.027), (1, 0.012)]
    sn.lok(kl, pad, N, breed, dik=0.011, onder=0.040, strengen=3)
    for h, r in ((-0.350, 0.0066), (-0.383, 0.0080)):
        kl.worst([(0.036, 0.175, h), (0.035, 0.100, h - 0.004)], [r, r * 0.8], 0.002, weg=True)


# Blad opzij van de hals, in twee lobben onder elkaar (a, h): de omtrek, de holte naast het zuiltje en de sneden tussen de lobjes in de rand
ZIJBLAD = (([(0.092, -0.386), (0.136, -0.387), (0.147, -0.396), (0.149, -0.411), (0.142, -0.424), (0.145, -0.434), (0.141, -0.449), (0.132, -0.457), (0.133, -0.468), (0.126, -0.483), (0.114, -0.494), (0.092, -0.503)],
            [(0.092, -0.410), (0.118, -0.409), (0.128, -0.420), (0.125, -0.442), (0.116, -0.462), (0.105, -0.476), (0.092, -0.478)],
            [[(0.126, -0.427), (0.146, -0.424)], [(0.118, -0.456), (0.136, -0.457)]]),
           ([(0.092, -0.510), (0.119, -0.511), (0.132, -0.518), (0.137, -0.530), (0.130, -0.541), (0.131, -0.551), (0.124, -0.567), (0.114, -0.581), (0.103, -0.592), (0.092, -0.594)],
            [(0.092, -0.527), (0.112, -0.526), (0.119, -0.535), (0.115, -0.551), (0.106, -0.564), (0.092, -0.567)],
            [[(0.117, -0.544), (0.134, -0.541)]]))
# De waaier onder aan de tong, op het uitgerolde zuiltje (s = weg langs de omtrek, h), en het hart eronder
WAAIER = [(-0.020, -0.400), (0.030, -0.402), (0.050, -0.416), (0.062, -0.436), (0.064, -0.453), (0.056, -0.465), (0.047, -0.466), (0.050, -0.480), (0.043, -0.494), (0.031, -0.497), (0.024, -0.492), (0.019, -0.503), (0.008, -0.512), (-0.020, -0.512)]
HART = [(0.0, -0.512), (0.010, -0.505), (0.024, -0.502), (0.038, -0.506), (0.0455, -0.518), (0.0450, -0.533), (0.0385, -0.551), (0.0260, -0.570), (0.0120, -0.585), (0.0, -0.592)]


def zijblad(kl):
    """Blad opzij van de hals, dicht tegen het zuiltje. Op de foto's is alleen de holte tussen zijn rand en het zuiltje donker."""
    r = Blok((0.088, -0.612), (0.165, -0.376), 0.0008, -0.11)
    for omtrek, holte, sneden in ZIJBLAD:
        r.plaat(omtrek, 0.014, rond=0.012, bol=0.014, ver=0.022)
        r.boor(holte, -0.026, 0.008)
        for lijn in sneden:
            r.vouw(lijn, [0.004, 0.008], [0.004, 0.012])
    r.klaar(0.0014)
    kl.vorm((0.088, ACHTER, -0.612), (0.165, 0.040, -0.376),
            lambda P: np.maximum((P[..., 1] - r.op(P[..., 0], P[..., 2])) * 0.6, (-0.018 - 1.3 * (0.150 - P[..., 0]) - P[..., 1]) * 0.6), k=0.004)


def hals(kl):
    """Hals onder de ring: een glad stuk zuil met een hart erin geboord, daarboven de waaier van blad waar de tong in uitloopt."""
    zijblad(kl)
    r = Blok((-0.006, -0.530), (0.080, -0.392), 0.0006, -0.010)
    r.plaat(WAAIER, 0.0075, rond=0.0055, bol=0.0045, ver=0.022)
    for lijn, b, d in (([(0.018, -0.424), (0.034, -0.442), (0.050, -0.464)], [.004, .006, .007], [0, .004, .010]), ([(0.012, -0.446), (0.018, -0.468), (0.025, -0.494)], [.004, .006, .007], [0, .004, .010]),
                       ([(0.026, -0.420), (0.044, -0.432), (0.058, -0.450)], [.004, .005, .004], [0, .003, .001]), ([(0.020, -0.444), (0.032, -0.464), (0.039, -0.484)], [.004, .005, .004], [0, .003, .001])):
        r.vouw(lijn, b, d)
    r.klaar(0.0008)
    kl.vorm((0, 0.05, -0.530), (0.080, 0.130, -0.392), lambda P: (np.hypot(P[..., 0], P[..., 1]) - SCHACHT - r.op(SCHACHT * np.arctan2(P[..., 0], P[..., 1]), P[..., 2])) * 0.8, k=0.0015)
    omtrek = [tuple(q) for q in sn.kromme([(*q, 0) for q in HART], 4)[0][:, :2]]

    def hart(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        return np.maximum(sn.veelhoek(a, h, omtrek + [(-0.02, -0.592), (-0.02, -0.512)]), 0.066 - np.hypot(a, g))
    kl.vorm((0, 0.04, -0.600), (0.055, 0.140, -0.495), hart, k=0.002, weg=True)
    kl.worst([(0, 0.060, -0.543), (0, 0.092, -0.545)], [0.0140, 0.0085], 0.003)                          # de bloem: twee blaadjes boven een knop
    kl.worst([(0.003, 0.090, -0.547), (0.011, 0.097, -0.536), (0.020, 0.094, -0.526)], [0.0070, 0.0092, 0.0050], 0.005)
    for s_, h, ra, diep in ((0.0265, -0.4930, 0.0058, 0.024), (0.0510, -0.4650, 0.0062, 0.018)):         # boorgaten tussen de lobben
        c = np.array((math.sin(s_ / SCHACHT), math.cos(s_ / SCHACHT), 0))
        kl.worst([c * 0.130 + (0, 0, h), c * (SCHACHT - diep) + (0, 0, h)], [ra, ra * 0.8], 0.0015, weg=True)


@sn.bewaar
def beeldwerk(kort=False, stap=0.0020, doel=22000, dicht=0):
    kl = Klei((0, ACHTER, -0.590 if kort else HALS - 0.012), (0.385, 0.222, 0.0), stap)

    def schacht(P):
        r = np.interp(P[..., 2], [HALS + 0.002, HALS + 0.030], [SCHACHT - 0.0025, SCHACHT])     # onderaan verdwijnt hij in het zuiltje, zonder naad
        return np.maximum.reduce([np.hypot(P[..., 0], P[..., 1]) - r, (-0.405 if kort else HALS - 0.004) - P[..., 2], P[..., 2] + 0.10, ACHTER - P[..., 1]])
    kl.vorm((0, ACHTER, HALS - 0.012), (0.13, 0.13, 0.0), schacht, k=0)
    kl.vorm((0, ACHTER, -0.32), (0.16, 0.19, 0.0), kelk, k=0.010)
    kraagsteen(kl)
    # blad onder de hoek van de middelste plaat, naast het masker
    sn.blad(kl, [(0.143, 0.112, -0.040), (0.150, 0.116, -0.080), (0.146, 0.110, -0.128), (0.134, 0.098, -0.172), (0.132, 0.104, -0.200)], [(0.80, 0.60, 0), (0.80, 0.60, 0), (0.80, 0.60, -0.1), (0.80, 0.60, -0.2), (0.80, 0.60, 0.2)],
            [(0, 0.016), (0.35, 0.021), (0.75, 0.017), (1, 0.006)], dik=0.010, onder=0.050, bol=0.25, nerf=0.003, steek=0.030, schuin=0.8, lob=0.26, diep=0.003, k=0.004)
    ring = [(0.1225 * math.sin(q), 0.1225 * math.cos(q), -0.385) for q in np.linspace(0, math.radians(136), 26)]
    kl.worst(ring, [0.0125] * len(ring), 0.002)
    masker(kl)
    tong(kl, kort)
    if not kort:
        hals(kl)
    kl.strijk(0.42)
    if dicht:
        kl.dicht(dicht)
    return kl.gaas(doel, gelijk=False)


def dekplaat():
    """Dekplaat in één stuk: de middelste pijler staat 0,16 m verder naar voren dan de twee ernaast. Assen a, g, h."""
    rand = [(ACHTER, -0.362), (0.050, -0.362), (0.050, -0.155), (0.188, -0.155), (0.188, 0.155), (0.050, 0.155), (0.050, 0.362), (ACHTER, 0.362)]
    n = len(rand)
    P, V = [], []
    for h, inspring in ((-DEK, 0.014), (-0.026, 0.0), (0.0, 0.0)):
        for i, (g, a) in enumerate(rand):
            voor = g if g < 0 else g - inspring
            opzij = a - math.copysign(inspring if g > 0.1 or abs(a) > 0.2 else -inspring, a)
            P.append((opzij, voor, h))
    for r in (0, 1):
        V += [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for i in range(n)]
    V += [tuple(range(n))[::-1], tuple(range(2 * n, 3 * n))]
    return P, V


def steen(fijnheid=2, kort=False):
    """(punten, vlakken) in het stelsel van de hal: x uit de muur, y langs, z omhoog. 2 = volledig, 1 = lichte kijker, 0 = webmodel."""
    klei = beeldwerk(kort) if fijnheid == 2 else beeldwerk(kort, 0.0040, 1000 if kort else 1296, 2)
    P, V = sn.voeg(klei, dekplaat())
    return [(g, a, h) for a, g, h in P], [tuple(reversed(q)) for q in V]
