"""How much team colour each combination shows, against the original unit: battlefield view, eight headings, no ring."""
import sys,math,itertools,numpy as np
from multiprocessing import Pool
import parts as P,view,sprites as sp
TEAM={t for t,(d,f) in sp.lib.tex.items() if len(f)==10}
_real=sp.tex
def flag(t,frame):
    return np.full((2,2,3),(255.,0,255.) if t.lower() in TEAM else (0,0,0.))
def count(a):
    u,m,t=a;sp.tex=flag;P._c.clear();n=0
    try:
        T=[(v,uv,x if x is not None else None,c if x is not None else np.zeros(3)) for v,uv,x,c in P.tris(u,m,t)]
        for h in range(8):
            g=np.array(view.raster(T,h*math.pi/4+.2,2,'game',ss=2)).astype(int);n+=((g[...,3]>0)&(g[...,0]>120)&(g[...,1]<60)).sum()
    finally:sp.tex=_real
    return n/32
if __name__=='__main__':
    import atlas
    jobs=[(u,m,t) for u in P.A for t,m in (atlas.concombos if u=='armck' else atlas.combos)]
    with Pool() as p:r=dict(zip(jobs,p.map(count,jobs,chunksize=4)))
    bad=0
    for u in P.A:
        b=r[(u,(),1)];one={m[0]:round(100*r[(u,m,t)]/b) for (w,m,t) in jobs if w==u and t==2}
        low=[(round(100*r[(u,m,t)]/b),t,m) for (w,m,t) in jobs if w==u and r[(u,m,t)]<b*.98];bad+=len(low)
        print(u,'original',round(b),'px; one part, % kept:',one,'| below original:',len(low),'worst',sorted(low)[:4])
    print('combinations below the original:',bad,'of',len(jobs))
