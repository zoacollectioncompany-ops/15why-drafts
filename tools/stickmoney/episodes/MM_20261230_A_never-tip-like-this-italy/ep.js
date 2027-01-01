const TITLE=['NEVER TIP 20%','IN ITALY'],KEY=/never|tip|tipping|twenty|percent|overpay|dinner|bill|coperto|seat|euro|euros|two|four|plate|cutlery|napkin|required|skip|round|follow/i;
CUR={s:'€',n:'20'};
const TOUR={out:'tourist',flip:1,look:.4},SERV={out:'waiter',look:.4};
const low=f=>at(0,190,0,1,f);
function tray(x,y,s){at(x,y,0,s,()=>{ell(0,0,130,26,D4,W,7)})}
function pile(x,y,n,s=1){for(let i=0;i<n;i++)bill(x+(i%2?18:-14)+i*6,y-i*22,240*s,-.08+i*.05,{sh:1})}
function pct(x,y,z,k=1,col=G){if(k>0)at(x,y,-.05,k,()=>{rr(-z*1.2,-z*.62,z*2.4,z*1.24,z*.3,col,K,8);txt('20%',0,z*.06,z,K)})}
function fork(x,y,s){at(x,y,0,s,()=>{line([[0,0],[0,-190]],14);for(const k of[-22,-7,8,23])line([[k,-190],[k,-260]],8);line([[-24,-190],[24,-190]],12)})}
function knife(x,y,s){at(x,y,0,s,()=>{line([[0,0],[0,-150]],16);poly([[-14,-150],[14,-150],[14,-300],[-14,-270]],W,K,5)})}
function napkin(x,y,s){at(x,y,.06,s,()=>{poly([[-70,-130],[70,-130],[80,130],[-60,130]],W,K,7);line([[-40,-100],[45,100]],5,D4)})}
function receipt(x,y,s,hl){at(x,y,.03,s,()=>{const P=[[-230,-380],[230,-380],[230,380]];for(let i=0;i<=8;i++)P.push([230-i*57.5,380+(i%2?26:0)]);P.push([-230,380]);poly(P,W,K,8);txt('IL CONTO',0,-310,56,K);
 const R=[['PIZZA','€12'],['VINO','€6'],['? ? ? ×2','€6']];R.forEach((r,i)=>{const yy=-180+i*110;if(i==2&&hl>0){g.globalAlpha=hl;rr(-215,yy-44,430,88,14,GL);g.globalAlpha=1}txt(r[0],-195,yy,i==2?34:40,K,'Dela','left');txt(r[1],200,yy,40,i==2?GD:K,'Dela','right')});
 line([[-195,170],[195,170]],7,K);txt('TOTALE',-195,240,44,K,'Dela','left');txt('€24',195,240,50,K,'Dela','right')})}
function scene(u,k,o={}){room({win:820});table(560,1010,700);tray(600,975,1);
 man(215,1230,1.25,{...SERV,eyes:k>.5?'wide':'happy',mouth:k>.5?'o':'smile',brow:k>.5?.4:null,lean:-.06*k,aR:[70,120],aL:[-60,130]});
 man(900,1230,1.25,{...TOUR,eyes:o.eyes||'dot',mouth:o.mouth||'smile',aR:o.aR||[150,50],aL:[-46,150]});
 if(o.pile!==0)pile(600,955,o.n??4,.8)}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;
