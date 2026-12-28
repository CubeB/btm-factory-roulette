"""Renders original units from the player's own game files to small run-length SVG paths."""
import sys,json,math,pathlib,struct
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../nanoslop/art'))
sys.dont_write_bytecode=True
import numpy as np, serve
from PIL import Image
S=pathlib.Path(__file__).parent
lib=serve.Library(pathlib.Path.home()/'.rwe/Data')
pal=np.array([list(c)[:3] for c in lib.palette],float)
def tex(t,frame):
    d,fr=lib.tex.get(t,(None,[]))
    if not fr:return None
    got=serve.pixels(d,fr[frame if len(fr)==10 else 0])
    if not got:return None
    w,h,b=got;return pal[np.frombuffer(b,np.uint8).reshape(h,w)]
def tris(name,team):
    ps=serve.model(lib.game.read(f'objects3d/{name}.3do'));O=[]
    for p in ps:
        o=np.array(p['at'],float)+(O[p['parent']] if p['parent']>=0 else 0);O.append(o)
        if 'flare' in p['name'] or p['name'] in('nano','beam'):continue
        for f in p['f']:
            v=np.array([p['v'][i] for i in f['i']],float)+o
            t=tex(f['t'],team) if f['t'] else None
            uv=[(0,0),(1,0),(1,1),(0,1)] if len(v)==4 else [(0,0)]*len(v)
            c=pal[f['c']] if t is None else None
            for i in range(1,len(v)-1):yield v[[0,i,i+1]],[uv[0],uv[i],uv[i+1]],t,c
L=np.array([-.45,.8,.45]);L/=np.linalg.norm(L)
def render(name,px,yaw,team=0,scale=None,el=.68,ss=4):
    T=list(tris(name,team));cy,sy=math.cos(yaw),math.sin(yaw);ce,se=math.cos(el),math.sin(el)
    R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    V=np.array([[1,0,0],[0,ce,-se],[0,se,ce]])  # screen x, up, towards the viewer
    P=[t[0]@R.T for t in T];Q=[p@V.T for p in P];A=np.concatenate(Q)
    lo,hi=A.min(0),A.max(0);k=(scale or px/max(hi[0]-lo[0],hi[1]-lo[1]))*ss
    W=int((hi[0]-lo[0])*k)+2*ss;H=int((hi[1]-lo[1])*k)+2*ss
    img=np.zeros((H,W,3));z=np.full((H,W),-1e9)
    for (v,uv,t,c),p,q in zip(T,P,Q):
        n=np.cross(p[1]-p[0],p[2]-p[0]);a=np.linalg.norm(n)
        if a<1e-6:continue
        n=n/a; n=n if (n@V[2])>0 else -n
        sh=.62+.62*max(0,n@L)
        X=(q[:,0]-lo[0])*k+ss;Y=(hi[1]-q[:,1])*k+ss
        x0,x1=int(max(0,X.min())),int(min(W-1,X.max()+1));y0,y1=int(max(0,Y.min())),int(min(H-1,Y.max()+1))
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(d)<1e-6:continue
        a0=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/d;a1=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/d;a2=1-a0-a1
        zz=a0*q[0,2]+a1*q[1,2]+a2*q[2,2];m=(a0>=-1e-3)&(a1>=-1e-3)&(a2>=-1e-3)&(zz>z[y0:y1+1,x0:x1+1])
        if t is None: col=np.broadcast_to(c,gx.shape+(3,))
        else:
            h,w=t.shape[:2];u=a0*uv[0][0]+a1*uv[1][0]+a2*uv[2][0];vv=a0*uv[0][1]+a1*uv[1][1]+a2*uv[2][1]
            col=t[np.clip((vv*h).astype(int),0,h-1),np.clip((u*w).astype(int),0,w-1)]
        img[y0:y1+1,x0:x1+1][m]=np.minimum(255,col*sh)[m];z[y0:y1+1,x0:x1+1][m]=zz[m]
    h,w=H//ss,W//ss;al=(z>-1e8)[:h*ss,:w*ss].reshape(h,ss,w,ss).sum((1,3));c=(img*(z>-1e8)[...,None])[:h*ss,:w*ss].reshape(h,ss,w,ss,3).sum((1,3))/np.maximum(al,1)[...,None]
    return c,al>=ss*ss*.45
def runs(m):
    d='';px=py=0
    for y in range(m.shape[0]):
        x=0
        while x<m.shape[1]:
            if m[y,x]:
                e=x
                while e<m.shape[1] and m[y,e]:e+=1
                d+=f'M{x} {y}h{e-x}v1h{x-e}z';x=e
            else:x+=1
    return d
def pack(name,px,yaw,team=0,colours=24,scale=None):
    c,m=render(name,px,yaw,team,scale)
    im=Image.fromarray(np.where(m[...,None],np.clip(c*1.12,0,255),0).astype(np.uint8))
    strip=Image.fromarray(np.clip(c[m]*1.12,0,255).astype(np.uint8)[None]).quantize(colours,dither=0)
    q=np.array(im.quantize(palette=strip,dither=0));p=strip.getpalette()
    faces=[{'d':runs((q==i)&m),'f':'#%02x%02x%02x'%tuple(p[3*i:3*i+3])} for i in np.unique(q[m])]
    return {'w':m.shape[1],'h':m.shape[0],'all':runs(m),'faces':faces},(c,m)
if __name__=='__main__':
    ids='armpw armrock armham armjeth armck armflea armfav armflash armstump armsam armmlv armfig armthund corak corstorm corthud'.split()
    sheet=Image.new('RGB',(130*8,130*2),(43,48,45));x=y=0
    for i in ids:
        if not lib.game.exists(f'objects3d/{i}.3do'):print('no',i);continue
        s,(c,m)=pack(i,110,float(sys.argv[1]) if len(sys.argv)>1 else .7);print(i,s['w'],s['h'],len(json.dumps(s)))
        b=np.array(sheet);b[y+5:y+5+m.shape[0],x+5:x+5+m.shape[1]][m]=np.clip(c*1.12,0,255).astype(np.uint8)[m];sheet=Image.fromarray(b);x+=130
        if x>=1040:x=0;y+=130
    sheet.resize((1560,390),0).save(S/'sheet.png')
