import json, collections, re, csv
bins=[(1850,1889),(1890,1899),(1900,1909),(1910,1919),(1920,1929),(1930,1939),(1940,1943),(1944,1949)]
c=collections.Counter(); typ=collections.Counter(); rows=[]; kw=collections.Counter()
for l in open("recs.jsonl"):
    r=json.loads(l)
    ys=[int(m) for d in r["date"] for m in re.findall(r"(?<!\d)(1[5-9]\d\d|20\d\d)(?!\d)",d)]
    if not ys: continue
    a,z=min(ys),max(ys)
    if z-a>15: continue
    ss={x.get("streetAddress","").strip() for x in r["loc"]}
    name=(r["name"] or [""])[0]
    hit = any(s.startswith("Stationsplein") for s in ss) or re.search(r"\b(station|stationsgebouw|spoorwegstation)\b", name, re.I)
    if not hit: continue
    m=(a+z)//2
    for b0,b1 in bins:
        if b0<=m<=b1:
            c[f"{b0}-{b1}"]+=1
            if m<1944:
                for t in r["type"]: typ[t]+=1
                rows.append((r["ident"][0] if r["ident"] else "",a,z,(r["type"] or [""])[0],name[:200],r["id"]))
                kw["interieur" if re.search("interieur|hal|wachtkamer|restauratie",name,re.I) else "luchtfoto" if "uchtfoto" in name else "overig"]+=1
for b0,b1 in bins: print(f"{b0}-{b1}", c[f"{b0}-{b1}"])
print(typ.most_common(8), kw)
for r in rows[:0]: print(r)
import random; random.seed(1)
for r in random.sample(rows,14): print(r[1],r[3],"|",r[4][:120])
with open("/dev/null","w") as f: pass
w=csv.writer(open("station_voor_1944.csv","w",newline="")); w.writerow(["documentnummer","jaar_van","jaar_tot","type","titel","url"]); [w.writerow(r) for r in sorted(rows,key=lambda x:x[1])]
print(len(rows))
