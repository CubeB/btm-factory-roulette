import sys,re
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../btm-xmas'))
from pathlib import Path
from xmas.gamedata import Namespace
ns=Namespace(Path.home()/'.rwe/Data')
def tdf(t):
    t=re.sub(r'//[^\n]*','',re.sub(r'/\*.*?\*/','',t,flags=re.S));root={};st=[root];name=None
    for m in re.finditer(r'\[([^\]]*)\]|([{}])|([^=;{}\[\]]+)=([^;]*);',t):
        if m[1] is not None: name=m[1].strip().lower()
        elif m[2]=='{': d=st[-1].get(name);d=d if isinstance(d,dict) else {};st[-1][name]=d;st.append(d)
        elif m[2]=='}':
            if len(st)>1: st.pop()
        else: st[-1][m[3].strip().lower()]=m[4].strip()
    return root
rd=lambda n:ns.read(n).decode('latin-1')
W={}
for f in ns.list('weapons'):
    if f.endswith('.tdf'):
        for k,v in tdf(rd('weapons/'+f)).items(): W.setdefault(k,v)
if __name__=='__main__':
    cb=tdf(rd('gamedata/sidedata.tdf'))['canbuild']
    for fac in ['armlab','armvp','armap','corlab']:
        ids=[cb[fac][k] for k in cb[fac]]; print(fac,ids)
        for u in ids:
            i=tdf(rd(f'units/{u}.fbi'))['unitinfo'];w=W.get(i.get('weapon1','').lower(),{})
            print('  ',u,i['name'],'|',i.get('description'),i['buildcostmetal'],i['buildcostenergy'],'hp',i['maxdamage'],'v',i.get('maxvelocity'),'w',i.get('weapon1'),w.get('damage',{}).get('default') if isinstance(w.get('damage'),dict) else w.get('damage'),w.get('reloadtime'),w.get('range'),'burst',w.get('burst'),i.get('objectname'))
    print(len(W),'weapons', len({v.get('id') for v in W.values()}),'ids'); print([n for n in ns.list('palettes')],[n for n in ns.list('textures')][:60])
