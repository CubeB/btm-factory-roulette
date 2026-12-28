import itertools,json,random
import parts as P,view,gui
from gui import gaf,im,pcx,ns
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFilter
K=['dmg','arm','rate','spd','rep'];C=itertools.combinations
combos=[(1,())]+[(0,c) for c in C(K[:4],2)]+[(2,c) for c in C(K,1)]+[(t,c) for t in(3,4,5) for c in C(K,2 if t==3 else 3)]
KC=['bld','arm','spd','rep']
concombos=[(1,())]+[(0,c) for c in C(KC[:3],2)]+[(2,c) for c in C(KC,1)]+[(t,c) for t in(3,4,5) for c in C(KC,2 if t==3 else 3)]
frame=Image.open('../film/shots/frame-00090.png').convert('RGB');grass=frame.crop((130,330,330,440))
import numpy as np
BG=dict(armpw='armpw',armflea='armflea',armrock='armrock',armham='armham',armjeth='armjeth',armwar='armflea',armck='armflea');_g={}
def ground(u):
    """The unit's own build picture with the unit taken out: its horizon kept, its ground regrown from the clear left edge."""
    n=BG[u]
    if n not in _g:
        p=np.array(pcx(f'unitpics/{n}.pcx')).astype(float);o=p.copy();r=np.random.default_rng(4);top=dict(armpw=16,armflea=10,armrock=22,armham=16,armjeth=14)[n]
        for y in range(top,96):
            x=0
            while x<96:
                l=int(r.integers(4,9));yy=min(95,max(top,y+int(r.integers(-1,2))));sx=int(r.integers(0,18-l));o[y,x:x+l]=p[yy,sx:sx+l][:96-x];x+=l
        m=np.linspace(.8,1.08,96)[None,:,None];o[top:]=o[top:]*(1.12-.22*m);_g[n]=Image.fromarray(np.clip(o,0,255).astype(np.uint8))
    return _g[n]
