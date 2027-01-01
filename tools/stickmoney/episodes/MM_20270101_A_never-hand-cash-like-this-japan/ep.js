const TITLE=['NEVER PAY LIKE THIS','IN JAPAN'],KEY=/never|cash|cashier|awkward|every|week|counter|something|tray|hand|hands|counts|see|change|touching|dropped|coins|follow/i;
CUR={s:'¥',n:'1000'};
const TOUR={out:'tourist',flip:1,look:.4},CASH={out:'server',hair:'short',look:.4};
const low=f=>at(0,190,0,1,f);
function shop(){room({win:820})}
function till(x,y,s){at(x,y,0,s,()=>{poly([[-90,0],[90,0],[70,-90],[-70,-90]],D3,W,8);rr(-52,-150,104,66,10,D2,W,7);for(let i=0;i<3;i++)for(let j=0;j<2;j++)rr(-48+i*36,-62+j*28,24,16,4,W)})}
function tray(x,y,s,hl){at(x,y,0,s,()=>{if(hl){g.globalAlpha=hl;ell(0,0,175,48,null,G,14);g.globalAlpha=1}ell(0,6,150,36,D2,W,8);ell(0,0,128,26,D3,null);line([[-128,0],[128,0]],2,D4)})}
function coin(x,y,r,k=1){if(k>0)at(x,y,0,k,()=>{circ(0,0,r,G,GD,r*.12);circ(0,0,r*.72,null,GD,r*.06);txt('¥',0,r*.04,r*.9,GD)})}
const face0=k=>({eyes:k>.5?'wide':'happy',mouth:k>.5?'flat':'smile',brow:k>.5?-.3:null});
function counterFront(tx=640){rr(-60,1010,1300,60,14,D4,W,8);rr(-60,1066,1300,1500,0,D2,W,8);till(330,1010,.8);tray(tx,1000,.7)}
// hand-to-hand pay: guest reaches over the tray with the note, cashier leans back
function pay(u,k,o={}){shop();
 man(235,1020,1.35,{...CASH,...face0(k),lean:-.14*k,aR:[mix(120,40,k),mix(10,120,k)],aL:[-60,120]});
 man(880,1020,1.35,{...TOUR,eyes:o.eyes||'dot',mouth:o.mouth||'smile',brow:o.brow,aR:[200,8],aL:[-46,150]});
 bill(470,690+S(u*4)*4,260,-.05,{sh:1})}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;
return[
// 0 the note goes straight for the cashier's hand; she leans away by ~0.8 s
[0,(u,p)=>cam(p,1.06,1.0,()=>low(()=>{pay(u,E(.6,.85,u));counterFront()}),540,1000)],
[.85,(u,p)=>cam(p,1.42,1.5,()=>low(()=>{pay(u+.85,1);counterFront()}),200,470)],
// 1 awkward, every week
[b(1),(u,p)=>cam(p,1,1.06,()=>{bg();glow(500,900,850,.2);man(430,1820,2.35,{...CASH,nosh:1,eyes:'wide',mouth:'flat',brow:-.3,lean:-.08,look:.5,aL:[-80,130],aR:[60,140]});desk();
  bill(880,1130,300,-.08,{sh:1});say(780,500,420,170,640,720,'UM...',96,E(.35,.55,u))})],
[()=>wd(1,6),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);const A=['COFFEE','LUNCH','GROCERIES'];A.forEach((s,i)=>{const k=E(i*.15-.1,i*.15+.05,u),y=560+i*270;if(k>0)at(540,y,0,k,()=>{rr(-430,-105,860,210,36,D2,W,8);fit(s,-120,4,84,520);bill(260,0,180,-.06)})})})],
// 2 look at the counter, something is sitting there
[b(2),(u,p)=>{const k=E(wd(2,4)-b(2),wd(2,4)-b(2)+.6,u);cam(p,mix(1,1.15,k),mix(1,1.2,k),()=>low(()=>{pay(u,1,{eyes:'wide',mouth:'flat',look:0});counterFront();
  if(k>0){circ(640,1000,mix(400,190,k),null,K,40);circ(640,1000,mix(400,190,k),null,W,22)}if(u>wd(2,8)-b(2))txt('?',640,780,150,G,'Dela','center',24)}),640,900)}],
// 3 reveal: a little tray
[b(3),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,880,850,.2);desk(1150);tray(540,1120,2.3,E(.1,.4,u));at(540,520,0,E(0,.25,u),()=>fit('THE TRAY',0,0,140,900,W))})],
// 4 cash goes in the tray, not the hand
[b(4),(u,p)=>{const w=i=>W0(4,i)-b(4),k=E(w(3),w(3)+.8,u);cam(p,1,1.05,()=>{low(()=>{shop();
  man(235,1020,1.35,{...CASH,eyes:'happy',mouth:'smile',aR:[60,130],aL:[-60,120]});
  man(880,1020,1.35,{...TOUR,eyes:'happy',mouth:'smile',aR:[mix(200,150,k),mix(8,110,k)],aL:[-46,150]});
  counterFront();bill(mix(470,640,k),mix(690,975,k),mix(260,200,k),-.05,{sh:1})});
  at(540,350,0,E(w(8)-.1,w(8)+.15,u),()=>fit(u>w(12)?'TRAY, NOT HAND':'IN THE TRAY',0,0,100,940,G))})}],
// 5 counted where both can see
[b(5),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,880,850,.2);desk(1150);tray(540,1120,2.3);const s=E(0,.5,u);
  bill(mix(540,400,s),1080,260,-.12,{sh:1});bill(mix(540,680,s),1090,260,.1,{sh:1});
  const e=E(W0(5,9)-b(5)-.1,W0(5,9)-b(5)+.2,u);if(e>0)at(540,560,0,e,()=>{for(const q of[-1,1]){ell(q*150,0,110,64,W,K,8);circ(q*150,0,40,K)}});at(540,330,0,E(.1,.3,u),()=>fit('COUNTED IN VIEW',0,0,96,940,W))})],
// 6 change back on the same tray
[b(6),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,880,850,.2);desk(1150);tray(540,1120,2.3);
  for(let i=0;i<3;i++){const k=E(W0(6,2)-b(6)+i*.12-.1,W0(6,2)-b(6)+i*.12+.2,u);coin(420+i*120,mix(700,1100,k),58,k>0?1:0)}
  at(540,350,0,E(W0(6,7)-b(6)-.1,W0(6,7)-b(6)+.15,u),()=>fit('SAME TRAY',0,0,120,900,G))})],
// 7 no touching, no dropped coins
[b(7),(u,p)=>{const w=i=>W0(7,i)-b(7);cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);
  const a=E(w(0)-.1,w(0)+.15,u);if(a>0)at(540,620,0,a,()=>{rr(-400,-100,800,200,40,W,K,8);txt('TOUCHING',0,6,100,K);strike(0,0,700,E(.3,1,a),60)});
  const c=E(w(3)-.1,w(3)+.15,u);if(c>0)at(540,1020,0,c,()=>{rr(-400,-100,800,200,40,W,K,8);txt('DROPPED',30,6,100,K);coin(-310,0,50);strike(0,0,700,E(.3,1,c),60)})})}],
[b(8),(u,p)=>follow(u,p,['GERMANY','JAPAN'])],
]}
