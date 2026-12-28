"""One rasteriser, two cameras: 'card' as the build pictures, 'game' as the battlefield (height counts half, no lighting)."""
import math,numpy as np
from PIL import Image
L=np.array([-.45,.8,.45]);L=L/np.linalg.norm(L)
def raster(T,yaw,k,cam='card',ss=4,box=None,el=.52,far=None):
    cy,sy=math.cos(yaw),math.sin(yaw);R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    if cam=='card':ce,se=math.cos(el),math.sin(el);V=np.array([[1,0,0],[0,ce,-se],[0,se,ce]])
    else:V=np.array([[1,0,0],[0,.5,-1],[0,1,.5]])
    P=[(t[0]*(-1,1,1))@R.T for t in T]  # the models' x is to the unit's left
    Q=[p@V.T for p in P]
    if far:Q=[np.column_stack([q[:,:2]*(far/(far-q[:,2:3])),q[:,2]]) for q in Q]
    al=np.concatenate(Q);lo,hi=(al.min(0),al.max(0)) if box is None else (np.array([box[0],box[1],0]),np.array([box[2],box[3],0]))
    s=k*ss;W=(int((hi[0]-lo[0])*k)+2)*ss;H=(int((hi[1]-lo[1])*k)+2)*ss;img=np.zeros((H,W,3));z=np.full((H,W),-1e9)
    for (v,uv,t,c),p,q in zip(T,P,Q):
        n=np.cross(p[1]-p[0],p[2]-p[0]);a=np.linalg.norm(n)
        if a<1e-6:continue
        n=n/a;n=n if n@V[2]>0 else -n;sh=.5+.72*max(0,n@L) if cam=='card' else 1.
        X=(q[:,0]-lo[0])*s+ss;Y=(hi[1]-q[:,1])*s+ss;x0,x1=int(max(0,X.min())),int(min(W-1,X.max()+1));y0,y1=int(max(0,Y.min())),int(min(H-1,Y.max()+1))
        if x1<x0 or y1<y0:continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(d)<1e-6:continue
        a0=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/d;a1=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/d;a2=1-a0-a1;zz=a0*q[0,2]+a1*q[1,2]+a2*q[2,2]
        m=(a0>=-1e-3)&(a1>=-1e-3)&(a2>=-1e-3)&(zz>z[y0:y1+1,x0:x1+1])
        if t is None:col=np.broadcast_to(c,gx.shape+(3,))
        else:
            h,w=t.shape[:2];u=a0*uv[0][0]+a1*uv[1][0]+a2*uv[2][0];vv=a0*uv[0][1]+a1*uv[1][1]+a2*uv[2][1];col=t[np.clip((vv*h).astype(int),0,h-1),np.clip((u*w).astype(int),0,w-1)]
        img[y0:y1+1,x0:x1+1][m]=np.minimum(255,col*sh)[m];z[y0:y1+1,x0:x1+1][m]=zz[m]
    on=z>-1e8;h,w=H//ss,W//ss;n=on.reshape(h,ss,w,ss).sum((1,3));c=(img*on[...,None]).reshape(h,ss,w,ss,3).sum((1,3))/np.maximum(n,1)[...,None]
    a=np.where(n>=ss*ss*.45,255,0);im=Image.fromarray(np.dstack([np.clip(c*(1.1 if cam=='card' else 1),0,255),a]).astype(np.uint8),'RGBA')
    im.info['foot']=((-lo[0])*k+1,(hi[1])*k+1);return im
