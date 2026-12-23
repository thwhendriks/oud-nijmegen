"""Benoemde punten op het model, om camera's te ijken op een referentiefoto.

Een ijkpunt in gebouw.toml is [pixel_x, pixel_y, "naam"]. De plaats in meters
volgt uit de bouwdelen, zodat een gewijzigde maat vanzelf doorwerkt.
"""


import math

from .middenbouw_dak import Dak


def punten(D):
    m, r, t, l = D["middenbouw"], D["middenrisaliet"], D["traptoren"], D["luifel"]
    lv, rv_, lp, rp = D["linkervleugel"], D["rechtervleugel"], D["linkerpaviljoen"], D["rechterpaviljoen"]
    rv = r["voorsprong_m"]
    dak = Dak(m, r)
    P = {
        "top.leeuw": (0, -rv, r["hoogte_leeuw_m"]),
        "top.punt": (0, -rv, r["hoogte_top_m"]),
        "risaliet.lijst_links": (-r["topgevel_x_m"], -rv, r["hoogte_lijst_m"]),
        "risaliet.lijst_rechts": (r["topgevel_x_m"], -rv, r["hoogte_lijst_m"]),
        "risaliet.voet_links": (r["x_links_m"], -rv, 0),
        "risaliet.voet_rechts": (r["x_rechts_m"], -rv, 0),
        "klok.midden": (0, -rv, r["klok_hoogte_m"]),
        "midden.goot_links": (m["x_links_m"], 0, m["hoogte_goot_m"]),
        "midden.goot_rechts": (m["x_rechts_m"], 0, m["hoogte_goot_m"]),
        "midden.voet_links": (m["x_links_m"], 0, 0),
        "midden.nok_links": (-dak.xnok, dak.nok[0], dak.g + dak.n),
        "midden.nok_rechts": (dak.xnok, dak.nok[0], dak.g + dak.n),
        "toren.spits": (t["x_m"], t["y_m"], t["hoogte_spits_m"]),
        "toren.top": (t["x_m"], t["y_m"], t["hoogte_top_m"]),
        "toren.goot": (t["x_m"], t["y_m"], t["hoogte_goot_m"]),
        "toren.kraag": (t["x_m"], t["y_m"], t["hoogte_kraag_m"]),
        "toren.voet": (t["x_m"], t["y_m"] - t["straal_m"], 0),
        "luifel.rand_links": (m["x_links_m"], -l["uitsteek_m"], l["hoogte_rand_m"]),
        "luifel.hoek_links": (l["midden_x_links_m"] - l["uitsteek_zij_midden_m"], -rv - l["uitsteek_midden_m"], l["hoogte_rand_m"]),
        "luifel.hoek_rechts": (l["midden_x_rechts_m"] + l["uitsteek_zij_midden_m"], -rv - l["uitsteek_midden_m"], l["hoogte_rand_m"]),
        "luifel.rand_rechts": (t["x_m"] - t["straal_m"], -l["uitsteek_m"], l["hoogte_rand_m"]),
        "luifel.muur_links": (m["x_links_m"], 0, l["hoogte_muur_m"]),
        "luifel.klok": (0, -rv - l["uitsteek_midden_m"], l["klok_hoogte_m"]),
        "stoep.voet_midden": (0, -m["stoep_diepte_m"] - m["aantrede_m"] * (m["treden"] - 1), 0),
    }
    # Druiplijst onder de versnijding van de penanten: scherpe hoeken, op de foto goed aan te wijzen.
    for i, a in enumerate(m["penanten"]):
        for k, x in zip("lr", a["x"]):
            P[f"penant{i + 1}.{k}"] = (x, -a["uitsteek_m"][0], a["versnijding_m"][0][0])
    for i, a in enumerate(r["penanten"]):
        for j, (z0, _) in enumerate(a["versnijding_m"]):
            for s, kant in ((-1, "links"), (1, "rechts")):
                for k, x in zip("ab", a["x"]):
                    P[f"risaliet.penant{i + 1}.{kant}{j + 1}{k}"] = (s * x, -rv - a["uitsteek_m"][j], z0)
    for i, a in enumerate(m["raamassen_links_m"] + r["raamassen_m"] + m["raamassen_rechts_m"]):
        vooruit = -rv if a in r["raamassen_m"] else 0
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
    return P
