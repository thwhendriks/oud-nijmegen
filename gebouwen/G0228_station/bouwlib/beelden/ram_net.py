"""Lokaal dubbel zo fijn bemonsteren zonder naad in de steen.
De snuit is in millimeters getekend in (a, g, h). g wijst naar de middenboog, in het station is dat -Y.
"""
import numpy as np
import bpy
import openvdb
from . import zuilkapiteel as z
from .ram_basis import ondergrond

# Inclusief randcellen. De rest van de zuil blijft op 2,5 mm.
VAK = ((0, 340), (175, 465), (-590, -100))
KANT = np.array([0, 0, z.ONDER*1000])
I0, I1 = np.rint((np.array(VAK).T-KANT)/2.5).astype(int)


def tussen(a, as_, n, m):
    """Eén extra monster tussen elk stel buren van n tot m."""
    a = np.moveaxis(a, as_, 0)
    b = np.empty((len(a) + m - n, *a.shape[1:]), dtype='f')
    b[:n] = a[:n]
    b[n:n+2*(m-n):2] = a[n:m]
    b[n+1:n+2*(m-n):2] = (a[n:m] + a[n+1:m+1]) * .5
    b[2*m-n:] = a[m:]
    return np.moveaxis(b, 0, as_)


def begin(fijn, ontwerp=None, muur=False):
    basis, achterkant = ondergrond(ontwerp, muur)
    stuk = basis[tuple(slice(i,j+1) for i,j in zip(I0,I1))].copy()
    if fijn:
        for i in range(3):
            stuk = tussen(stuk, i, 0, stuk.shape[i]-1)
    return basis, achterkant, stuk*1000


def huid(basis, achterkant, stuk, fijn, dubbel=False):
    """Maak één rooster voor het hele ornament. De verspringing in stapgrootte valt buiten de snijvlakken.
    Slechts een dunne band rond de huid wordt in OpenVDB bewaard. Geen volumebestand in het project.
    """
    assen = []
    a = np.concatenate((basis[:, ::-1], achterkant[:, 1:]), axis=1)
    n = basis.shape[1] - 1
    lo = [0,n-I1[1],I0[2]]
    hi = [I1[0],n-I0[1],I1[2]]
    for i, aantal in enumerate(a.shape):
        p = KANT[i] + (np.arange(aantal)-(n if i==1 else 0))*2.5
        if fijn:
            p = tussen(p,0,lo[i],hi[i])
        assen.append(p)
    if dubbel:
        # Eén aaneengesloten raster over beide dieren, zonder dubbel vlak op de as.
        midden = n + (hi[1]-lo[1] if fijn else 0)
        assen[1] = np.r_[assen[1][:midden], -assen[1][midden::-1]]
    assen[0] = np.r_[-assen[0][:0:-1], assen[0]]
    grid = openvdb.FloatGrid(1.)
    # Trek het halve blok in stroken over de x-as. Spiegel aan die as, met precies één middellaag.
    mid = len(assen[0])//2
    for start in range(0,a.shape[0],16):
        einde = min(start+16,a.shape[0])
        b = a[start:min(einde+1,len(a))]
        first, stop = start, einde
        if fijn:
            first += min(start,hi[0])
            stop += min(einde,hi[0])
            if start < hi[0]:
                b = tussen(b,0,0,min(einde,hi[0])-start)
            b = b[:stop-first]
            for i in (1,2):
                b = tussen(b,i,lo[i],hi[i])
        else:
            b = b[:stop-first].copy()
        if first < len(stuk):
            j = min(stop,len(stuk))
            b[:j-first,lo[1]:lo[1]+stuk.shape[1],lo[2]:lo[2]+stuk.shape[2]] = stuk[first:j,::-1,:]*.001
        if dubbel:
            b = np.concatenate((b[:,:midden], b[:,midden::-1]),axis=1)
        b[b>.005] = 1.
        b[b<-.005] = -1.
        b = np.ascontiguousarray(b)
        grid.copyFromArray(b, ijk=(mid+first,0,0))
        grid.copyFromArray(np.ascontiguousarray(b[::-1]), ijk=(mid+1-stop,0,0))
        if start%64 == 0:
            grid.prune()
    grid.prune()
    punten,drie,vier = grid.convertToPolygons(isovalue=0.,adaptivity=.012 if fijn else .005)
    for i,p in enumerate(assen):
        punten[:,i] = .001*np.interp(punten[:,i],np.arange(len(p)),p)
    # Gebruik voor beide dieren dezelfde lokale beitelsneden, 180 graden om de as gedraaid.
    # Een samenhangende afwijking van de snede, nergens meer dan 1,6 mm per as (C).
    # Samenhang op drie schalen voorkomt geknikte normalen en laat de aanhechting ongemoeid.
    x,y,h = punten.T * 1000
    draai = np.where(y>0, -1., 1.).astype('f') if dubbel else 1.
    x, y = x*draai, y*draai
    def rand(t):
        u = np.clip(t,0.,1.)
        return u*u*(3-2*u)
    gewicht = rand((-y-220)/80)*rand((335-np.abs(x))/36)*rand((h+543)/79)*rand((-107-h)/54)
    a = .051*x+.067*h-.027*y
    b = -.025*x+.052*h+.049*y
    c = .083*x+.038*h-.078*y
    dx = 1.16*np.sin(.018*x+.023*h)+.32*np.sin(b+1.4)+.083*np.sin(2.42*c)
    dy = 1.04*np.sin(.014*x-.022*h+.008*y)+.35*np.sin(a)+.11*np.sin(2.3*b)
    dh = 1.06*np.sin(.019*x+.008*h+.013*y)+.38*np.sin(c+.64)+.095*np.sin(2.75*a)
    punten += .001*gewicht[:,None]*np.column_stack([dx*draai,dy*draai,dh])
    return punten,drie,vier


