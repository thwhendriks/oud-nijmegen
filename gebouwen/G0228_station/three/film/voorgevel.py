"""Maakt drie platen van dezelfde voorgevel, precies op elkaar: van voor de oorlog, als ruïne, en toen hij net klaar was.
En de drie foto's van 1944, die niet geknipt worden.

Gebruik:  python3 voorgevel.py <werkmap>

Uit:  papier/voor-heel.webp    RAN GN8177. Hiermee gaat de film over in het model
      papier/voor-ruine.webp   HUA 155205, rechtgetrokken op GN8177
      papier/voor-nieuw.webp   RAN F21806 uit 1894, rechtgetrokken op GN8177
      papier/d-<naam>.webp     F33020, F64265 en F26984

De platen zijn 2000 x 1354 beeldpunten. De veelhoeken hieronder zijn aangewezen op de plaat van 1600 breed.
"""
import sys

import cv2
import numpy as np

from knip import KNIPSELS, lees, masker, schrijf, snijrand, toon, vul

W, H = 2000, 1354
K = W / 1600
SNEE = ((-20, 914), (1620, 898))

# GN8177: hier zie je de lucht door de vlag en de mast ernaast
DOORKIJK = [
    [[603, 354], [602, 302], [610, 265], [634, 260], [646, 262], [645, 272], [649, 281], [650, 296], [648, 307], [640, 313], [640, 320],
     [637, 319], [634, 312], [635, 305], [630, 298], [624, 304], [626, 312], [624, 322], [619, 330], [618, 342], [614, 348], [613, 338],
     [611, 329], [608, 338], [607, 351]],
    [[592, 224], [592, 262], [588, 262], [584, 247]],
    [[602, 224], [607, 240], [611, 247], [607, 259], [602, 259]]]
# Een zwarte vlek op het negatief van GN8177, over de hoek van het dak: midden en straal
VLEK = (300.5, 599, 29.5)

# HUA 155205: de omtrek van de ruïne, en de vensters waar het papier doorheen te zien is
RUINE_VLEUGELS = [[31, 592], [53, 513], [70, 513], [290, 521], [291, 459], [306, 457], [384, 458], [400, 453], [430, 450], [462, 450],
                  [494, 458], [520, 467], [558, 470], [575, 472], [575, 806], [846, 806], [846, 493], [882, 492], [902, 485], [930, 481],
                  [958, 484], [985, 496], [1044, 499], [1045, 446], [1069, 443], [1070, 430], [1101, 427], [1101, 649], [1130, 651],
                  [1158, 652], [1163, 930], [18, 958]]
RUINE_MIDDEN = [[582, 411], [598, 410], [640, 414], [700, 418], [735, 416], [760, 421], [812, 427], [867, 433], [868, 560], [868, 826],
                [575, 836], [575, 560], [582, 520]]
VENSTERS_VLEUGELS = [(326, 505, 385, 640), (414, 510, 472, 640), (500, 512, 552, 640), (846, 528, 902, 652), (916, 532, 972, 652),
                     (994, 540, 1046, 652), (1090, 600, 1160, 640)]
VENSTERS_MIDDEN = [(606, 480, 668, 640), (698, 450, 756, 640), (784, 490, 836, 640)]


def plaat(vlakken):
    return vul((W, H), vlakken, K)


ONDER = plaat([[[-20, -20], [1620, -20], SNEE[1], SNEE[0]]])


def zonder_vlek(foto):
    """Vult de vlek met wat er vlak naast staat: links dakleien en goot, rechts de hoekband van twee lagen hoger."""
    s = foto.shape[1] / 1600
    x, y, straal = VLEK
    vlek = np.zeros_like(foto)
    cv2.ellipse(vlek, (int(x * s), int(y * s)), (int(straal * s), int(straal * s)), 0, 0, 360, 255, -1)
    vlek = cv2.GaussianBlur(vlek, (0, 0), 2.2) / 255.0

    def verschoven(dx, dy):
        return cv2.warpAffine(foto, np.float64([[1, 0, dx * s], [0, 1, dy * s]]), foto.shape[::-1], borderMode=cv2.BORDER_REPLICATE).astype("float32")

    rechts = np.clip((np.arange(foto.shape[1]) / s - 287.5) / 1.5, 0, 1)[None]
    vulling = verschoven(52, 1.6) * (1 - rechts) + verschoven(0, 54.2) * rechts
    return foto * (1 - vlek) + vulling * vlek


