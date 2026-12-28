"""The Roll button, its dice and the cross for buying a slot, from the game's own plates and drawn letters, in its three states."""
import numpy as np
from PIL import Image
from orders import layered
F='anims/commongui.gaf'
A={n:[np.array(i.convert('RGB')).astype(int) for i in layered(F,'ARM'+n)[:3]] for n in 'MOVE STOP PATROL DEFEND ATTACK BLAST RECLAIM REPAIR CAPTURE LOAD UNLOAD SPECIAL BUILD ORDERS'.split()}
def ink(n,k):
    """Letter pixels: cream in the normal and pressed states; the greyed state has the normal one's shape."""
    p=A[n][0 if k==2 else k];m=(p[...,0]>125)&(p[...,1]>125)&(p[...,0]-p[...,2]>22);e=2 if n in('BUILD','ORDERS') else 6;m[:e+1]=m[-e:]=False;m[:,:4]=False;return m
def grow(m):
    o=m.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1):o|=np.roll(np.roll(m,dy,0),dx,1)
    return o
def letters(n):
    m=ink(n,0);c=m.any(0);r=[];x=0
    while x<len(c):
        if c[x]:
            e=x
            while e<len(c) and c[e]:e+=1
            r.append((x,e));x=e
        else:x+=1
    ys=np.where(m.any(1))[0];return [q for q in r if q[1]-q[0]>1],ys.min(),ys.max()+1
def blank(group,k):
    base=A[group[0]][k].copy();bad=grow(grow(ink(group[0],k)))
    for n in group[1:]:
        ok=bad&~grow(grow(ink(n,k)));base[ok]=A[n][k][ok];bad&=~ok
    left=int(bad.sum())
    for y,x in zip(*np.where(bad)):base[y,x]=A[group[0]][k][21+(y*2+x)%4 if y>13 else 3+(y+x)%4,x]
    return base,left
def glyph(n,i,k):
    b,y0,y1=letters(n);x0,x1=b[i];d=1 if k==1 else 0
    s=np.s_[y0-1+d:y1+1+d,x0-1+d:x1+1+d];m=np.zeros(A[n][k].shape[:2],bool);m[:,x0+d:x1+d]=ink(n,k)[:,x0+d:x1+d];return A[n][k][s],grow(m)[s],m[s]
def Y(k):
    v,vm,vi=glyph('MOVE',2,k);i,im_,ii=glyph('REPAIR',4,k);h=v.shape[0];cut=h//2;o=v.copy();m=vm.copy();c=vi.copy();m[cut+1:]=False;c[cut+1:]=False
    x=(v.shape[1]-i.shape[1]+1)//2;w=i.shape[1];q=min(h,i.shape[0]);z=im_[cut+1:q];o[cut+1:q,x:x+w][z]=i[cut+1:q][z];m[cut+1:q,x:x+w]|=z;c[cut+1:q,x:x+w]|=ii[cut+1:q]
    return o,m,c
def make(word,group,k):
    p,left=blank(group,k);w=sum(g[0].shape[1]-2 for g in word)+3*(len(word)-1);x=(54-w)//2-1+(k==1);y=letters('MOVE')[1]-1+(k==1);g_=[]
    for g in word:g_.append((x,g));x+=g[0].shape[1]-2+3
    for soft in(1,0):
        for x,(a,m,c) in g_:
            z=(m&~c) if soft else c;h=min(a.shape[0],30-y);p[y:y+h,x:x+a.shape[1]][z[:h]]=a[:h][z[:h]]
    return Image.fromarray(np.clip(p,0,255).astype(np.uint8)),left