def pic(u,m,t,w,h,k,ss=4,team=0):
    b=ground(u);b=b.crop(((96-w)//2,min(10,96-h),(96-w)//2+w,min(10,96-h)+h)) if w<=96 else b.resize((w,h),0);T=list(P.tris(u,m,t,team));i=view.raster(T,2.5,k,ss=ss);mw,mh=w-6,h-8
    if i.width>mw or i.height>mh:i=view.raster(T,2.5,k*min(mw/i.width,mh/i.height)*.985,ss=ss)
    fx,fy=i.info['foot'];x=(w-i.width)//2;y=h-5-i.height;sh=Image.new('L',(w,h));q=i.split()[3].resize((i.width,max(1,int(i.height*.5)))).transform((i.width+30,max(1,int(i.height*.5))),Image.AFFINE,(1,.9,-i.height*.45,0,1,0))
    sh.paste(q.point(lambda a:165 if a else 0),(int(x+2),int(y+fy-i.height*.36)));b=Image.composite(Image.new('RGB',(w,h),(14,14,14)),b,sh.filter(ImageFilter.GaussianBlur(1.6)));b.paste(i,(x,y),i);return b
def field(u,m,t,yaw=2.6,team=0,w=60,h=60):
    i=view.raster(list(P.tris(u,m,t,team)),yaw,1,'game');fx,fy=i.info['foot'];o=Image.new('RGBA',(w,h));X,Y=round(w/2-fx),round(h*.62-fy)
    s=Image.new('RGBA',i.size,(0,0,0,110));o.paste(s,(X+5,Y+6),i.split()[3].point(lambda a:110 if a else 0));o.alpha_composite(i,(max(0,X),max(0,Y)));return o
SC=dict(armpw=2.45,armflea=3.5,armrock=2.3,armham=2.3,armjeth=2.3,armwar=2.1,armck=2.2)
def one(a):
    u,(t,m)=a;return pic(u,m,t,90,78,SC[u]),pic(u,m,t,62,62,SC[u]*.72),field(u,m,t)
if __name__=='__main__':
    us=[u for u in P.A if u!='armck'];n=len(combos);jobs=[(u,c) for u in us for c in combos]+[('armck',c) for c in concombos]
    with Pool() as p:R=p.map(one,jobs,chunksize=4)
    for j,(w,h,f,mode) in enumerate([(90,78,'cards','RGB'),(62,62,'slots','RGB'),(60,60,'field','RGBA')]):
        S=Image.new(mode,(w*n,h*(len(us)+1)));[S.paste(r[j],((i%n)*w,(i//n)*h)) for i,r in enumerate(R)]
        (S.quantize(256,dither=0) if mode=='RGB' else S.quantize(256,method=2)).save(f'../out/{f}.png',optimize=True)
    json.dump({**{f"{t}|{','.join(sorted(m))}":i for i,(t,m) in enumerate(combos)},**{f"c{t}|{','.join(sorted(m))}":i for i,(t,m) in enumerate(concombos)}},open('cells.json','w'))
    frame.save('../out/frame.png',optimize=True)
    G=gaf('anims/commongui.gaf');st=lambda n,k:im(*G[n][k])
    for n,k,f in [('BUTTONS0',8,'btn'),('BUTTONS0',9,'btnlit'),('BUTTONS0',10,'btnoff'),('igpatch',0,'patch')]:st(n,k).convert('RGB').save(f'../out/{f}.png')
    bt=Image.new('RGB',(192,192));[bt.paste(st('BackTile',k).convert('RGB'),((k%3)*64,(k//3)*64)) for k in range(9)];bt.save('../out/tile.png')
    em=st('ARMPAN2',0).convert('RGB').crop((19,90,109,202));em=Image.fromarray(np.clip(np.array(em).astype(float)*2.5+14,0,255).astype(np.uint8));d=ImageDraw.Draw(em)
    for k,(hi,lo) in enumerate([((150,152,148),(18,18,18)),((104,106,103),(34,35,34))]):d.line([(k,111-k),(k,k),(89-k,k)],fill=hi);d.line([(89-k,k),(89-k,111-k),(k,111-k)],fill=lo)
    em.save('../out/back.png')
    # a blank order button: the Move plate with its word taken out
    pl=np.array(frame.crop((5,375,58,405))).astype(float);r=np.random.default_rng(2)
    ed=pl[3:26,4:9].mean((0,1));lf=np.array(Image.fromarray((r.random((6,9))*255).astype(np.uint8)).resize((53,30),3)).astype(float)/255
    for y in range(4,25):
        for x in range(6,49):pl[y,x]=ed*(1.12-.2*y/30)*(.8+.4*lf[y,x])*(.9+.2*r.random())
    pl=Image.fromarray(np.clip(pl,0,255).astype(np.uint8));pl.save('../out/plate.png');Image.fromarray(np.clip(np.array(pl)*1.35,0,255).astype(np.uint8)).save('../out/platelit.png');Image.fromarray((np.array(pl)*.42).astype(np.uint8)).save('../out/plateoff.png')
    W_=Image.new('RGB',(118,19));q=pl.resize((53,19),0);W_.paste(q.crop((0,0,26,19)),(0,0));[W_.paste(q.crop((8,0,18,19)),(x,0)) for x in range(26,92,10)];W_.paste(q.crop((27,0,53,19)),(92,0));W_.save('../out/platewide.png')
    pcx('unitpics/ARMCK.pcx').crop((0,14,96,54)).save('../out/ck.png') if ns.exists('unitpics/ARMCK.pcx') else print('no ck pic')
    # boards
    ms=['dmg','rate','arm','spd','rep'];S=Image.new('RGB',(7*78,5*76))
    for r,m in enumerate(ms):
        for c,u in enumerate(us):S.paste(pic(u,(m,),3,76,74,SC[u]*.86),(c*78,r*76))
    S.crop((0,0,6*78,5*76)).save('../out/partsheet.png',optimize=True)
    F=Image.new('RGB',(4*112,92));[F.paste(pic(u,(m,),0,110,92,2.9),(i*112,0)) for i,(u,m) in enumerate([('armpw','dmg'),('armham','rate'),('armjeth','arm'),('armpw','spd')])];F.save('../out/faults.png')
    BL=Image.new('RGB',(6*102,100));[BL.paste(pic('armck',m,t,100,100,2.55),(i*102,0)) for i,(t,m) in enumerate([(0,('bld','spd')),(1,()),(2,('bld',)),(3,('bld','spd')),(4,('bld','arm','spd')),(5,('bld','arm','rep'))])];BL.save('../out/conladder.png')
    BP=Image.new('RGB',(4*153,120));[BP.paste(pic('armck',(m,),3,96,96,2.5).resize((96,96)),(i*153,0)) for i,m in enumerate(KC)];BP=BP.crop((0,0,612,96));BP.save('../out/conparts.png')
    lad=[(0,('dmg','spd')),(1,()),(2,('dmg',)),(3,('dmg','arm')),(4,('dmg','arm','spd')),(5,('dmg','arm','rep'))]
    H=Image.new('RGB',(6*102,100));[H.paste(pic('armham',m,t,100,100,2.6),(i*102,0)) for i,(t,m) in enumerate(lad)];H.save('../out/ladder.png')
    TM=Image.new('RGB',(6*102,2*92))
    for c,u in enumerate(us):
        for r,(m,tt) in enumerate([((),1),(('arm','dmg','rep'),4)]):TM.paste(pic(u,m,tt,100,90,SC[u]*1.15,team=1),(c*102,r*92))
    TM.save('../out/teams.png')
    g=frame.crop((128,335,440,445));W=Image.new('RGB',(612,140));[W.paste(g,(x,y)) for x in range(0,612,312) for y in(0,110)]
    for i in range(10):
        for r,(u,m,tt) in enumerate([('armwar',('dmg','arm'),3),('armham',('arm','rate','spd'),4)]):s=field(u,m,tt,team=i);W.paste(s,(i*61+1,r*66+4),s)
    W.save('../out/teamwalk.png')
    g=frame.crop((128,335,440,445));W=Image.new('RGB',(612,70));[W.paste(g,(x,0)) for x in range(0,612,312)];D=ImageDraw.Draw(W)
    for i,(t,m) in enumerate(lad):
        cx=i*102+50;c={0:(176,92,48),1:(235,235,225)}.get(t,P.TRIM[t]);D.ellipse((cx-24,28,cx+24,54),outline=c,width=1);s=field('armham',m,t);W.paste(s,(cx-30,4),s)
    W.save('../out/walk.png')
