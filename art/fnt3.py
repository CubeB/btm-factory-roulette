import struct,sys
from gui import ns
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
def make(src,name,out):
    d=ns.read(src);h,_=struct.unpack_from('<HH',d,0);U=100;g={'.notdef':TTGlyphPen(None).glyph()};adv={'.notdef':(500,0)};cm={}
    for c in range(32,127):
        o=struct.unpack_from('<H',d,4+2*c)[0]
        if not o:continue
        w=d[o];pen=TTGlyphPen(None);bit=0
        for y in range(h):
            x=0
            while x<w:
                f=lambda q:d[o+1+((y*w+q)>>3)]>>(7-((y*w+q)&7))&1
                if f(x):
                    e=x
                    while e<w and f(e):e+=1
                    a,b=(h-3-y)*U,(h-2-y)*U
                    pen.moveTo((x*U,a));pen.lineTo((x*U,b));pen.lineTo((e*U,b));pen.lineTo((e*U,a));pen.closePath();x=e
                else:x+=1
        n='g%d'%c;g[n]=pen.glyph();adv[n]=(w*U,0);cm[c]=n
    f=FontBuilder(h*U,isTTF=True);f.setupGlyphOrder(list(g));f.setupCharacterMap(cm);f.setupGlyf(g);f.setupHorizontalMetrics({k:(a,getattr(f.font['glyf'][k],'xMin',0) or 0) for k,(a,_) in adv.items()});f.setupHorizontalHeader(ascent=(h-2)*U,descent=-2*U);f.setupNameTable({'familyName':name,'styleName':'Regular'});f.setupOS2(sTypoAscender=(h-2)*U,sTypoDescender=-2*U,usWinAscent=(h-2)*U,usWinDescent=2*U);f.setupPost();f.font.flavor='woff2';f.save(out);print(name,h,len(cm))
make('fonts/console.fnt','Console','../out/console.woff2')
