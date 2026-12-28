const TIERS=[
{n:'Scrap',c:'#c8703f',odds:22,p:.65,k:.75,pips:1},
{n:'Standard',c:'#f6f5ec',odds:34,p:1,k:1,pips:2},
{n:'Refined',c:'#62c84c',odds:24,p:1.25,k:1.1,pips:3},
{n:'Advanced',c:'#45a0ff',odds:13,p:1.6,k:1.25,pips:4},
{n:'Prototype',c:'#b966ff',odds:6,p:2.2,k:1.5,pips:5},
{n:'Legendary',c:'#ffb21e',odds:1,p:3.1,k:1.9,pips:6}];
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const norm=a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l]};
const mean=v=>[0,1,2].map(i=>v.reduce((s,p)=>s+p[i],0)/v.length);
const solid=(a,b,col,glow)=>{const n=a.length,f=[a,b];for(let i=0;i<n;i++){const j=(i+1)%n;f.push([a[i],a[j],b[j],b[i]])}return{f,c:mean(a.concat(b)),col,glow}};
const box=(x,y,z,w,d,h,col,tx=1,ty=1,oy=0,glow)=>{const q=(W,D,Z,o)=>[[x-W/2,y-D/2+o,Z],[x+W/2,y-D/2+o,Z],[x+W/2,y+D/2+o,Z],[x-W/2,y+D/2+o,Z]];return solid(q(w,d,z,0),q(w*tx,d*ty,z+h,oy),col,glow)};
const beam=(p,q,r1,r2,col,n=6,glow)=>{const a=norm(sub(q,p)),u=norm(cross(a,Math.abs(a[2])>.9?[1,0,0]:[0,0,1])),v=cross(a,u);const ring=(o,r)=>Array.from({length:n},(_,i)=>{const t=(i+.5)/n*Math.PI*2,c=Math.cos(t)*r,s=Math.sin(t)*r;return[0,1,2].map(k=>o[k]+u[k]*c+v[k]*s)});return solid(ring(p,r1),ring(q,r2),col,glow)};
const shade=(hex,k)=>'#'+[1,3,5].map(i=>Math.min(255,Math.round(parseInt(hex.slice(i,i+2),16)*k)).toString(16).padStart(2,'0')).join('');
const EL=.62,CE=Math.cos(EL),SE=Math.sin(EL),LIGHT=norm([-.55,.3,.85]);
function draw(solids,yaw,S){const cy=Math.cos(yaw),sy=Math.sin(yaw),ro=p=>[p[0]*cy-p[1]*sy,p[0]*sy+p[1]*cy,p[2]];
 let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;const out=[];
 solids.map(s=>({s,c:ro(s.c)})).sort((a,b)=>(a.c[1]*CE+a.c[2]*SE)-(b.c[1]*CE+b.c[2]*SE)).forEach(({s,c})=>{
  s.f.forEach(f=>{const v=f.map(ro);let n=norm(cross(sub(v[1],v[0]),sub(v[2],v[0])));if(dot(n,sub(mean(v),c))<0)n=n.map(t=>-t);
   if(n[1]*CE+n[2]*SE<=.01)return;
   const d='M'+v.map(p=>{const X=p[0]*S,Y=(p[1]*SE-p[2]*CE)*S;x0=Math.min(x0,X);x1=Math.max(x1,X);y0=Math.min(y0,Y);y1=Math.max(y1,Y);return X.toFixed(1)+' '+Y.toFixed(1)}).join('L')+'Z';
   out.push({d,f:s.glow?s.col:shade(s.col,.42+.78*Math.max(0,dot(n,LIGHT)))})})});
 return{faces:out,all:out.map(f=>f.d).join(''),x0,y0,x1,y1}}
