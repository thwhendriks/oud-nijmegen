"""Hoofdmaten: rekent de afgelezen maten van gebouw.toml om naar de gebouwde maten, met de regels uit schaal.toml (#195, beslispunt 0.1.9).

Elke maat valt onder precies een regel. Een maat zonder regel, onder twee regels, of met een blad dat voor die richting geen factor heeft,
geeft een Schaalfout. Zolang er regels van de soort "nagaan" zijn, weigert schaal() te rekenen.

Los te draaien, zonder Blender:  python3 bouwlib/schaal.py [lijst.md]   controleert de regels en schrijft de lijst van alle maten die veranderen."""
import copy
import fnmatch
import sys
import tomllib
from pathlib import Path

MAP = Path(__file__).resolve().parents[1]
SOORTEN = ("hoogte", "diepte", "plaats", "eigen", "blijft", "nagaan")
MERK = "schaal_toegepast"


class Schaalfout(ValueError):
    pass


def lees(pad=None):
    with open(pad or MAP / "schaal.toml", "rb") as f:
        regels = tomllib.load(f)
    controleer_regels(regels)
    return regels


def gevelfactor():
    """Factor van 959-3205, voor hoogten die als vaste getallen in de code van een onderdeel staan."""
    return lees()["blad"]["HUA 959-3205"]["hoogte"]


def controleer_regels(s):
    for i, r in enumerate(s["regel"], 1):
        naam = f"regel {i} ({', '.join(r['deel'])}: {r['sleutels'][0]} ...)"
        if r["soort"] not in SOORTEN:
            raise Schaalfout(f"{naam}: onbekende soort {r['soort']}")
        if r["soort"] in ("hoogte", "diepte", "plaats"):
            if r.get("blad") not in s["blad"]:
                raise Schaalfout(f"{naam}: geen bekend blad ({r.get('blad')})")
            richting = "hoogte" if r["soort"] == "hoogte" else "diepte"
            if richting not in s["blad"][r["blad"]]:
                raise Schaalfout(f"{naam}: {r['blad']} heeft geen factor voor de {richting}")
        nodig = {"eigen": ("waarde", "bron"), "blijft": ("reden",), "nagaan": ("reden", "voorstel")}.get(r["soort"], ())
        for sleutel in nodig:
            if sleutel not in r:
                raise Schaalfout(f"{naam}: {sleutel} ontbreekt")
        onbekend = [d for d in r["deel"] if d != "*" and d not in s["delen"]]
        if onbekend:
            raise Schaalfout(f"{naam}: onbekend deel {onbekend}")


