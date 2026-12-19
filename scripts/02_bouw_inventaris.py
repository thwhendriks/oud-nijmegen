import json, collections, re, csv, os, sys
Z={}
def add(z,s):
    for x in s.split("|"): Z[x.strip()]=z
add("1 Stadshart","Grote Markt|Korte Burchtstraat|Lange Burchtstraat|Burchtstraat|St. Stevenskerkhof|Broerstraat|Molenstraat|Korte Molenstraat|Houtstraat|Augustijnenstraat|Bloemerstraat|Ziekerstraat|Stikke Hezelstraat|Mariënburg|Platenmakersstraat|Pauwelstraat|Lange Nieuwstraat|Korte Nieuwstraat|Nieuwstraat|Koningstraat|Lange Koningstraat|Korte Koningstraat|Oude Koningstraat|Scheidemakershof|Kerkboog|Kerkegasje|Hessenberg|Smetiusstraat|Tweede Walstraat|Eerste Walstraat|Kloosterstraat|Josephhof|Ruyterstraat|Snijderstraat|Strikstraat|Oude Varkensmarkt|Varkensmarkt|Titus Brandsmaplein|Dominikanenstraat|Marikenstraat")
add("2 Benedenstad","Waalkade|Grotestraat|Muchterstraat|Steenstraat|Vleeshouwerstraat|Lage Markt|Achter de Vismarkt|Vismarkt|Oude Haven|Ottengas|Nonnenstraat|Nonnenplaats|Lange Brouwerstraat|Korte Brouwerstraat|Keumegas|Ridderstraat|Priemstraat|Kannenmarkt|Papengas|Begijnenstraat|Bagijnengas|Pepergas|Peperstraat|Vinkegas|Karrengas|Rozengas|Bottelstraat|Kromme Elleboog|Zwanengas|Duivengas|Drakengas|Vlaamsegas|Maasstraat|Lombardstraat|Achter Valburg|Jodenberg|St. Anthoniusplaats|Observantenstraat|Steenbergerstraat|Windmolenstraat|Grutberg|Wintersoord|Franseplaats|Korenmarkt")
add("3 Valkhof en Kelfkensbos","Valkhof|Valkhofplein|Kelfkensbos|Voerweg|Lindenberg|Hertogstraat|Hertogplein|St. Jorisstraat|Hunnerpark|Hunnerberg|Gerard Noodtstraat|Hoogstraat|Mr. Franckenstraat|Keizer Lodewijkplein")
add("4 Hezelstraten en Kronenburg","Lange Hezelstraat|Hezelstraat|Ganzenheuvel|Stockumstraat|Doddendaal|Pijkestraat|Regulierstraat|Nieuwe Markt|Nieuwe Marktstraat|Kronenburgerpark|Parkweg|Oude Stadsgracht|Korenbeurs")
add("5 Station","Stationsplein|Spoorstraat|Stieltjesstraat")
add("6 Singels en Keizer Karelplein","Keizer Karelplein|Oranjesingel|Nassausingel|Van Schaeck Mathonsingel|Kronenburgersingel|St. Canisiussingel|Bijleveldsingel|Wilhelminasingel|Stationsweg|In de Betouwstraat|Van Welderenstraat|Van Broeckhuysenstraat|Bisschop Hamerstraat")
add("7 Berg en Dalseweg","Berg en Dalseweg|Mariaplein")
L1="St. Annastraat|Keizer Karelplein|Van Schaeck Mathonsingel|Stationsplein|Spoorstraat|Kronenburgersingel|Korenbeurs|Lange Hezelstraat|Stikke Hezelstraat|Grote Markt|Korte Burchtstraat|Lange Burchtstraat|Kelfkensbos|St. Jorisstraat|Hunnerpark|Mr. Franckenstraat|Berg en Dalseweg".split("|")
P=[("voor_1900",0,1899),("1900_1919",1900,1919),("1920_1929",1920,1929),("1930_1939",1930,1939),("1940_1943",1940,1943)]
st=collections.defaultdict(collections.Counter); b=collections.defaultdict(lambda:{"n":0,"min":9999,"max":0,"p30":0})
RX=[r"\b((?:St\.? ?|Sint )?[A-Z][\w\.\-]*(?:kerk|kapel|poort|toren|beurs|kazerne|schouwburg|gasthuis|klooster|weeshuis|synagoge|fontein))\b",
    r"\b(Stadhuis|Waag|Boterwaag|Kerkboog|Latijnse School|Belvédère|Hoofdwacht|Arsenaal|Besiendershuis|Canisius ?[Cc]ollege|Vroom (?:&|en) Dreesmann|Concertgebouw|De Vereeniging|Postkantoor|Commanderie van St\.? Jan|Kruittoren|Brouwershuis|Vleeshal|Korenbeurs|Tramremise|Oranje[- ]Hotel|Hotel Keizer Karel)\b",
    r"\b((?:Grand Hotel|Hotel|Café|Warenhuis|Bioscoop|Sociëteit|Museum|Lunchroom|Restaurant|Apotheek|Drogisterij|Boekhandel|Bakkerij|Magazijn)(?: (?:de|het|'t|van|den))?(?: [A-Z][\w'\-\.]+){1,2})"]
def norm(n):
    n=re.sub(r"\s+"," ",n).strip(" .,")
    n=re.sub(r"^Canisius ?[Cc]ollege$","Canisius College",n); n=re.sub(r"^St\.? ?","St. ",n) if n.startswith("St") and not n.startswith(("Stad","Station","Stevens","Stoom","Stads")) else n
    return n
