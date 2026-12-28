import json,re,pathlib,sys
A=json.loads(pathlib.Path('assets.json').read_text())
g=pathlib.Path('gen2.js').read_text();g=g[:g.index('const rng=')].replace("'#c8703f'","'#d8743c'").replace("'#45a0ff'","'#3cd7ff'").replace("'#b966ff'","'#c46cff'").replace("'#62c84c'","'#62d84c'").replace("'#ffb21e'","'#ffbe1e'")+re.search(r'const rng=.*\n',g)[0]+re.search(r'const pick=.*\n',g)[0]+g[g.index('const LEV='):g.index('const spr=')]
g=g.replace("`Repairs ${q.v} health a second`","`+${q.v} repair/s`").replace("'No modifiers, exactly as in the original'","'No modifiers'").replace("Grows stronger with every kill","Ranks up fast").replace("Heals itself with every kill","Heals on kills").replace("Goes off like a bomb when it dies","Death blast").replace("'\\u2212'","'-'")
g=g.replace("tn:TIERS[tier].n,","tn:TIERS[tier].n,word:mods.length?mods[0].m.w[tier]:'',mk:mods.map(q=>q.m.k).sort().join(),").replace(",...DATA.big[id]","").replace("n:'rate of fire'","n:'fire rate'")
D=json.load(open('data.json'));D={'U':{k:v for k,v in D['U'].items() if v['f']=='lab'}};D['U']['armck']=dict(n='Construction KBot',d='Tech Level 1',m=120,hp=700,v=.8,dmg=0,re=1,f='con',b=80)
g="const DATA="+json.dumps(D,separators=(',',':'))+",CELL="+open('cells.json').read()+";\n"+g+"const cell=u=>CELL[(u.con?'c':'')+u.tier+'|'+u.mk];\n"
css=pathlib.Path('v4/css.html').read_text()
extra={'Ranks':'.grass{background:url(@grass.png@)}','Builder':'.conladder{background:url(@conladder.png@)}.conparts{background:url(@conparts.png@)}','Teams':'.teams{background:url(@teams.png@)}.teamwalk{background:url(@teamwalk.png@)}','Parts':'.sheet{background:url(@partsheet.png@)}','Looks':'.ladder{background:url(@ladder.png@)}.walk{background:url(@walk.png@)}.faults{background:url(@faults.png@)}'}
for f in ['Main','Parts','Looks','Words','Teams','Builder','Ranks']:
    title,t=pathlib.Path(f'v4/{f}.html').read_text().split('\n',1)
    c=css.replace('body{margin:0}','body{margin:0}'+extra.get(f,''))
    page=f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{title}</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>\n{c}</helmet>\n'+t.replace('/*GEN*/\n',g)+'\n</body>\n</html>\n'
    for d,fn in((pathlib.Path('../out/project'),lambda m:A[m[1]]),(pathlib.Path('../test'),lambda m:'../out/'+m[1])):
        (d/f'{f}.dc.html').write_text(re.sub(r'@([a-z]+\.(?:png|woff2))@',fn,page))
    print(f,len(page))
