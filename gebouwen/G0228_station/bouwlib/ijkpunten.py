"""Benoemde punten op het model, om camera's te ijken op een referentiefoto.

Een ijkpunt in gebouw.toml is [pixel_x, pixel_y, "naam"]. De plaats in meters
volgt uit de bouwdelen, zodat een gewijzigde maat vanzelf doorwerkt.
"""
import math

from .middenbouw_dak import Dak
from .perron.spantvorm import Spantvorm


def punten(D):
    m, r, t, l = D["middenbouw"], D["middenrisaliet"], D["traptoren"], D["luifel"]
    lv, rv_, lp, rp = D["linkervleugel"], D["rechtervleugel"], D["linkerpaviljoen"], D["rechterpaviljoen"]
    y0 = m["y_voorgevel_m"]
    yr = y0 - r["voorsprong_m"]         # het vlak van het risaliet
    dak = Dak(m, r)
    P = {
        "top.leeuw": (0, yr, r["hoogte_leeuw_m"]),
        "top.punt": (0, yr, r["hoogte_top_m"]),
        "risaliet.lijst_links": (-r["topgevel_x_m"], yr, r["hoogte_lijst_m"]),
        "risaliet.lijst_rechts": (r["topgevel_x_m"], yr, r["hoogte_lijst_m"]),
        "risaliet.voet_links": (r["x_links_m"], yr, 0),
        "risaliet.voet_rechts": (r["x_rechts_m"], yr, 0),
        "klok.midden": (0, yr, r["klok_hoogte_m"]),
        "midden.goot_links": (m["x_links_m"], y0, m["hoogte_goot_m"]),
        "midden.goot_rechts": (m["x_rechts_m"], y0, m["hoogte_goot_m"]),
        "midden.voet_links": (m["x_links_m"], y0, 0),
        "midden.nok_links": (-dak.xnok, y0 + dak.nok[0], dak.g + dak.n),
        "midden.nok_rechts": (dak.xnok, y0 + dak.nok[0], dak.g + dak.n),
        "toren.spits": (t["x_m"], t["y_m"], t["hoogte_spits_m"]),
        "toren.top": (t["x_m"], t["y_m"], t["hoogte_top_m"]),
        "toren.goot": (t["x_m"], t["y_m"], t["hoogte_goot_m"]),
        "toren.kraag": (t["x_m"], t["y_m"], t["hoogte_kraag_m"]),
        "toren.voet": (t["x_m"], t["y_m"] - t["straal_m"], 0),
        "luifel.rand_links": (m["x_links_m"], y0 - l["uitsteek_m"], l["hoogte_rand_m"]),
        "luifel.hoek_links": (l["midden_x_links_m"] - l["uitsteek_zij_midden_m"], yr - l["uitsteek_midden_m"], l["hoogte_rand_m"]),
        "luifel.hoek_rechts": (l["midden_x_rechts_m"] + l["uitsteek_zij_midden_m"], yr - l["uitsteek_midden_m"], l["hoogte_rand_m"]),
        "luifel.rand_rechts": (l["x_rechts_m"], y0 - l["uitsteek_m"], l["hoogte_rand_m"]),
        "luifel.muur_links": (m["x_links_m"], y0, l["hoogte_muur_m"]),
        "luifel.klok": (0, yr - l["uitsteek_midden_m"], l["klok_hoogte_m"]),
        "stoep.voet_midden": (0, y0 - m["stoep_diepte_m"] - m["aantrede_m"] * (m["treden"] - 1), 0),
    }
    # Druiplijst onder de versnijding van de penanten: scherpe hoeken, op de foto goed aan te wijzen.
    for i, a in enumerate(m["penanten"]):
        for k, x in zip("lr", a["x"]):
            P[f"penant{i + 1}.{k}"] = (x, y0 - a["uitsteek_m"][0], a["versnijding_m"][0][0])
    for i, a in enumerate(r["penanten"]):
        for j, (z0, _) in enumerate(a["versnijding_m"]):
            for s, kant in ((-1, "links"), (1, "rechts")):
                for k, x in zip("ab", a["x"]):
                    P[f"risaliet.penant{i + 1}.{kant}{j + 1}{k}"] = (s * x, yr - a["uitsteek_m"][j], z0)
    for i, a in enumerate(m["raamassen_links_m"] + r["raamassen_m"] + m["raamassen_rechts_m"]):
        vooruit = yr if a in r["raamassen_m"] else y0
        top = (r["raam_geboorte_m"] + r["raam_boog_m"]) if a in r["raamassen_m"] else (m["raam_geboorte_m"] + m["raam_boog_m"])
        P[f"raam{i + 1}.top"] = (a, vooruit, top)
    for code, w in (("lv", lv), ("rv", rv_)):
        assen = w["assen_m"]
        gc = assen[next(k for k, srt in enumerate(w["as_soort"]) if srt.startswith("topgevel"))]
        P[f"{code}.top"] = (gc, w["y_voorgevel_m"] - 0.22, w["topgevel_hoogte_m"])
        P[f"{code}.pinakel"] = (gc, w["y_voorgevel_m"] - 0.3, w["topgevel_pinakel_m"])
        P[f"{code}.goot_links"] = (w["x_links_m"], w["y_voorgevel_m"], w["hoogte_goot_m"])
        P[f"{code}.goot_rechts"] = (w["x_rechts_m"], w["y_voorgevel_m"], w["hoogte_goot_m"])
        P[f"{code}.goot_top"] = (gc, w["y_voorgevel_m"], w["hoogte_goot_m"])
        P[f"{code}.voet_top"] = (gc, w["y_voorgevel_m"], 0)
        for k, a in enumerate(assen):
            P[f"{code}.raam{k + 1}"] = (a, w["y_voorgevel_m"] + w["voorgevel"]["veld_m"], w["raam_kruin_m"])
    for code, p in (("lp", lp), ("rp", rp)):
        tt = p["toren"]
        ty = tt["y_m"]
        P[f"{code}.spits"] = (tt["x_m"], ty, tt["hoogte_spits_m"])
        P[f"{code}.torengoot"] = (tt["x_m"], ty, tt["hoogte_goot_m"])
        P[f"{code}.goot_links"] = (p["x_links_m"], p["y_voorgevel_m"], p["hoogte_goot_m"])
        P[f"{code}.goot_rechts"] = (p["x_rechts_m"], p["y_voorgevel_m"], p["hoogte_goot_m"])
        P[f"{code}.voet_links"] = (p["x_links_m"], p["y_voorgevel_m"], 0)
        P[f"{code}.voet_rechts"] = (p["x_rechts_m"], p["y_voorgevel_m"], 0)
        P[f"{code}.top"] = (p["assen_voor_m"][1], p["y_voorgevel_m"], p["topgevel_hoogte_m"])
        # voorste eind van de nok (met piron): de nok loopt haaks op de voorgevel
        ins = (p["hoogte_nok_m"] - p["hoogte_goot_m"]) / math.tan(math.radians(p["dakhelling_graden"]))
        P[f"{code}.nok_voor"] = ((p["x_links_m"] + p["x_rechts_m"]) / 2, p["y_voorgevel_m"] - 0.3 + ins, p["hoogte_nok_m"])
        P[f"{code}.nok_achter"] = ((p["x_links_m"] + p["x_rechts_m"]) / 2, p["y_voorgevel_m"] + p["diepte_m"] + 0.3 - ins, p["hoogte_nok_m"])
        for naam in ("spits", "torengoot", "goot_links", "goot_rechts", "top", "nok_voor", "nok_achter"):
            x, y, z = P[f"{code}.{naam}"]
            P[f"{code}.{naam}"] = (x, y, z + p.get("peil_m", 0.0))
    P.update(_perronkap(D["perronzijde"]))
    P.update(_tunnel(D["perronzijde"]))
    P.update(_midden(D["perronzijde"]))
    return P


