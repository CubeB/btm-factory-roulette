from gui import *
def layered(f,name):
    d=ns.read(f);cnt=struct.unpack_from('<I',d,4)[0];out=[]
    for i in range(cnt):
        e=struct.unpack_from('<I',d,12+4*i)[0]
        if d[e+8:e+40].split(b'\0')[0].decode('latin-1')!=name:continue
        for k in range(struct.unpack_from('<H',d,e)[0]):
            at=struct.unpack_from('<I',d,e+40+8*k)[0];w,h,ox,oy=struct.unpack_from('<HHhh',d,at);n=struct.unpack_from('<H',d,at+10)[0];p=struct.unpack_from('<I',d,at+16)[0]
            if not n:out.append(im(sp.serve.pixels(d,at),d[at+8]));continue
            I=Image.new('RGBA',(w,h))
            for j in range(n):
                q=struct.unpack_from('<I',d,p+4*j)[0];sx,sy=struct.unpack_from('<hh',d,q+4);t=im(sp.serve.pixels(d,q),d[q+8]);I.paste(t,(ox-sx,oy-sy),t)
            out.append(I)
    return out
if __name__=='__main__':
    from PIL import ImageDraw
    S=Image.new('RGB',(1500,1000),(60,0,60));D=ImageDraw.Draw(S);x=y=0
    for n in 'ARMMOVE ARMSTOP ARMPATROL ARMDEFEND ARMATTACK ARMBLAST ARMRECLAIM ARMREPAIR ARMCAPTURE ARMLOAD ARMUNLOAD ARMSPECIAL ARMBUILD ARMORDERS ARMCLOAK ARMONOFF ARMMOVEORD ARMFIREORD CORSTOP CORBLAST'.split():
        L=layered('anims/commongui.gaf',n);print(n,[i.size for i in L])
        for k,i in enumerate(L[:4]):
            j=i.resize((i.width*4,i.height*4),0)
            if x+j.width>1495:x=0;y+=128
            S.paste(j,(x,y),j);D.text((x+2,y+j.height),f'{n}{k}',fill=(255,255,0));x+=j.width+6
    S.save('sheet.png')
