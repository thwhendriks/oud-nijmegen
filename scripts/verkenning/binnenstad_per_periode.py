import json, collections, re
C="""Waalkade|Grote Markt|Valkhof|Korte Burchtstraat|Lange Burchtstraat|Burchtstraat|Molenstraat|Korte Molenstraat|St. Stevenskerkhof|Kelfkensbos|Muchterstraat|Lange Hezelstraat|Stikke Hezelstraat|Hezelstraat|Mariënburg|Steenstraat|Vleeshouwerstraat|Grotestraat|Broerstraat|Lindenberg|Hertogstraat|Houtstraat|Bloemerstraat|Doddendaal|Lange Nieuwstraat|Ziekerstraat|Augustijnenstraat|Smetiusstraat|Ganzenheuvel|Nonnenstraat|Franseplaats|Oude Haven|Korenmarkt|Ottengas|Nieuwe Markt|Lange Brouwerstraat|Korte Brouwerstraat|Keumegas|Ridderstraat|Snijderstraat|Hessenberg|Platenmakersstraat|St. Anthoniusplaats|Gerard Noodtstraat|Strikstraat|Lage Markt|Achter de Vismarkt|Tweede Walstraat|Eerste Walstraat|Valkhofplein|Voerweg|Pauwelstraat|Stockumstraat|Priemstraat|Nieuwstraat|Korte Nieuwstraat|Vinkegas|Begijnenstraat|Papengas|Kannenmarkt|Regulierstraat|Koningstraat|Van Welderenstraat|In de Betouwstraat|Van Broeckhuysenstraat|Karrengas|Kloosterstraat|Bottelstraat|Rozengas|Kromme Elleboog|Vismarkt|Observantenstraat|Pijkestraat|Pepergas|Jodenberg|Titus Brandsmaplein|Oude Koningstraat|Lange Koningstraat|Korte Koningstraat|Nonnenplaats|Steenbergerstraat|Kerkegasje|Windmolenstraat|Zwanengas|Oude Varkensmarkt|Varkensmarkt|Josephhof|Ruyterstraat|Hunnerberg|Scheidemakershof|Kerkboog|Achter Valburg|Bagijnengas|Grutberg|Maasstraat|Lombardstraat|Wintersoord|St. Jorisstraat|Hoogstraat|Vlaamsegas|Peperstraat|Duivengas|Drakengas|Hertogplein|Plein 1944|Marikenstraat|Dominikanenstraat"""
C={s.strip() for s in C.split("|")}
def yr(r):
    ys=[int(m) for d in r["date"] for m in re.findall(r"(?<!\d)(1[5-9]\d\d|20\d\d)(?!\d)",d)]
    if not ys: return None,None
    return min(ys),max(ys)
bins=[(1500,1849),(1850,1869),(1870,1879),(1880,1889),(1890,1899),(1900,1909),(1910,1919),(1920,1929),(1930,1939),(1940,1943),(1944,1949),(1950,1959),(1960,1979)]
def b(y):
    for a,z in bins:
        if a<=y<=z: return f"{a}-{z}"
allc=collections.Counter(); cen=collections.Counter(); wide=0; cenwide=0; typ=collections.defaultdict(collections.Counter)
st=collections.defaultdict(collections.Counter); media=collections.Counter(); lucht=collections.Counter(); other=collections.Counter()
rows=[]
for l in open("recs.jsonl"):
    r=json.loads(l); a,z=yr(r)
    if a is None: continue
    ss={x["streetAddress"].strip() for x in r["loc"] if x.get("streetAddress") and x.get("addressLocality","Nijmegen")=="Nijmegen"}
    ss={re.sub(r"\s*\(.*","",s) for s in ss}
    isc=bool(ss & C)
    if z-a>15:
        wide+=1; cenwide+=isc; continue
    k=b((a+z)//2)
    if not k: continue
    allc[k]+=1
    if any("uchtfoto" in t for t in r["about"]) or any("uchtfoto" in n for n in r["name"]): lucht[k]+=1
    if isc:
        cen[k]+=1
        for t in r["type"]: typ[k][t]+=1
        for s in ss & C: st[s][k]+=1
        media[(k, bool([i for i in r["image"] if i]))]+=1
        rows.append((r["ident"][0] if r["ident"] else "", a, z, ";".join(sorted(ss&C)), (r["type"] or [""])[0], (r["name"] or [""])[0][:200], r["id"]))
    else:
        if (a+z)//2<1944:
            for s in ss: other[s]+=1
print("wide-range excluded:",wide,"centre:",cenwide)
print("period | all | centre | lucht | centre with media")
for a,z in bins:
    k=f"{a}-{z}"; print(k, allc[k], cen[k], lucht[k], media[(k,True)])
print("\nTYPES centre:")
for a,z in bins[1:11]:
    k=f"{a}-{z}"; print(k, typ[k].most_common(5))
print("\nSTREETS (pre-1900 | 1900-19 | 1920-29 | 1930-39 | 1940-43 | total<1944)")
tot=[]
for s,c in st.items():
    p=[sum(c[f"{a}-{z}"] for a,z in bins if z<1900), c["1900-1909"]+c["1910-1919"], c["1920-1929"], c["1930-1939"], c["1940-1943"]]
    tot.append((sum(p),s,p))
for t,s,p in sorted(tot,reverse=True)[:45]: print(s,p,t)
print("\nnon-centre top (check missed):", other.most_common(60))
import csv
with open("centrum_voor1944.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["documentnummer","jaar_van","jaar_tot","straten","type","titel","url"])
    for r in sorted(rows,key=lambda x:(x[3],x[1])):
        if (r[1]+r[2])//2<1944: w.writerow(r)
