const TITLE=['NEVER TIP LIKE THIS','IN GERMANY'],KEY=/never|tip|awkward|meal|waiter|missing|number|total|money|say|sixteen|thirty|twenty|eighteen|card|round|euro|two|follow/i;
CUR={s:'€',n:'10'};
const TOUR={out:'tourist',flip:1,look:.4},SERV={out:'waiter',look:.4};
const low=f=>at(0,190,0,1,f);
function reader(x,y,s,t='€ ?',r=0){at(x,y,r,s,()=>{rr(-70,-120,140,240,24,D3,W,7);rr(-52,-100,104,70,10,W,K,5);fit(t,0,-64,40,92,K);for(let i=0;i<3;i++)for(let j=0;j<3;j++)rr(-46+i*34,-14+j*34,24,24,6,D4)})}
function coin(x,y,r,k=1){if(k>0)at(x,y,0,k,()=>{circ(0,0,r,G,GD,r*.12);circ(0,0,r*.72,null,GD,r*.06);txt('€',0,r*.04,r*.9,GD)})}
// table scene: waiter left holding the card reader, guest right; o.leave walks the guest off
function scene(u,k,o={}){room({win:820});table(560,1010,700);
 man(215,1230,1.25,{...SERV,eyes:k>.5?'wide':'happy',mouth:k>.5?'flat':'smile',brow:k>.5?-.3:null,aR:[110,40],bR:-1,top:e=>reader(e[0]+10,e[1]-60,.55,o.rt||'€')});
 const lx=o.leave?mix(900,1350,E(0,1,o.leave)):900;
 man(lx,1230,1.25,{...TOUR,eyes:o.eyes||'dot',mouth:o.mouth||'smile',...(o.leave>0?{walk:u*9,flip:0}:{}),aR:o.aR||[150,50],aL:[-46,150],top:o.top});
 if(o.cash!==0){bill(590,965,200,-.06,{sh:1});bill(620,955,200,.05,{sh:1})}}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;
return[
// 0 the guest drops cash on the table and turns to go; the waiter's face falls at ~0.8 s
[0,(u,p)=>cam(p,1.05,1.0,()=>low(()=>{scene(u,E(.6,.85,u),{leave:E(.4,1.8,u)*.25,aR:[mix(150,60,E(0,.4,u)),mix(50,110,E(0,.4,u))]})}),560,1000)],
[.85,(u,p)=>cam(p,1.42,1.5,()=>low(()=>{scene(u+.85,1,{leave:.25+E(0,1.5,u)*.2});txt('?',420,560,150,W,'Dela','center',24)}),260,560)],
// 1 awkward ... every meal
[b(1),(u,p)=>cam(p,1,1.06,()=>{bg();glow(500,900,850,.2);man(430,1820,2.35,{...SERV,nosh:1,eyes:'wide',mouth:'flat',brow:-.3,look:.5,aL:[-80,130],aR:[150,150],bR:-1,top:e=>reader(e[0]+40,e[1]-40,.8,'€')});desk();
  bill(820,1250,280,-.08,{sh:1});say(780,430,440,170,620,640,'AWKWARD',84,E(.6,.8,u))})],
[()=>wd(1,5),(u,p)=>cam(p,1.25,1.3,()=>low(()=>{scene(u+2,1,{leave:.5,eyes:'dot'});say(560,560,420,160,620,820,'AWKWARD',80,1)}),560,900)],
[()=>wd(1,10),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);const A=['DINNER','BRUNCH','DRINKS'];A.forEach((s,i)=>{const k=E(i*.15-.1,i*.15+.05,u),y=560+i*270;if(k>0)at(540,y,0,k,()=>{rr(-430,-105,860,210,36,D2,W,8);fit(s,-120,4,84,520);bill(260,0,180,-.06)})})})],
// 2 the waiter is still standing there ... what's missing
[b(2),(u,p)=>cam(p,1,1.06,()=>low(()=>{scene(u,1,{eyes:'wide',mouth:'flat',aR:[40,140]});const k=E(wd(2,6)-b(2),wd(2,6)-b(2)+.3,u);if(k>0)at(540,380,0,k,()=>txt('?',0,0,190,G,'Dela','center',26))}),560,900)],
// 3 reveal: you never said a number
[b(3),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,860,850,.2);man(650,1820,2.35,{...TOUR,nosh:1,flip:1,eyes:'wide',mouth:'flat',look:.2,aR:[60,130],aL:[-60,130]});desk();
  say(300,520,440,190,500,700,'€ ?',130,E(0,.2,u));at(540,330,0,E(.3,.5,u),()=>fit('SAY A NUMBER',0,0,110,900,G))})],
// 4 hand over the money and say the total
[b(4),(u,p)=>cam(p,1,1.05,()=>{low(()=>{room({win:820});table(560,1010,700);
  man(215,1230,1.25,{...SERV,eyes:'happy',mouth:'smile',aR:[110,40],bR:-1,top:e=>reader(e[0]+10,e[1]-60,.55,'€')});
  man(860,1230,1.25,{...TOUR,eyes:'happy',mouth:u*6%1<.5?'talk':'smile',aR:[170,10],top:e=>bill(e[0]+30,e[1]-10,170,.05,{mir:1})})});
  const k=E(W0(4,10)-b(4)-.1,W0(4,10)-b(4)+.15,u);if(k>0)say(740,520,460,170,800,760,'TOTAL + TIP',72,k)})],
// 5 16.30 -> hand 20, say 18
[b(5),(u,p)=>{const w=i=>W0(5,i)-b(5);cam(p,1,1.04,()=>{bg();glow(540,820,850,.18);
  const a=E(w(0)-.1,w(0)+.2,u);if(a>0)at(540,420,0,a,()=>{rr(-360,-90,720,180,30,W,K,8);txt('BILL',-215,6,60,K);txt('€16.30',110,6,84,K)});
  const c=E(w(6)-.1,w(6)+.2,u);if(c>0)bill(540,760,mix(200,420,c),-.04,{sh:1,cur:{s:'€',n:'20'}});
  const d=E(w(9)-.1,w(9)+.15,u);if(d>0)say(540,1120,520,220,380,1320,'“EIGHTEEN!”',90,d)})}],
// 6 card: say the total first
[b(6),(u,p)=>{const w=i=>W0(6,i)-b(6);cam(p,1,1.05,()=>{bg();glow(540,860,850,.2);reader(540,900,2.6,u>w(5)?'€18.00':'€ ?');
  at(540,350,0,E(w(3)-.1,w(3)+.15,u),()=>fit('SAY IT FIRST',0,0,100,900,G))})}],
// 7 round up a euro or two
[b(7),(u,p)=>cam(p,1,1.05,()=>{low(()=>{room({win:820});table(560,1010,700);
  man(215,1230,1.25,{...SERV,eyes:'happy',mouth:'grin',aR:[110,40],bR:-1,top:e=>reader(e[0]+10,e[1]-60,.55,'€')});
  man(900,1230,1.25,{...TOUR,eyes:'happy',mouth:'smile',aR:[150,50]});
  const c=E(W0(7,6)-b(7)-.1,W0(7,6)-b(7)+.25,u);coin(560,mix(700,955,c),46,c>0?1:0);coin(660,mix(640,955,c),46,c>0?1:0)});
  at(540,340,0,E(W0(7,3)-b(7)-.1,W0(7,3)-b(7)+.15,u),()=>fit('ROUND UP €1–2',0,0,100,900,G))})],
[b(8),(u,p)=>follow(u,p,['ITALY','GERMANY'])],
]}
