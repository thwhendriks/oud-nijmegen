"""Klopt de kleur van de lucht in de kijker? Vergelijkt drie kanalen (rood, groen, blauw) met een berekening over 48 golflengten.

Dezelfde opbouw als weer.js, met alleen enkelvoudige verstrooiing. Zonlicht en ozon per golflengte komen uit Bruneton, precomputed_atmospheric_scattering
(demo.cc, BSD-3); het oog volgens Wyman e.a. 2013. Draaien: python3 spectrum.py (numpy nodig). Drukt per richting rood/groen en blauw/groen af.
"""
import numpy as np
L=np.arange(360,831,10.)
zon=np.array([1.11776,1.14259,1.01249,1.14716,1.72765,1.73054,1.6887,1.61253,1.91198,2.03474,2.02042,2.02212,1.93377,1.95809,1.91686,1.8298,1.8685,1.8931,1.85149,1.8504,1.8341,1.8345,1.8147,1.78158,1.7533,1.6965,1.68194,1.64654,1.6048,1.52143,1.55622,1.5113,1.474,1.4482,1.41018,1.36775,1.34188,1.31429,1.28303,1.26758,1.2367,1.2082,1.18737,1.14683,1.12362,1.1058,1.07124,1.04992])
o3=np.array([1.18e-27,2.182e-28,2.818e-28,6.636e-28,1.527e-27,2.763e-27,5.52e-27,8.451e-27,1.582e-26,2.316e-26,3.669e-26,4.924e-26,7.752e-26,9.016e-26,1.48e-25,1.602e-25,2.139e-25,2.755e-25,3.091e-25,3.5e-25,4.266e-25,4.672e-25,4.398e-25,4.701e-25,5.019e-25,4.305e-25,3.74e-25,3.215e-25,2.662e-25,2.238e-25,1.852e-25,1.473e-25,1.209e-25,9.423e-26,7.455e-26,6.566e-26,5.105e-26,4.15e-26,4.228e-26,3.237e-26,2.451e-26,2.801e-26,2.534e-26,1.624e-26,1.465e-26,2.078e-26,1.383e-26,7.105e-27])
raySp=1.24062e-6*(L/1000)**-4*1e3; ozSp=o3/3.5e-25*0.001881
RAY=np.array([.005802,.013558,.0331]); OUD=np.array([.000650,.001881,.000085]); OZON=np.array([.0025,.00185,.000085]); MS,ME=.003996,.00444
g=lambda x,m,a,b: np.exp(-.5*((x-m)/np.where(x<m,a,b))**2)
X=1.056*g(L,599.8,37.9,31)+.362*g(L,442,16,26.7)-.065*g(L,501.1,20.4,26.2); Y=.821*g(L,568.8,46.9,40.5)+.286*g(L,530.9,16.3,31.1); Z=1.217*g(L,437,11.8,36)+.681*g(L,459,26,13.8)
M=np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]])@np.array([X,Y,Z])
wit=M@zon
R,H=6360.,100.
def opt(r,mu,n=60):
    e=-r*mu+np.sqrt(np.maximum(0,r*r*(mu*mu-1)+(R+H)**2)); k=((np.arange(n)+.5)/n)**2; b=(np.arange(n+1)/n)**2; dt=np.diff(b)
    t=e[...,None]*k; h=np.sqrt(r[...,None]**2+t*t+2*(r*mu)[...,None]*t)-R; w=e[...,None]*dt
    blok=(h<0).any(-1); h=np.maximum(h,0)
    return (np.exp(-h/8)*w).sum(-1),(np.exp(-h/1.2)*w).sum(-1),(np.clip(1-abs(h-25)/15,0,1)*w).sum(-1),blok
def pad(zonh,el,az,n=80):
    s=np.radians(zonh);e=np.radians(el);a=np.radians(az); sd=np.array([np.cos(s),np.sin(s),0]);d=np.array([np.cos(e)*np.cos(a),np.sin(e),np.cos(e)*np.sin(a)])
    r0=R+.1; eind=-r0*d[1]+np.sqrt(r0*r0*(d[1]**2-1)+(R+H)**2); b=eind*(np.arange(n+1)/n)**2; t=(b[1:]+b[:-1])/2; dt=np.diff(b)
    p=np.array([0,r0,0])+t[:,None]*d; r=np.linalg.norm(p,axis=1); h=r-R; mu=(p@sd)/r
    za,zm,zo,bl=opt(r,mu); da,dm,do=[np.concatenate([[0],np.cumsum(q*dt)])[:-1]+q*dt/2 for q in (np.exp(-h/8),np.exp(-h/1.2),np.clip(1-abs(h-25)/15,0,1))]
    c=d@sd; k=.8; pr=3/(16*np.pi)*(1+c*c); pm=3/(8*np.pi)*(1-k*k)*(1+c*c)/((2+k*k)*(1+k*k-2*k*c)**1.5)
    return (za+da,zm+dm,zo+do,np.exp(-h/8)*dt*pr*~bl,np.exp(-h/1.2)*dt*pm*~bl)
def kleur(P,ray,oz):
    a,m,o,sr,sm=P; T=np.exp(-(a[:,None]*ray+m[:,None]*ME+o[:,None]*oz)); return (T*(sr[:,None]*ray+sm[:,None]*MS)).sum(0)
ref=lambda P:(M@(zon*kleur(P,raySp,ozSp)))/wit
f = lambda v: f'{v[0] / v[1]:.2f} {v[2] / v[1]:.2f}'
for z in (40, 6, 0, -3.5, -5, -6.5):
    for naam, e, a in (('boven', 85, 0), ('zonkant', 30, 0), ('overkant', 30, 180)):
        P = pad(z, e, a); print(f'zon {z:5} {naam:9} spectrum {f(ref(P))}  | bibliotheek {f(kleur(P, RAY, OUD))}  | kijker {f(kleur(P, RAY, OZON))}')
