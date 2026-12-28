const TITLE=['NEVER PAY LIKE THIS','IN KOREA'],KEY=/never|pay|rude|every|day|money|missing|hand|hands|two|respect|right|left|arm|polite|follow/i;
CUR={s:'₩',n:'10000'};
const TOUR={out:'tourist',flip:1,look:.4},CASH={out:'server',hair:'short',look:.4};
// shop: counter with a till between cashier (left) and customer (right)
const low=f=>at(0,190,0,1,f);   // keeps heads under the two-line title
function shop(){room({win:820})}
function till(x,y,s){at(x,y,0,s,()=>{poly([[-90,0],[90,0],[70,-90],[-70,-90]],D3,W,8);rr(-52,-150,104,66,10,D2,W,7);for(let i=0;i<3;i++)for(let j=0;j<2;j++)rr(-48+i*36,-62+j*28,24,16,4,W)})}
function forearm(x,y,r,s,o={}){at(x,y,r,s,()=>{line([[0,0],[620,0]],78,K);line([[0,0],[620,0]],62,W);circ(0,0,52,W,K,7);for(const k of[-26,0,26])line([[-20,k],[-78,k*.9]],24,W);if(o.cuff)rr(330,-52,320,104,20,D3,W,8)})}
const face0=(k)=>({eyes:k>.5?'wide':'happy',mouth:k>.5?'sad':'smile',brow:k>.5?.45:null});
function pay(u,k,o={}){shop();
 man(235,1020,1.35,{...CASH,...face0(k),lean:-.1*k,aR:[mix(120,60,k),mix(10,95,k)],aL:[-60,120]});
 man(880,1020,1.35,{...TOUR,eyes:o.eyes||'dot',mouth:o.mouth||'smile',brow:o.brow,aR:[170,18],aL:o.aL||[-46,150]});
 bill(560,680+S(u*4)*4,300,-.05,{sh:1,shine:(u-.2)/.6});}
function counterFront(){rr(-60,1010,1300,60,14,D4,W,8);rr(-60,1066,1300,1500,0,D2,W,8);till(520,1010,.8)}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;
return[
// 0 the bill is already going over, one-handed; the smile drops at ~0.8 s
[0,(u,p)=>cam(p,1.06,1.0,()=>low(()=>{pay(u,E(.65,.85,u));counterFront()}),540,1000)],
// clean cut closer as the smile drops: the mistake is visible before anyone explains it
[.8,(u,p)=>cam(p,1.42,1.5,()=>low(()=>{pay(u+.8,1);counterFront()}),60,470)],
// 1 the cashier's face, then "you, every day"
[b(1),(u,p)=>cam(p,1,1.06,()=>{bg();glow(500,900,850,.2);man(430,1820,2.35,{...CASH,nosh:1,eyes:'wide',mouth:'sad',brow:.45,look:.5,aL:[-80,130],aR:[70,130]});desk();
  bill(880,1130,330,-.08,{mir:0,sh:1});say(760,560,400,170,640,760,'RUDE!',96,E(.25,.42,u))})],
[()=>wd(1,4),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);const A=['COFFEE','LUNCH','GROCERIES'];A.forEach((s,i)=>{const k=E(i*.22-.17,i*.22,u),y=560+i*270;if(k>0)at(540,y,0,k,()=>{rr(-430,-105,860,210,36,D2,W,8);fit(s,-120,4,84,520);line([[430,0],[290,0]],46,W);circ(290,0,30,W);bill(235,0,170,-.06)})})})],
// 2 not the money ... look closer
[b(2),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,820,850,.18);bill(540,800,640,-.04,{sh:1,shine:(u-.2)/.8});const k=E(.9,1.15,u);if(k>0)at(540,800,0,k,()=>{line([[-150,10],[-40,120],[190,-140]],64,K);line([[-150,10],[-40,120],[190,-140]],40,W)})})],
[()=>wd(2,7),(u,p)=>{const k=E(0,.9,u);cam(p,mix(1.0,1.1,k),mix(1.0,1.12,k),()=>low(()=>{pay(u,1,{eyes:'wide',mouth:'flat',look:0});counterFront();
  const x=mix(560,860,E(.7,1.5,u)),y=mix(700,820,E(.7,1.5,u));circ(x,y,170,null,K,44);circ(x,y,170,null,W,24);line([[x+122,y+122],[x+240,y+240]],50,K);line([[x+126,y+126],[x+236,y+236]],32,W);
  if(u>wd(2,10)-wd(2,7))txt('?',x,y-6,170,G,'Dela','center',26)}),640,900)}],