def net(data, doel):
    """Behoud de buitenhuid van de steen. Controleer en richt ook de randen na de vereenvoudiging."""
    import bmesh
    p,t,q = data
    m = bpy.data.meshes.new('B • werkklei')
    m.from_pydata(p.tolist(), [], t.tolist()+q.tolist())
    ob = bpy.data.objects.new('B • werkblok',m)
    bpy.context.scene.collection.objects.link(ob)
    # OpenVDB geeft de winding op de negatieve binnenkant.
    vol = np.sum(p[q[:,0]] * np.cross(p[q[:,1]],p[q[:,2]]))
    if vol<0:
        m.flip_normals()
    mod = ob.modifiers.new('Steen','DECIMATE')
    mod.ratio = min(1., doel / (2*len(q)+len(t)))
    klaar = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = klaar.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    # Hangende sierstukken onder de ring zijn zelfstandige delen tegen de schacht.
    # Verwijder uitsluitend kleine ingesloten schilletjes, nooit de hangers.
    los = []
    for kern in bm.verts:
        if kern.tag: continue
        kern.tag = True
        groep = [kern]
        for v in groep:
            for e in v.link_edges:
                w = e.other_vert(v)
                if not w.tag:
                    w.tag = True
                    groep.append(w)
        if max(v.co.z for v in groep)>-.605 and len(groep)<450:
            los.extend(groep)
        elif len(groep)>100:
            print('Steendeel',len(groep),round(min(v.co.z for v in groep),3),round(max(v.co.z for v in groep),3))
    if los:
        bmesh.ops.delete(bm,geom=los,context='VERTS')
    bm.verts.index_update()
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    fouten = sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    print('B • kern',len(bm.verts),'punten, rest',len(los),'randfouten',fouten,flush=True)
    punten = [tuple(v.co) for v in bm.verts]
    vlakken = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    klaar.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(m)
    return punten,vlakken
