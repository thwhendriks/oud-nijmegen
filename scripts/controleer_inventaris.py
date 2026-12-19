"""Controleert de inventaris. Draait automatisch bij elke pull request."""
import csv, sys, os
D=sys.argv[1] if len(sys.argv)>1 else "inventaris"
STATUS={"geïnventariseerd","bronnen verzameld","massamodel","gevel gemodelleerd","gedetailleerd","gecontroleerd"}
LOT={"bewaard","verwoest feb 1944","verwoest sep 1944","gesloopt na 1945","verbouwd","te onderzoeken"}
ABC={"","A","B","C"}
fout=[]
def check(naam, prefix, verplicht, abc=False):
    rows=list(csv.DictReader(open(os.path.join(D,naam),newline="")))
    ids=set()
    for i,r in enumerate(rows, start=2):
        w=f"{naam} regel {i}"
        for k in verplicht:
            if not (r.get(k) or "").strip(): fout.append(f"{w}: kolom '{k}' is leeg")
        if not r.get("id","").startswith(prefix): fout.append(f"{w}: id moet beginnen met {prefix}")
        if r.get("id") in ids: fout.append(f"{w}: id {r.get('id')} komt twee keer voor")
        ids.add(r.get("id"))
        if r.get("status") not in STATUS: fout.append(f"{w}: status '{r.get('status')}' is geen geldige waarde")
        if r.get("lot_na_1939") not in LOT: fout.append(f"{w}: lot_na_1939 '{r.get('lot_na_1939')}' is geen geldige waarde")
        if abc and r.get("betrouwbaarheid_ABC","") not in ABC: fout.append(f"{w}: betrouwbaarheid_ABC moet A, B, C of leeg zijn")
    return len(rows)
n1=check("straten.csv","S",["id","gebied","straat","status","lot_na_1939"])
n2=check("gebouwen.csv","G",["id","gebied","straat","gebouw","status","lot_na_1939"],abc=True)
if fout:
    print("\n".join(fout)); print(f"\n{len(fout)} fout(en) gevonden."); sys.exit(1)
print(f"In orde: {n1} straten en {n2} gebouwen.")