for l in open(sys.argv[1]):
    r=json.loads(l)
    ys=[int(m) for d in r["date"] for m in re.findall(r"(?<!\d)(1[5-9]\d\d|20\d\d)(?!\d)",d)]
    if not ys: continue
    a,z=min(ys),max(ys); m=(a+z)//2
    if z-a>15 or m>1943 or m<1850: continue
    ss={re.sub(r"\s*\(.*","",x.get("streetAddress","").strip()) for x in r["loc"] if x.get("addressLocality","Nijmegen")=="Nijmegen"}
    ss={s for s in ss if s in Z}
    if not ss: continue
    name=(r["name"] or [""])[0]
    for s in ss:
        for lab,a0,z0 in P:
            if a0<=m<=z0: st[s][lab]+=1
    found={norm(x) for rx in RX for x in re.findall(rx,name)}
    if len(ss)==1:
        s=next(iter(ss))
        for f in found:
            if len(f)<4 or f in ("Sint","St."): continue
            e=b[(Z[s],s,f)]; e["n"]+=1; e["min"]=min(e["min"],a); e["max"]=max(e["max"],z); e["p30"]+= 1930<=m<=1943
# ---- Uitvoer. Handwerk blijft staan: alleen de tellingen worden ververst. ----
out=sys.argv[2]; os.makedirs(out,exist_ok=True)
PER=[l for l,_,_ in P]
def load(path):
    return list(csv.DictReader(open(path,newline=""))) if os.path.exists(path) else []
def merge(path, fields, new, key, prefix, width, manual):
    """new: dict key -> dict met gegenereerde kolommen. Bestaande regels houden id en handkolommen."""
    old=load(path); seen=set(); res=[]
    nxt=max([int(r["id"][len(prefix):]) for r in old if r.get("id","").startswith(prefix)]+[0])+1
    for r in old:
        k=key(r); seen.add(k)
        if k in new:
            for c,v in new[k].items():
                if c not in manual or not r.get(c): r[c]=v
            r["in_brondata"]="ja"
        else:
            r["in_brondata"]="nee"
        if not r.get("id"): r["id"]=f"{prefix}{nxt:0{width}d}"; nxt+=1
        res.append(r)
    for k,v in new.items():
        if k in seen: continue
        v=dict(v); v["id"]=f"{prefix}{nxt:0{width}d}"; nxt+=1; v["in_brondata"]="ja"; res.append(v)
    res.sort(key=lambda r:r["id"])
    w=csv.DictWriter(open(path,"w",newline=""),fieldnames=fields,extrasaction="ignore"); w.writeheader()
    for r in res: w.writerow({f:r.get(f,"") for f in fields})
    return res
# straten
news=collections.OrderedDict()
tmp=[]
for s,c in st.items():
    tot=sum(c.values()); n30=c["1930_1939"]+c["1940_1943"]
    d="goed" if n30>=100 else "redelijk" if n30>=25 else "dun"
    row={"gebied":Z[s],"straat":s,"aan_tramlijn_1":"ja" if s in L1 else "nee","totaal_voor_1944":tot,"dekking_1930_1943":d,
         "lot_na_1939":"te onderzoeken","status":"geïnventariseerd","opgepakt_door":""}
    row.update({l:c[l] for l in PER}); tmp.append(row)
for row in sorted(tmp,key=lambda r:(r["gebied"],-r["totaal_voor_1944"])): news[row["straat"]]=row
SF=["id","gebied","straat","aan_tramlijn_1"]+PER+["totaal_voor_1944","dekking_1930_1943","lot_na_1939","status","opgepakt_door","in_brondata"]
srows=merge(out+"/straten.csv",SF,news,lambda r:r["straat"],"S",3,{"gebied","lot_na_1939","status","opgepakt_door"})
# gebouwen
newb=collections.OrderedDict()
tmp=[{"gebied":k[0],"straat":k[1],"gebouw":k[2],"records_voor_1944":v["n"],"records_1930_1943":v["p30"],"oudste_jaar":v["min"],"jongste_jaar":v["max"],
      "herkomst_naam":"kandidaat - naam controleren","lot_na_1939":"te onderzoeken","betrouwbaarheid_ABC":"","status":"geïnventariseerd","opgepakt_door":""}
     for k,v in b.items() if v["n"]>=3]
for row in sorted(tmp,key=lambda r:(r["gebied"],r["straat"],-r["records_voor_1944"])): newb[(row["straat"],row["gebouw"])]=row
BF=["id","gebied","straat","gebouw","records_voor_1944","records_1930_1943","oudste_jaar","jongste_jaar","herkomst_naam","lot_na_1939","betrouwbaarheid_ABC","status","opgepakt_door","in_brondata"]
brows=merge(out+"/gebouwen.csv",BF,newb,lambda r:(r["straat"],r["gebouw"]),"G",4,{"gebied","herkomst_naam","lot_na_1939","betrouwbaarheid_ABC","status","opgepakt_door"})
# gebieden: samenvatting, volledig gegenereerd
agg=collections.defaultdict(lambda:[0,0,0,0])
for r in srows:
    a=agg[r["gebied"]]; a[0]+=1; a[1]+=int(r["totaal_voor_1944"] or 0); a[2]+=int(r["1930_1939"] or 0)+int(r["1940_1943"] or 0)
for r in brows: agg[r["gebied"]][3]+=1
w=csv.writer(open(out+"/gebieden.csv","w",newline="")); w.writerow(["gebied","aantal_straten","records_voor_1944","records_1930_1943","gebouwen"])
for z in sorted(agg): w.writerow([z]+agg[z])
print("straten",len(srows),"gebouwen",len(brows))