def add(k,size=20,arm=3):
    """The cross on a square that can be bought, in the letters' cream with their dark edge: normal (0), pressed (1) or grey (2)."""
    v,_,c=glyph('MOVE',2,k);n=size+4;ink_=np.zeros((n,n),bool);m=n//2;ink_[m-arm:m+arm,2:-2]=True;ink_[2:-2,m-arm:m+arm]=True
    r=np.random.default_rng(7);tone=v[c].mean(0)*(.94+.1*r.random((n,n,1)))
    tone[np.roll(ink_,-1,0)<ink_]*=.72;tone[np.roll(ink_,-1,1)<ink_]*=.82  # its lower and right edges are in shade
    o=np.zeros((n,n,4));o[ink_,:3]=tone[ink_];o[grow(ink_),3]=255
    return Image.fromarray(np.clip(o,0,255).astype(np.uint8),'RGBA')
def wide(k,width=112):
    """The Roll plate, as wide as two. The dice and the numbers are drawn on it by the panel."""
    group=['LOAD','STOP','DEFEND','BLAST','REPAIR','SPECIAL'];p=blank(group,k)[0];mid=p[:,23:42]  # the part with no scratch across it
    p=np.concatenate([p[:,:42]]+[mid]*4,1)[:,:width-12];p=np.concatenate([p,blank(group,k)[0][:,-12:]],1)
    x=11+(k==1);y=letters('MOVE')[1]-1+(k==1);g_=[]
    for g in [glyph('PATROL',3,k),glyph('PATROL',4,k),glyph('PATROL',5,k),glyph('PATROL',5,k)]:g_.append((x,g));x+=g[0].shape[1]-2+3
    for soft in(1,0):
        for x,(a,m,c) in g_:
            z=(m&~c) if soft else c;h=min(a.shape[0],30-y);p[y:y+h,x:x+a.shape[1]][z[:h]]=a[:h][z[:h]]
    return Image.fromarray(np.clip(p,0,255).astype(np.uint8))
PIPS={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
def dice(size=22,frames=16):
    """A worn ivory dice, turned once round over the frames. The first is the one that stands still."""
    import math,view
    r=np.random.default_rng(4);n=.86+.2*r.random((16,16)).repeat(2,0).repeat(2,1);skin=np.clip(np.array([222,214,168])*n[...,None],0,255);out=[]
    axes=[((0,1,0),1),((0,-1,0),6),((0,0,1),2),((0,0,-1),5),((1,0,0),3),((-1,0,0),4)]
    for f in range(frames):
        a=2*math.pi*f/frames;Q=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
        t=.22*math.sin(a);Q=np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]])@Q;T=[]
        for w,pips in axes:
            w=np.array(w,float);u=np.array([w[1],w[2],w[0]]);v=np.cross(w,u);put=lambda x,y,z:Q@(w*z+u*x+v*y)
            q=[put(*c,1) for c in((-.93,-.93),(.93,-.93),(.93,.93),(-.93,.93))];uv=[(0,0),(1,0),(1,1),(0,1)]
            for i in(1,2):T.append((np.array([q[0],q[i],q[i+1]]),[uv[0],uv[i],uv[i+1]],skin,None))
            for px,py in PIPS[pips]:
                c=[put(px*.52+.21*math.cos(j*math.pi/5),py*.52+.21*math.sin(j*math.pi/5),1.01) for j in range(10)]
                for i in range(1,9):T.append((np.array([c[0],c[i],c[i+1]]),[(0,0)]*3,None,np.array([26,24,18.])))
        # the bevels, as a slightly smaller cube of a darker ivory behind each edge
        for w,_ in axes:
            w=np.array(w,float);u=np.array([w[1],w[2],w[0]]);v=np.cross(w,u);q=[Q@(w*.96+u*x+v*y) for x,y in((-.97,-.97),(.97,-.97),(.97,.97),(-.97,.97))]
            for i in(1,2):T.append((np.array([q[0],q[i],q[i+1]]),[(0,0)]*3,None,np.array([150,142,104.])))
        out.append(view.raster(T,.62,size/3.5,el=.6,box=(-1.7,-1.7,1.7,1.7)))
    return out
