import sys, json, collections
import xml.etree.ElementTree as ET
src, out = sys.argv[1], sys.argv[2]
S="{https://schema.org/}"; R="{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
tags=collections.Counter(); n=0
depth=0
def names(el, tag):
    res=[]
    for c in el.findall(S+tag):
        d=c.find(R+"Description")
        if d is None:
            if c.text and c.text.strip(): res.append(c.text.strip())
            elif c.get(R+"resource"): res.append(c.get(R+"resource"))
        else:
            nm=d.find(S+"name")
            res.append(nm.text if nm is not None and nm.text else (d.get(R+"about") or ""))
    return res
with open(out,"w") as f:
    for ev, el in ET.iterparse(src, events=("start","end")):
        if ev=="start": depth+=1; continue
        depth-=1
        if depth==1 and el.tag==R+"Description":
            n+=1
            for c in el: tags[c.tag.replace(S,"s:").replace(R,"rdf:")]+=1
            loc=[]
            for c in el.findall(S+"contentLocation"):
                d=c.find(R+"Description")
                if d is None: continue
                nm=d.find(S+"name"); 
                e={"name": nm.text if nm is not None else None}
                for a in d.iter():
                    t=a.tag.replace(S,"")
                    if t in ("streetAddress","addressLocality","latitude","longitude") and a.text: e[t]=a.text
                    if t=="sameAs" and a.get(R+"resource"): e.setdefault("sameAs",a.get(R+"resource"))
                loc.append(e)
            rec={"id":el.get(R+"about"),"ident":names(el,"identifier"),"type":names(el,"additionalType"),
                 "name":names(el,"name"),"desc":names(el,"description"),"date":names(el,"dateCreated"),
                 "temporal":names(el,"temporalCoverage")+names(el,"temporal"),"loc":loc,"about":names(el,"about"),
                 "creator":names(el,"creator"),"license":names(el,"license"),"image":names(el,"image")+names(el,"thumbnailUrl")+names(el,"associatedMedia"),
                 "kw":names(el,"keywords"),"material":names(el,"material")}
            f.write(json.dumps(rec,ensure_ascii=False)+"\n")
            el.clear()
print("records",n)
for t,c in tags.most_common(): print(c,t)