def bladeren(x, pad=()):
    """Alle getallen onder x, als (pad, waarde)."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from bladeren(v, pad + (k,))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from bladeren(v, pad + (str(i),))
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        yield pad, x


def past(patroon, pad):
    p = patroon.split(".")
    return len(p) <= len(pad) and all(fnmatch.fnmatchcase(a, b) for a, b in zip(pad, p))


def delen(g, s):
    """Naam en gegevens van elk onderdeel dat geschaald wordt. Een onbekend bouwdeel is een fout."""
    for d in g["bouwdeel"]:
        if d["naam"] in s["delen"]:
            yield d["naam"], d
        elif d["naam"] not in s["buiten"]:
            raise Schaalfout(f"bouwdeel {d['naam']} staat niet in schaal.toml")
    yield "venstertype", g["venstertype"]


def zoek_regel(s, deel, pad, gebruikt=None):
    for eigen in (True, False):         # een regel voor dit deel gaat voor een algemene
        raak = [(i, k) for i, r in enumerate(s["regel"]) if (deel in r["deel"] if eigen else "*" in r["deel"]) for k in r["sleutels"] if past(k, pad)]
        if len({i for i, _ in raak}) > 1:
            raise Schaalfout(f"{deel}.{'.'.join(pad)} valt onder meer dan een regel: {', '.join(k for _, k in raak)}")
        if raak:
            if gebruikt is not None:
                gebruikt.update(raak)
            return s["regel"][raak[0][0]]
    return None


def nieuw(s, r, waarde):
    soort = r["soort"]
    if soort == "eigen":
        return r["waarde"]
    if soort == "hoogte":
        van, tot, meer = r.get("rek_m", (0.0, 1.0, 0.0))
        rek = meer * min(1.0, max(0.0, (waarde - van) / (tot - van)))
        return round(waarde * s["blad"][r["blad"]]["hoogte"] + r.get("plus_m", 0.0) + rek, 4)
    if soort == "diepte":
        return round(waarde * s["blad"][r["blad"]]["diepte"], 4)
    if soort == "plaats":
        return round(s["vast_y_m"] - (s["vast_y_m"] - waarde) * s["blad"][r["blad"]]["diepte"], 4)
    return waarde


def overzicht(g, s, gebruikt=None):
    """(deel, pad, waarde, nieuwe waarde, regel) van elke maat. Alle maten zonder regel samen in een fout."""
    uit, los = [], []
    for deel, d in delen(g, s):
        for pad, w in bladeren(d):
            r = zoek_regel(s, deel, pad, gebruikt)
            if r is None:
                los.append(f"{deel}.{'.'.join(pad)} = {w}")
            else:
                uit.append((deel, pad, w, nieuw(s, r, w), r))
    if los:
        raise Schaalfout(f"{len(los)} maten zonder regel en blad in schaal.toml:\n  " + "\n  ".join(los))
    return uit


def schaal(g, s=None):
    """Geeft een kopie van g met de gebouwde maten. Twee keer toepassen is een fout."""
    if MERK in g:
        raise Schaalfout("deze maten zijn al omgerekend")
    s = s or lees()
    rijen = overzicht(g, s)
    open_ = [r for r in s["regel"] if r["soort"] == "nagaan"]
    if open_:
        raise Schaalfout(f"nog {len(open_)} regels om na te gaan:\n  " + "\n  ".join(f"{r['deel'][0]}: {r['reden']}" for r in open_))
    g = copy.deepcopy(g)
    doel = dict(delen(g, s))
    for deel, pad, w, n, _ in rijen:
        if n == w:
            continue
        x = doel[deel]
        for k in pad[:-1]:
            x = x[int(k)] if isinstance(x, list) else x[k]
        x[int(pad[-1]) if isinstance(x, list) else pad[-1]] = n
    g[MERK] = True
    return g


def hal(data, s, y_gevel):
    """Zet de plaatsen tussen plein en perron in interieur.toml (data) om naar de gebouwde hal. Geeft de nieuwe hallijnen (plein, perron).

    Een sleutel uit schaal.toml [hal] die niet bestaat, of een getal dat twee keer aan de beurt komt, is een fout."""
    h = s["hal"]
    f, (oud, nieuw_) = s["blad"][h["blad"]]["diepte"], h["perronvlak_m"]
    d0, a0 = h["hallijn_m"]
    wand = data["wandpijlers"]

    def y(v):
        return nieuw_ - (oud - v) * f
    d1, a1 = y(d0 + wand["plein"]["vlak_m"]) - wand["plein"]["vlak_m"], nieuw_ + wand["perron"]["vlak_m"]
    if not y_gevel < d1 < a1 < s["vast_y_m"]:
        raise Schaalfout(f"de hal ({d1:.2f} tot {a1:.2f}) past niet tussen de gevels ({y_gevel:.2f} en {s['vast_y_m']:.2f})")
    soorten = {"plaats": y, "tegengesteld": lambda v: -y(-v), "lengte": lambda v: v * f, "vanaf_plein": lambda v: y(d0 + v) - d1,
               "voor_plein": lambda v: d1 - y(d0 - v), "vanaf_perron": lambda v: a1 - y(a0 - v)}
    maten, klaar = list(bladeren(data)), set()
    for soort, reken in soorten.items():
        for patroon in h[soort]:
            raak = [(pad, w) for pad, w in maten if past(patroon, pad)]
            if not raak:
                raise Schaalfout(f"[hal] {patroon} staat niet in interieur.toml")
            for pad, w in raak:
                if pad in klaar:
                    raise Schaalfout(f"[hal] {'.'.join(pad)} wordt twee keer omgerekend")
                klaar.add(pad)
                x = data
                for k in pad[:-1]:
                    x = x[int(k)] if isinstance(x, list) else x[k]
                x[int(pad[-1]) if isinstance(x, list) else pad[-1]] = round(reken(w), 4)
    m = data["lampen"]      # de lamp hangt aan de middenboog: die is nu iets smaller
    m["boogstraal_m"] = round(data["zuilen"]["hart_y_m"] / 2 - data["bogen"]["aanzet_m"], 4)
    return round(d1, 4), round(a1, 4)


def kamers(data, s, z_vloer):
    """Zet de eenvoudige kamers van interieur.toml, [kamers], om naar de gebouwde maten: plaatsen tussen plein en perron en hoogten."""
    k, r = data["kamers"], s["kamers"]
    vast, hoogte, (west, oost) = s["vast_y_m"], s["blad"][r["hoogte"]]["hoogte"], r["vleugels_x_m"]
    vleugel, hoekgebouw = (s["blad"][r[n]]["diepte"] for n in ("diepte", "diepte_hoekgebouw"))

    def y(v, f):
        return v if isinstance(v, str) else round(vast - (vast - v) * f, 4)
    for d in k["kamer"]:
        x0, x1 = d["x_m"]
        f = hoekgebouw if "eind" in (x0, x1) or x0 < west or x1 > oost else vleugel
        d["y_m"] = [y(v, f) for v in d["y_m"]]
        for naam, om in (("balken_y_m", lambda v: y(v, f)), ("deuren", lambda q: [q[0], *(y(v, f) if q[0] in ("west", "oost") else v for v in q[1:])]),
                         ("meubels", lambda q: [*q[:2], y(q[2], f), y(q[3], f), q[4]])):
            if naam in d:
                d[naam] = [om(q) for q in d[naam]]
    k["gevels_m"]["plein"] = y(k["gevels_m"]["plein"], vleugel)
    k["lagen"] = {n: [z if z == z_vloer else round(z * hoogte, 4) for z in peilen] for n, peilen in k["lagen"].items()}


def getal(x):
    return f"{x:.3f}".rstrip("0").rstrip(".").replace(".", ",")


def lijst(rijen, open_punten=()):
    """Markdown: per bouwdeel elke maat die verandert, en wat nog nagegaan moet worden. Getallen onder dezelfde sleutel staan bij elkaar."""
    uit = ["# Maten die meegaan in de hoofdmatenronde (#195)", "",
           "Gemaakt met `python3 bouwlib/schaal.py lijst.md` uit `gebouw.toml` en `schaal.toml`. Niet met de hand wijzigen.", "",
           "Gemaakt op de stand van main met #205 en PR 210, 211, 215, 217 en 221.", ""]
    vragen = []
    for deel in dict.fromkeys(r[0] for r in rijen):
        eigen = [r for r in rijen if r[0] == deel]
        uit += [f"## {deel}", "", f"{sum(r[4]['soort'] == 'blijft' for r in eigen)} maten blijven staan.", "", "| Maat | Nu | Wordt | Soort | Blad of bron |", "|---|---|---|---|---|"]
        groep = {}
        for _, pad, w, n, r in eigen:
            if r["soort"] == "blijft":
                continue
            groep.setdefault((".".join(p for p in pad if not p.isdigit()), id(r)), [r, [], []])
            g = groep[(".".join(p for p in pad if not p.isdigit()), id(r))]
            g[1].append(getal(w))
            g[2].append(getal(n))
        for (sleutel, _), (r, oud, nw) in groep.items():
            na = r["soort"] == "nagaan"
            if na and r not in vragen:
                vragen.append(r)
            uit.append(f"| `{sleutel}` | {' / '.join(oud)} | {'**nagaan**' if na else ' / '.join(nw)} | {r['soort']} | {r.get('blad') or r.get('bron') or f'zie punt {vragen.index(r) + 1}'} |")
        uit.append("")
    uit += ["## Nog na te gaan bij de bouw", ""] + ([] if vragen else ["Niets; alle maten hebben een regel."]) + [f"{i}. **{', '.join(r['deel'])}.** {r['reden']}. *Voorstel:* {r['voorstel']}." for i, r in enumerate(vragen, 1)]
    uit += ["", "## Open punten", ""] + [f"- **{r['waar']}.** {r['punt']}. *Nu:* {r['nu']}." for r in open_punten]
    return "\n".join(uit)


if __name__ == "__main__":
    with open(MAP / "gebouw.toml", "rb") as f:
        g_ = tomllib.load(f)
    s_, gebruikt_ = lees(), set()
    rijen_ = overzicht(g_, s_, gebruikt_)
    for soort_ in SOORTEN:
        print(f"{soort_:8}{sum(r[4]['soort'] == soort_ for r in rijen_):6}")
    for i_, r_ in enumerate(s_["regel"]):
        dood = [k for k in r_["sleutels"] if (i_, k) not in gebruikt_]
        if dood:
            print(f"let op, sleutels zonder maat in regel {i_ + 1} ({r_['deel'][0]}, {r_['soort']}): {', '.join(dood)}")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(lijst(rijen_, s_.get("open_punt", ())) + "\n")
