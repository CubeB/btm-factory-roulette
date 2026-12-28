"""Turns the game's picture fonts into colour webfonts (COLR), one layer for each shade, so letters keep their own shading and edge."""
import struct,collections
from gui import ns,gaf,P
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR,buildCPAL
def make(src,family,out,U=100):
    d=ns.read(src);e=struct.unpack_from('<I',d,12)[0];fr=list(gaf(src).values())[0]
    yo=lambda c:struct.unpack_from('<h',d,struct.unpack_from('<I',d,e+40+8*c)[0]+6)[0]
    cap=fr[73][0][1];low=yo(73)-cap;em=cap+2;used=sorted({x for c in range(33,127) if fr[c][0] for x in fr[c][0][2] if x!=fr[c][1]});pi={c:i for i,c in enumerate(used)}
    g={'.notdef':TTGlyphPen(None).glyph()};adv={'.notdef':(500,0)};cm={};colr={}
    for c in range(32,127):
        if not fr[c][0]:continue
        (w,h,px),key=fr[c];top=yo(c)-low;n='g%d'%c;by=collections.defaultdict(list)
        for y in range(h):
            x=0
            while x<w:
                v=px[y*w+x];q=x
                while q<w and px[y*w+q]==v:q+=1
                if v!=key and c!=32:by[v].append((x,q,top-y))
                x=q
        def draw(rs):
            p=TTGlyphPen(None)
            for a,b,t in rs:p.moveTo((a*U,(t-1)*U));p.lineTo((a*U,t*U));p.lineTo((b*U,t*U));p.lineTo((b*U,(t-1)*U));p.closePath()
            return p.glyph()
        g[n]=draw([r for v in by.values() for r in v]);adv[n]=(w*U,0);cm[c]=n;L=[]
        for v,rs in by.items():
            k=f'{n}.{v}';g[k]=draw(rs);adv[k]=(w*U,0);L.append((k,pi[v]))
        if L:colr[n]=L
    f=FontBuilder(em*U,isTTF=True);f.setupGlyphOrder(list(g));f.setupCharacterMap(cm);f.setupGlyf(g);f.setupHorizontalMetrics({k:(a,getattr(f.font['glyf'][k],'xMin',0) or 0) for k,(a,_) in adv.items()});f.setupHorizontalHeader(ascent=cap*U,descent=-2*U)
    f.setupNameTable({'familyName':family,'styleName':'Regular'});f.setupOS2(sTypoAscender=cap*U,sTypoDescender=-2*U,usWinAscent=(cap+1)*U,usWinDescent=4*U);f.setupPost()
    f.font['COLR']=buildCOLR(colr,version=0);f.font['CPAL']=buildCPAL([[tuple(k/255 for k in P[c])+(1.,) for c in used]]);f.font.flavor='woff2';f.save(out)
    print(family,'em',em,'cap',cap,'shades',len(used),'glyphs',len(cm))
make('anims/hattfont12.gaf','Title','../out/title.woff2');make('anims/hattfont11.gaf','Label','../out/label.woff2')
