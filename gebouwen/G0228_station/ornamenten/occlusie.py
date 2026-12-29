"""Omgevingsschaduw per punt voor de losse WebGL-kijker. GLB uit de eigen Blender-export."""
import sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
from pathlib import Path
import math, json, struct, time
map_,context=sys.argv[sys.argv.index('--')+1:]
r=Path(map_)


def lees(k):
    b=(r/(k+'.glb')).read_bytes()
    l=struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:20+l])
    def view(i):
        a=doc['accessors'][i]
        buf=doc['bufferViews'][a['bufferView']]
        n={'SCALAR':1,'VEC3':3}[a['type']]
        typ={5125:'<u4',5123:'<u2',5126:'<f4'}[a['componentType']]
        return np.frombuffer(b,dtype=typ,count=a['count']*n,offset=28+l+buf.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    p=doc['meshes'][0]['primitives'][0]
    return view(p['attributes']['POSITION']),view(p['attributes']['NORMAL']),view(p['indices'])
def bereken(naam):
    start=time.time()
    pos,nor,ind=lees(naam)
    if naam==context:
        extra,_,tri=lees('gelijk')
    else:
        extra,_,tri=lees(context)
    boom=BVHTree.FromPolygons(np.vstack((pos,extra)).tolist(),np.vstack((ind,tri.astype(int)+len(pos))).tolist(), all_triangles=True)
    totaal=40
    dirs=[]
    for j in range(totaal):
        t=(j+.5)/totaal
        dirs.append((math.cos(j*2.399963)*math.sqrt(t),math.sin(j*2.399963)*math.sqrt(t),math.sqrt(1-t)))
    ao=np.zeros(len(pos))
    for j, (v,n) in enumerate(zip(pos.tolist(),nor.tolist())):
        n=Vector(n)
        a=n.orthogonal().normalized()
        b=n.cross(a)
        o=Vector(v)+.00031*n
        som=0
        for x,y,z in dirs:
            d=boom.ray_cast(o,x*a+y*b+z*n,.141)[3]
            if d is not None:
                som+=max(0,(1-d/.141))**1.6
        ao[j]=max(.04,1-som/totaal)
    u=ind.ravel()
    v=np.roll(ind,1,1).ravel()
    i,j=np.r_[u,v],np.r_[v,u]
    w=1/(.003+np.linalg.norm(pos[i]-pos[j],axis=1))
    for _ in range(2):
        ao=.53*ao+.47*np.bincount(i,weights=w*ao[j])/np.maximum(.001,np.bincount(i,weights=w))
    print(naam,len(ao),np.percentile(ao,(1,25,50,95)),time.time()-start,flush=True)
    (r/(naam+'.ao')).write_bytes((ao*255).astype('u1').tobytes())
for k in ('gelijk',context,'licht','main','proef'):
    bereken(k)