// 3 reveal
[b(3),(u,p)=>cam(p,1,1.06,()=>{low(()=>{pay(u,1,{eyes:'wide',mouth:'o',aL:[-36,mix(150,146,p)]});counterFront()});
  const k=E(.1,.35,u),y=S(u*7)*12;line([[985,730+y],[960,810+y]],30,G);poly([[908,795+y],[1005,822+y],[930,890+y]],G);at(560,360,0,k,()=>fit('YOUR OTHER HAND',0,0,96,940,W))},700,800)],
// 4 respect: two hands vs one
[b(4),(u,p)=>cam(p,1,1.05,()=>{low(()=>{shop();man(235,1020,1.35,{...CASH,eyes:'happy',mouth:'smile',lean:.08,aR:[110,20],aL:[90,45],bL:-1});
  man(880,1020,1.35,{...TOUR,eyes:'happy',mouth:'smile',lean:.1,aR:[165,5],aL:[150,88],bL:-1});bill(560,690,300,-.02,{sh:1});counterFront()});
  at(540,360,0,E(wd(4,4)-b(4),wd(4,4)-b(4)+.2,u),()=>fit('2 HANDS = RESPECT',0,0,100,940,G))})],
[()=>wd(4,8),(u,p)=>cam(p,1,1.06,()=>{low(()=>{pay(u,1);counterFront()});at(540,360,0,E(.1,.3,u),()=>fit("1 HAND = DON'T CARE",0,0,96,940,W))},420,800)],
// 5 holding a bag
[b(5),(u,p)=>cam(p,1,1.05,()=>{low(()=>{shop();man(560,1020,1.45,{out:'tourist',flip:1,eyes:'wide',brow:-1,mouth:'flat',look:.4,aR:[150,40],aL:[-60,150],top:(e,l)=>{bill(e[0]+30,e[1]-20,170,.05,{mir:1})}});
  counterFront();at(790,930,S(u*5)*.05,1.15,()=>{line([[-45,-70],[-30,-130],[30,-130],[45,-70]],12);rr(-85,-72,170,190,16,W,K,8);txt('BAG',0,30,56,K)})});at(540,340,0,E(.2,.4,u),()=>txt('?',0,0,190,G,'Dela','center',26))})],
// 6 the trick, close-up
[b(6),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,860,850,.2);bill(255,900,360,-.05,{sh:1});forearm(420,900,0,1.0,{});
  const k=E(wd(6,6)-b(6),wd(6,6)-b(6)+.45,u);if(k>0)at(mix(1250,800,k),mix(1330,985,k),-.9+PI*0,1,()=>{line([[0,0],[90,520]],78,K);line([[0,0],[90,520]],62,W);circ(0,0,50,W,K,7);for(const q of[-26,0,26])line([[q,-14],[q*.9,-74]],24,W)});
  txt('RIGHT',430,760,72,W,'Dela','center',20);if(k>.6)txt('LEFT',800,1230,72,G,'Dela','center',20)})],
// 7 counts as two
[b(7),(u,p)=>cam(p,1.02,1.08,()=>{low(()=>{shop();man(235,1020,1.35,{...CASH,eyes:'happy',mouth:'grin',aR:[110,20],aL:[-60,120]});
  man(880,1020,1.35,{...TOUR,eyes:'happy',mouth:'smile',aR:[165,20],aL:[78,34],bL:-1});bill(560,690,300,-.03,{sh:1});counterFront()});at(540,350,0,E(0,.2,u),()=>txt('= 2 HANDS',0,0,120,G,'Dela','center',24))})],
// 8 same money, polite
[b(8),(u,p)=>cam(p,1,1.06,()=>{bg();glow(500,900,850,.2);man(500,1820,2.35,{...CASH,nosh:1,eyes:'happy',mouth:'grin',nod:.12*S(u*5),aR:[130,30],bR:-1,aL:[-80,130],top:e=>bill(e[0]+20,e[1]-30,130,.1)});desk();say(780,480,460,170,640,680,'THANKS!',84,E(.5,.7,u))})],
[b(9),(u,p)=>follow(u,p,['PORTUGAL','KOREA'])],
]}