def _midden(p):
    """Punten op het middenperron (C5). De kolommen heten naar hun x, met o (rij aan de kant van het station) of w (de andere rij).

    voet_x_rij        hart van de kolom, waar de voet op de vloer staat
    plint_x_rij       hart van de kolom, bovenkant van het rechte deel van de voet
    ring_x_rij        hart van de kolom, bovenste ring onder het karbeel
    band_x_rij        hart van de kolom, midden van de sierband met de bouten
    beugel_x_n_rij    gootbeugel C, tussen de twee bouten; n = 1 tot 6, van spant x naar het noorden
    hang_x_n          trekstang bij de vier hangstangen, van oost (1) naar west (4)
    slot_x            midden van de trekstang, hart van het spanslot
    dakvoet_kant_rij  uiteinde van de versierde rand langs de kopboog, bovenkant (kant: zuid of noord)
    luifel_kant_rij   uiteinde van de rand langs de luifel, bovenkant
    zuid_x_rij        voet van een kolom op het zuideinde van het hoofdperron
    gebouw.hoek_*     voet van de hoeklisene aan de kant van het station: noord of zuid
    gebouw.liseen_*   voet van een tussenlisene aan die kant, noordelijke rand; van zuid naar noord genummerd
    """
    kap = next((k for k in p["kappen"] if k["naam"] == "middenperron"), None)
    d = p.get("middenperron", {}).get("gebouwtjes")
    if not kap or not d:
        return {}
    P, vloer = {}, dict(p["middenperron"]["dwars_m"][0][1:])
    (x0, x1), stap = kap["x_m"], kap["spantafstand_m"]
    for y, rij in zip(kap["y_m"], "ow"):
        for i in range(round((x1 - x0) / stap) + 1):
            x = x0 + i * stap
            for naam, h in (("voet", 0.93), ("plint", 1.117), ("ring", 3.362), ("band", 2.0)):       # +0,93: vloer bij de kolommen (3348-1 scan 02)
                P[f"{naam}_{x:.0f}_{rij}"] = (x, y, h)
    # gootbeugels C, van het spant naar het noorden genummerd 1 tot en met 6
    g, li = kap["goot"], kap["lichtband"]
    us = li["stoel_u_m"] + [2 * li["midden_m"] - u for u in li["stoel_u_m"][::-1]]
    for y, rij, naar in zip(kap["y_m"], "ow", (-1, 1)):
        for i in range(round((x1 - x0) / stap)):
            for n, u in enumerate(us, 1):
                P[f"beugel_{x0 + i * stap:.0f}_{n}_{rij}"] = (x0 + i * stap + u, y + naar * (g["beugel_c_m"][5][0] + g["beugel_c_dik_m"] / 2), g["beugel_c_bout_m"][1])
    as_, pen = sum(kap["y_m"]) / 2, kap["spant"]["pen_m"][1]
    for i in range(round((x1 - x0) / stap) + 1):
        x = x0 + i * stap
        P[f"slot_{x:.0f}"] = (x, as_, pen)
        for n, dy in enumerate((-3.95, -1.36, 1.36, 3.95), 1):
            P[f"hang_{x:.0f}_{n}"] = (x, as_ + dy, pen)
    for kant, x, uit in (("zuid", x0, -1), ("noord", x1, 1)):
        for y, rij, naar in zip(kap["y_m"], "ow", (-1, 1)):
            P[f"dakvoet_{kant}_{rij}"] = (x + uit * 0.10, y + naar * 0.535, 6.61)
            P[f"luifel_{kant}_{rij}"] = (x + uit * 0.40, y + naar * 2.86, 5.25)
    for g in d["gebouw"]:
        y, h = g["y_m"][0], vloer[54.50]
        P[f"{g['naam']}.hoek_zuid"], P[f"{g['naam']}.hoek_noord"] = (g["x_m"][0], y, h), (g["x_m"][1], y, h)
        for i, x in enumerate(g["liseen_x_m"], 1):
            P[f"{g['naam']}.liseen_{i}"] = (x + d["liseen_m"] / 2, y, h)
    # het losse zuideinde van het hoofdperron, met kolommen in twee rijen: e (kant van het gebouw) en s (spoor)
    hoofd = next(k["lage_kap"] for k in p["kappen"] if "lage_kap" in k)
    for y, rij in zip(hoofd["goot_y_m"], "es"):
        for x in range(-165, -100, 10):
            P[f"zuid_{x}_{rij}"] = (x, y, 0.945)
    return {f"midden.{n}": (x, y, p["peil_z_m"] + h) for n, (x, y, h) in P.items()}


