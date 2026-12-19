import json, collections, re, csv
G={"Keizer Karelplein":"Keizer Karelplein","Oranjesingel":"Singels","Nassausingel":"Singels","Van Schaeck Mathonsingel":"Singels","Kronenburgersingel":"Singels","St. Canisiussingel":"Singels","Bijleveldsingel":"Singels","Wilhelminasingel":"Singels","Stationsweg":"Singels","Berg en Dalseweg":"Berg en Dalseweg"}
P=[("<1900",0,1899),("1900-19",1900,1919),("1920-29",1920,1929),("1930-39",1930,1939),("1940-43",1940,1943)]
c=collections.defaultdict(collections.Counter); per=collections.defaultdict(collections.Counter); words=collections.Counter(); rows=[]
for l in open("recs.jsonl"):
    r=json.loads(l)
    ys=[int(m) for d in r["date"] for m in re.findall(r"(?<!\d)(1[5-9]\d\d|20\d\d)(?!\d)",d)]
    if not ys: continue
    a,z=min(ys),max(ys); m=(a+z)//2
    if z-a>15 or m>1943: continue
    ss={re.sub(r"\s*\(.*","",x.get("streetAddress","").strip()) for x in r["loc"]}
    name=(r["name"] or [""])[0]
    for s in ss:
        if s in G:
            g=G[s]
            for lab,a0,z0 in P:
                if a0<=m<=z0: c[g][lab]+=1; per[s][lab]+=1
            rows.append((g,s,r["ident"][0] if r["ident"] else "",a,z,(r["type"] or [""])[0],name[:200],r["id"]))
            if g=="Berg en Dalseweg":
                for w in re.findall(r"(Canisius ?[Cc]ollege|Sterreschans|Huize [A-Z]\w+|Villa [A-Z]\w+|[A-Z]\w+kerk|[A-Z]\w+klooster|[Hh]otel [A-Z]\w+|[Tt]ramremise|remise|Mariënbosch|Wilhelmina ?ziekenhuis|Pensionaat \w+|Julianapark|Mater Dei|Berchmanianum|Nebo|[Ss]chool)",name): words[w]+=1
for g in c: print(g,[c[g][l] for l,_,_ in P],sum(c[g].values()))
for s in per: print("  ",s,[per[s][l] for l,_,_ in P])
print(words.most_common(25))
w=csv.writer(open("singels_kkplein_bergendalseweg_voor_1944.csv","w",newline="")); w.writerow(["gebied","straat","documentnummer","jaar_van","jaar_tot","type","titel","url"]); [w.writerow(r) for r in sorted(rows,key=lambda x:(x[0],x[1],x[3]))]
print(len(rows))