const METALS=['#a4aa9d','#8f988f','#b3ad98','#929ba6','#a79a88'],DK='#4b504c',TEAM='#2f6fd6',FOE='#cf3b30';
const pick=u=>{let x=u*100,i=0;while(i<5&&(x-=TIERS[i].odds)>=0)i++;return i};
const cone=(x,y,s)=>{const o=[beam([0,0,0],[0,0,.4],.12,.1,'#6b4a30',5),beam([0,0,.3],[0,0,1.2],.62,.2,'#4c7a3c',7),beam([0,0,.95],[0,0,1.9],.45,.02,'#5d8f45',7)];return at(o,x,y,.3,s)};
const rock=(x,y,s,a)=>at([box(0,0,0,1.5,1.1,.8,'#a58f70',.6,.6),box(.8,.4,0,.7,.7,.45,'#97825f',.6,.6)],x,y,a,s);
const at=(o,x,y,yaw,s)=>{const g=draw(o,yaw,s);return{t:`translate(${x} ${y})`,faces:g.faces,all:g.all,line:"none",rx:s*1.05,ry:s*.55,x,y}};
const LEV=[[-28,-12,2],[0,0,0],[8,20,1],[15,32,2],[28,50,3],[45,80,3]];
const MODS=[
{k:'dmg',n:'damage',w:['Feeble','','Keen','Vicious','Brutal','Merciless']},
{k:'arm',n:'armour',w:['Flimsy','','Sturdy','Armoured','Ironclad','Unbreakable']},
{k:'rate',n:'rate of fire',w:['Jammed','','Snappy','Rapid','Relentless','Unceasing']},
{k:'spd',n:'speed',w:['Limping','','Brisk','Swift','Blistering','Lightning']},
{k:'bld',n:'build speed',w:['Clumsy','','Handy','Skilled','Masterful','Tireless']},
{k:'rep',n:'self-repair',w:['','','Mending','Healing','Undying','Immortal']}];
const SPECIAL=['Grows stronger with every kill','Heals itself with every kill','Goes off like a bomb when it dies'];
function roll(id,tier,seed,force){const U=DATA.U[id],r=rng(seed*7919+13);for(let i=0;i<4;i++)r();const [lo,hi,n]=LEV[tier];
 const con=id=='armck',pool=MODS.map((m,i)=>i).filter(i=>{const k=MODS[i].k;return(tier||k!='rep')&&(con?k!='dmg'&&k!='rate':k!='bld')}),mods=[];for(let i=0;i<n;i++){const j=force?pool.indexOf(force[i]):r()*pool.length|0,m=MODS[pool.splice(j,1)[0]];let p=Math.round(lo+r()*(hi-lo));
  mods.push({m,p,v:m.k=='rep'?Math.max(1,Math.round(p/100*U.hp/45)):p})}
 mods.sort((a,b)=>Math.abs(b.p)-Math.abs(a.p));const g=k=>{const x=mods.find(q=>q.m.k==k);return x?x.p:0},rp=mods.find(q=>q.m.k=='rep');
 const lines=mods.map(q=>q.m.k=='rep'?(`Repairs ${q.v} health a second`):`${q.p>0?'+':'\u2212'}${Math.abs(q.p)}% ${q.m.n}`);if(tier==5)lines.push(con?['Repairs friends','Builds cheaper'][r()*2|0]:SPECIAL[r()*3|0]);if(tier==1)lines.push('No modifiers, exactly as in the original');
 return{id,seed,tier,base:U.n,name:(mods.length?mods[0].m.w[tier]+' ':'')+U.n,desc:U.d,metal:U.m,tn:TIERS[tier].n,col:TIERS[tier].c,lines:lines.map(t=>({t})),
  st:{dmg:U.dmg*(1+g('dmg')/100),re:U.re/(1+g('rate')/100),hp:U.hp*(1+g('arm')/100),spd:U.v*(1+g('spd')/100)*30,rep:rp?rp.v:0,bld:(U.b||0)*(1+g('bld')/100)},base2:con?'Constructor':U.n,con,...DATA.big[id]}}
const spr=(id,x,y,line)=>{const s=DATA.small[id];return{t:`translate(${x-s.w/2|0} ${y-s.h|0})`,faces:s.faces,all:s.all,line:line||'none',cx:s.w/2+4,cy:s.h-4,rx:s.w*.48,ry:s.w*.24,x,y}};
const land=()=>[cone(70,120,30),cone(118,92,24),cone(40,190,26),cone(905,650,32),cone(960,600,26),cone(985,690,28),rock(690,95,26,.4),rock(95,640,30,1)].map(o=>({...o,cx:6,cy:4}));