def _tunnel(p):
    """Punten op de dekplaat van de tunneltoegang: overal de rand waar de afgeschuinde kant begint.

    knik_perron, knik_gevel         muur tussen helling en trap, waar de plaat met de trap mee daalt
    helling_perron                  begin van de helling, plaat onder de kolommen, bovenkant aan de kant van de helling
    helling_binnen, helling_buiten  begin van de helling, kop van de plaat aan de gevelkant, onder de afgeschuinde kant
    zijtrap_zuid, zijtrap_noord     koppen van die plaat naast de zijtrap, hoek aan de helling, onder de afgeschuinde kant
    overdekking                     plaat onder de kolommen waar de overdekking begint, bovenkant
    """
    if "tunnel" not in p:
        return {}
    d, peil = p["tunnel"]["dekplaat"], p["peil_z_m"]
    t, kolom, zuid, noord = d["schuin_m"], *d["stuk"][:3]
    (x, h), (y0, y1) = next((q["lijn_m"][1], q["dwars_m"]) for q in d["stuk"] if len(q["lijn_m"]) == 4)
    P = {"knik_perron": (x, y1 - t, h), "knik_gevel": (x, y0 + t, h)}
    (xa, h), (xb, _) = kolom["lijn_m"]
    P["helling_perron"], P["overdekking"] = (xa + t, kolom["dwars_m"][0] + t, h), (xb, kolom["dwars_m"][0] + t, h)
    (xa, h), (xb, _) = zuid["lijn_m"]
    y0, y1 = zuid["dwars_m"]
    P.update(helling_binnen=(xa, y1, h - t), helling_buiten=(xa, y0, h - t), zijtrap_zuid=(xb, y1, h - t))
    P["zijtrap_noord"] = (noord["lijn_m"][0][0], y1, h - t)
    return {f"tunnel.{n}": (x, y, peil + z) for n, (x, y, z) in P.items()}