return[
// 0 a fat tip already going down on the tray; the waiter's smile turns to surprise at ~0.8 s
[0,(u,p)=>cam(p,1.05,1.0,()=>low(()=>{scene(u,E(.6,.85,u),{n:Math.min(4,2+Math.floor(u*4))});pct(600,690,70)}),560,1000)],
[.85,(u,p)=>cam(p,1.4,1.48,()=>low(()=>{scene(u+.85,1,{n:4});pct(600,690,70)}),240,560)],
// 1 overpay ... every dinner
[b(1),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,860,850,.2);pile(540,1000,6,1.3);const k=E(wd(1,1)-b(1),wd(1,1)-b(1)+.3,u);if(k>0)at(540,560,0,k,()=>fit('OVERPAY',0,0,150,900,W))})],
[()=>wd(1,3),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);const A=['PIZZA','PASTA','RISOTTO'];A.forEach((s,i)=>{const k=E(i*.15-.1,i*.15+.05,u),y=560+i*270;if(k>0)at(540,y,0,k,()=>{rr(-430,-105,860,210,36,D2,W,8);fit(s,-120,4,84,520);pct(280,0,52)})})})],
// 2 look at the bill: this line is not the tip either
[b(2),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);poly([[-100,1180],[1180,1180],[1180,2300],[-100,2300]],D3);line([[-100,1180],[1180,1180]],12);
  const k=E(0,.3,u);receipt(540,mix(1060,920,k),.9,E(wd(2,6)-b(2)-.1,wd(2,6)-b(2)+.2,u));
  const z=E(wd(2,6)-b(2),wd(2,6)-b(2)+.5,u);if(z>0){const x=mix(1100,840,z)+S(u*8)*10,y=1000;line([[x+150,y],[x,y]],34,G);poly([[x-10,y-50],[x-70,y],[x-10,y+50]],G)}
  const t=E(wd(2,9)-b(2)-.1,wd(2,9)-b(2)+.15,u);if(t>0)at(540,400,0,t,()=>{rr(-230,-95,460,190,40,W,K,8);txt('TIP?',0,6,110,K);strike(0,0,400,E(.4,1,t),60)})})],
// 3 reveal: coperto, a charge per seat
[b(3),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);say(540,600,840,300,300,860,'COPERTO',130,E(0,.25,u),'“koh-PAIR-toh”');
  const k=E(wd(3,5)-b(3)-.1,wd(3,5)-b(3)+.2,u);if(k>0)at(540,1080,0,k,()=>{for(const q of[-1,1])at(q*220,0,0,1,()=>{rr(-80,-170,160,150,24,D2,W,8);rr(-90,-30,180,46,14,D3,W,8);line([[-70,16],[-70,140]],14);line([[70,16],[70,140]],14)});txt('PER SEAT',0,240,90,G,'Dela','center',20)})})],
// 4 what it pays for
[b(4),(u,p)=>{const w=i=>W0(4,i)-b(4);cam(p,1,1.04,()=>{bg();glow(540,860,850,.18);poly([[-100,1050],[1180,1050],[1180,2300],[-100,2300]],D3);line([[-100,1050],[1180,1050]],12);
  const z=E(w(1)-.1,w(1)+.2,u);if(z>0)at(540,480,0,z,()=>{rr(-330,-110,660,220,50,G,K,8);txt('€2–4',0,8,130,K)});
  if(u>w(8))plate(540,1200,1.5);if(u>w(10)){fork(250,1310,1);knife(830,1310,1)}if(u>w(12))napkin(900,1250,.8)})}],
// 5 tipping not required, skip the 20%
[b(5),(u,p)=>cam(p,1,1.05,()=>{low(()=>{scene(u,0,{pile:0,mouth:'flat',eyes:'dot'})});at(540,350,0,E(.1,.3,u),()=>fit('TIP: NOT REQUIRED',0,0,92,940,W));
  const k=E(W0(5,7)-b(5)-.1,W0(5,7)-b(5)+.2,u);if(k>0){pct(600,850,90,k);strike(600,850,330,E(.3,1,k*1.2),55)}})],
// 6 great service: a euro or two each, or round up
[b(6),(u,p)=>cam(p,1,1.05,()=>{low(()=>{scene(u,0,{pile:0,eyes:'happy',mouth:'smile',aR:[150,50]});
  const c=E(W0(6,4)-b(6)-.1,W0(6,4)-b(6)+.25,u);for(let i=0;i<2;i++)if(c>0)at(560+i*80,mix(700,955,c),0,1,()=>{circ(0,0,46,G,GD,6);txt('€',0,2,44,GD)})});
  const r=E(W0(6,10)-b(6)-.1,W0(6,10)-b(6)+.2,u);at(540,340,0,E(0,.2,u),()=>fit(r>0?'OR ROUND UP':'€1–2 EACH',0,0,104,900,G));
  if(u>W0(6,9)-b(6))say(300,560,420,160,240,820,'GRAZIE!',80,E(W0(6,9)-b(6),W0(6,9)-b(6)+.2,u))})],
[b(7),(u,p)=>follow(u,p,['KOREA','ITALY'])],
]}