def omtrek(dekt):
    """De omtrek als knipsel: iets ruimer en recht geknipt, met de gaten erin."""
    vorm = cv2.dilate((dekt > 110).astype("uint8"), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    randen, boom = cv2.findContours(vorm, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    groot = np.zeros((H * 3, W * 3), "uint8")
    for rand, (_, _, _, ouder) in zip(randen, boom[0]):
        if cv2.contourArea(rand) >= 60:
            recht = cv2.approxPolyDP(rand, 1.3, True)[:, 0]
            cv2.fillPoly(groot, [np.int32(np.round((recht + 0.5) * 3 * 16))], 255 if ouder < 0 else 0, cv2.LINE_AA, 4)
    return np.minimum(cv2.resize(groot, (W, H), interpolation=cv2.INTER_AREA), ONDER)


def heel(werk):
    kleur, _, masker = lees(werk, "GN8177")
    foto = cv2.imread(f"{werk}/foto/GN8177.jpg", cv2.IMREAD_GRAYSCALE)
    dekt = cv2.resize(masker, (W, H), interpolation=cv2.INTER_CUBIC)
    dekt = omtrek(np.minimum(np.minimum(dekt, 255 - plaat(DOORKIJK)), ONDER))
    glad = cv2.GaussianBlur(zonder_vlek(foto), (0, 0), 0.75)
    beeld = cv2.warpAffine(glad, np.float64([[W / foto.shape[1], 0, 0], [0, H / foto.shape[0], 0]]), (W, H), flags=cv2.INTER_CUBIC)[..., None] / 255
    schrijf(f"{werk}/papier/voor-heel.webp", snijrand(toon(beeld, dekt, 0.80), dekt), dekt, 86)
    return kleur.shape[1]


def nieuw(werk):
    """De gevel in 1894. Eén rechte verdraaiing is genoeg: op het gebouw is er in 46 jaar niets verschoven."""
    maten = KNIPSELS["F21806"]
    foto = cv2.imread(f"{werk}/foto/F21806.jpg", cv2.IMREAD_GRAYSCALE)
    punten = np.float32(maten["gevel"])                             # [x, y] op F21806, [x, y] op GN8177, allebei op 1600 breed
    h, _ = cv2.findHomography(punten[:, :2], punten[:, 2:])
    s = 1600 / foto.shape[1]
    recht = cv2.warpPerspective(foto, np.diag([K, K, 1.0]) @ h @ np.diag([s, s, 1.0]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    klein = cv2.cvtColor(cv2.resize(recht, (1600, 1083), interpolation=cv2.INTER_AREA), cv2.COLOR_GRAY2BGR)
    dekt = omtrek(np.minimum(cv2.resize(masker(klein, maten), (W, H), interpolation=cv2.INTER_CUBIC), ONDER))
    schrijf(f"{werk}/papier/voor-nieuw.webp", snijrand(toon(recht.astype("float32")[..., None] / 255, dekt, maten["gamma"]), dekt), dekt, 86)


def lege_vensters(grijs, vakken):
    """De lichte lucht in de lege vensters."""
    licht = (cv2.GaussianBlur(grijs, (0, 0), 0.8) > 186).astype("uint8") * 255
    zoek = np.zeros_like(licht)
    for x0, y0, x1, y1 in vakken:
        zoek[int(y0 * K):int(y1 * K), int(x0 * K):int(x1 * K)] = 255
    licht = cv2.bitwise_and(licht, zoek)
    n, nummers, maten, _ = cv2.connectedComponentsWithStats(licht)
    for i in range(1, n):
        if maten[i, 4] < 22:
            licht[nummers == i] = 0
    return cv2.GaussianBlur(licht, (0, 0), 0.7)


def ruine(werk, gevel_breed):
    """De vleugels en het vooruitspringende midden liggen in twee vlakken: elk vlak wordt apart rechtgetrokken."""
    grijs = cv2.cvtColor(cv2.imread(f"{werk}/foto/HUA155205.jpg"), cv2.COLOR_BGR2GRAY)

    def recht(vlak):
        punten = np.float32(KNIPSELS["HUA155205"][vlak])            # [x, y] op HUA 155205, [x, y] op GN8177
        h, _ = cv2.findHomography(punten[:, :2], punten[:, 2:], cv2.RANSAC, 9)
        s = W / gevel_breed
        return cv2.warpPerspective(grijs, np.diag([s, s, 1.0]) @ h, (W, H), flags=cv2.INTER_CUBIC, borderValue=102)

    def vlak(naam, omtrek, vensters):
        beeld, vorm = recht(naam), plaat([omtrek])
        dekt = np.minimum(vorm, 255 - lege_vensters(beeld, vensters))
        return snijrand(toon(beeld.astype("float32")[..., None] / 255, dekt, 0.82, 1, 99.3), vorm), vorm, dekt

    vleugels, _, dekt_v = vlak("vleugels", RUINE_VLEUGELS, VENSTERS_VLEUGELS)
    midden, vorm_m, dekt_m = vlak("risaliet", RUINE_MIDDEN, VENSTERS_MIDDEN)
    # door de vensters van het midden mag de plaat van de vleugels niet te zien zijn
    achter = plaat([[[575, 472], [868, 472], [868, 826], [575, 836]]])
    dekt_v = np.where((achter > 0) & (vorm_m > 0), 0, dekt_v).astype("uint8")
    dekt = np.maximum(np.minimum(dekt_v, 255 - vorm_m), dekt_m)
    voor = (vorm_m / 255.0)[..., None]
    schrijf(f"{werk}/papier/voor-ruine.webp", vleugels * (1 - voor) + midden * voor, np.minimum(dekt, ONDER), 86)


def document(werk, naam, breed):
    """Een foto zoals hij is: alleen de rand van de scan eraf."""
    foto = cv2.imread(f"{werk}/foto/{naam}.jpg", cv2.IMREAD_GRAYSCALE).astype("float32") / 255
    s = breed / foto.shape[1]
    foto = cv2.resize(foto, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    rand = int(0.012 * breed)
    foto = foto[rand:-rand, rand:-rand]
    a, b = np.percentile(foto, (0.5, 99.6))
    foto = np.clip((foto - a * 0.9) / (b - a * 0.9), 0, 1)
    cv2.imwrite(f"{werk}/papier/d-{naam}.webp", (foto * 255 + 0.5).astype("uint8"), [cv2.IMWRITE_WEBP_QUALITY, 84])


if __name__ == "__main__":
    _werk = sys.argv[1]
    ruine(_werk, heel(_werk))
    nieuw(_werk)
    for _naam, _breed in (("F33020", 1400), ("F64265", 1400), ("F26984", 1269)):
        document(_werk, _naam, _breed)