def _perronkap(p):
    """Punten op de spanten van de hoge kap, per x van het spant.

    oor         rand van het oor bij de trekstang, gevelkant
    pen, penw   pen van de trekstang, gevelkant en rij 1
    voet        binnenkant van de voet op de console, gevelkant
    hang5, 3    onderste eind van de hangstangen bij knooppunt 5 en 3, gevelkant
    kapiteel    hart van de kolom van rij 1, onder de kast
    kolom_ring, kolom_band, kolom_voet   hart van die kolom: bovenste ring van de schacht, bouten in de sierband, ring op de voet
    luifel_boven, luifel_onder   uiteinde van het karbeel onder de luifel, per x van de kolom in rij 2
    eindvenster middelste licht van boog 1 (spoorkant) tot 4 (gevelkant) in de eindmuur aan de noordkant
    ruit        kruising van twee ruitroeden in de lichtband: ruit_<spant links>_<raam 1-4>_<kolom>_<rij van boven>, in halve ruiten
    """
    kap = next((k for k in p["kappen"] if k["naam"] == "hoofdperron"), None)
    if not kap or "spant" not in kap:
        return {}
    sp, peil = kap["spant"], p["peil_z_m"]
    y = p["y_gevel_m"] + kap["as_oost_uit_gevel_m"]
    P = {}
    vorm = Spantvorm(sp)
    for i, yv in enumerate(kap.get("eindvenster_y_m", []), 1):
        P[f"kap.eindvenster_{i}"] = (kap["x_m"][1], yv, peil + kap["eindvenster_midden_m"])
    for x in kap["spant_x_m"]:
        P[f"kap.oor_{x:.0f}"] = (x, y + sp["pen_m"][0] + sp["oor_straal_m"], peil + sp["pen_m"][1])
        P[f"kap.oorw_{x:.0f}"] = (x, y + 2 * sp["halve_overspanning_m"] - sp["pen_m"][0] - sp["oor_straal_m"], peil + sp["pen_m"][1])
        P[f"kap.pen_{x:.0f}"] = (x, y + sp["pen_m"][0], peil + sp["pen_m"][1])
        P[f"kap.penw_{x:.0f}"] = (x, y + 2 * sp["halve_overspanning_m"] - sp["pen_m"][0], peil + sp["pen_m"][1])
        # zuidelijke rand van de flens, waar het ijzer in de lijst van de console verdwijnt
        zv, (s0, z0), (s1, z1) = kap["console"]["voet_z_m"], sp["oost"]["been_onder_m"], sp["oost"]["been_boven_m"]
        P[f"kap.voet_{x:.0f}"] = (x - sp["flens_m"][0] / 2, y + s0 + (s1 - s0) * (zv - z0) / (z1 - z0), peil + zv)
        for knoop, a, lang in zip((5, 3), (vorm.a5, vorm.a3), sp["hangstang_lang_m"]):
            s, z = vorm.pen_hang(a)
            P[f"kap.hang{knoop}_{x:.0f}"] = (x, y + s, peil + z - lang)
        for naam, h in kap["kolom"]["ijk_h_m"].items():
            P[f"kap.kolom_{naam}_{x:.0f}"] = (x, y + 2 * sp["halve_overspanning_m"], peil + h)
        P[f"kap.kapiteel_{x:.0f}"] = (x, y + 2 * sp["halve_overspanning_m"], peil + sp["west"]["been_onder_m"][1])
    # uiteinde van het karbeel onder de luifel, zuidelijke rand van de flens
    lk = kap["lage_kap"]
    ka, helling = lk["karbeel"], math.atan(lk["karbeel"]["helling"])
    for i in range(round((lk["rij2_x_m"][1] - lk["rij2_x_m"][0]) / lk["veld_m"]) + 1):
        x = lk["rij2_x_m"][0] + i * lk["veld_m"]
        for kant, u, v in zip(("boven", "onder"), ka["eind_u_m"], (ka["hoog_m"] / 2, -ka["hoog_m"] / 2)):
            P[f"kap.luifel_{kant}_{x:.0f}"] = (x - ka["flens_m"][0] / 2, lk["goot_y_m"][1] + u * math.cos(helling) - v * math.sin(helling),
                                               peil + ka["hartlijn_h_m"] + u * math.sin(helling) + v * math.cos(helling))
    lb = kap.get("lichtband")
    if lb:
        half, h = lb["ruit_m"] / 2, 2 * lb["knoop_boven_m"][-1]
        ramen = [o[0] for o in lb["opening_m"]] + [h - o[1] for o in lb["opening_m"][::-1]]
        for x in kap["spant_x_m"][:-1]:
            for r, u in enumerate(ramen):
                for i in range(1, 10):
                    for j in range(2 - i % 2, 10, 2):
                        P[f"kap.ruit_{x:.0f}_{r + 1}_{i}_{j}"] = (x + u + i * half, y + 2 * sp["halve_overspanning_m"] + lb["glas_c_m"],
                                                                 peil + lb["opening_z_m"][1] - j * half)
    return P
