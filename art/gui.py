import sys,io,struct
import sprites as sp
from PIL import Image
ns=sp.lib.game;P=[tuple(int(c) for c in x) for x in sp.pal]
gp=ns.read('palettes/guipal.pal');GP=[tuple(gp[4*i:4*i+3]) for i in range(256)]
def pcx(n):return Image.open(io.BytesIO(ns.read(n))).convert('RGB')
def gaf(n):
    d=ns.read(n);cnt=struct.unpack_from('<I',d,4)[0];out={}
    for i in range(cnt):
        e=struct.unpack_from('<I',d,12+4*i)[0];nf=struct.unpack_from('<H',d,e)[0];nm=d[e+8:e+40].split(b'\0')[0].decode('latin-1')
        fr=[]
        for k in range(nf):
            at=struct.unpack_from('<I',d,e+40+8*k)[0]
            try:g=sp.serve.pixels(d,at)
            except Exception:g=None
            fr.append((g,d[at+8]))
        out[nm]=fr
    return out
def im(g,key,pal=P):
    w,h,b=g;i=Image.new('RGBA',(w,h));i.putdata([(0,0,0,0) if c==key else pal[c]+(255,) for c in b[:w*h]]);return i
if __name__=='__main__':
    for f in ['anims/commongui.gaf','anims/armint.gaf']:
        G=gaf(f);print(f,{k:[(x[0][0],x[0][1]) if x[0] else None for x in v][:6] for k,v in G.items()})
    for b in ['armguibottile','armguisidetile','armguitoptile','igbuttons','buttons2','grommets','console','hattfont11']:print(b,pcx(f'bitmaps/{b}.pcx').size)
    print(ns.read('guis/armlab1.gui').decode('latin-1')[:2500])
