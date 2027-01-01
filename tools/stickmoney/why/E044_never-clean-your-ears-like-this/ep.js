const TITLE=['NEVER CLEAN YOUR','EARS LIKE THIS'],KEY=/never|clean|ears|deeper|hurt|eardrum|34|kids|day|ER|swab|injuries|themselves|wax|slides|out|shoves|back|inside|alone/i;
const MX=470,MY=1330,MSC=1.55;
// man facing camera with a swab in his right ear; wince 0..1
function swabMan(u,w=0,o={}){const ex=MX+96*MSC,ey=MY-405*MSC,hx=MX+175*MSC,hy=MY-370*MSC,dep=o.dep??(6+4*S(u*9));
 man(MX,MY,MSC,{eyes:w>.5?'closed':'dot',mouth:w>.5?'o':'flat',look:.6,brow:w>.5?1:0,aR:[175,-65],bR:1,aL:[-52,140]});
 if(!o.noSwab){const a=Math.atan2(hy-ey,hx-ex);at(ex-dep,ey,a,1,()=>{line([[24,0],[Math.hypot(hx-ex,hy-ey)+60,0]],12*MSC*.7,W);ell(0,0,30,16,W,K,5)})}
 earSideMark(ex,ey,w)}
function earSideMark(ex,ey,w){at(ex-4,ey,0,MSC*.8,()=>{g.beginPath();g.ellipse(10,0,30,50,0,-PI/2,PI/2);g.strokeStyle=K;g.lineWidth=8;g.stroke()});circ(ex-6,ey+4,12,G,K,4);if(w>0){burst(ex+100,ey-120,62,w,'!')}}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
return[
[0,(u,p)=>cam(p,1.3,1.36,()=>{bg();glow(540,760,900,.16);floor(MY,D1,D4);swabMan(u,E(.75,.95,u))},600,850)],
[()=>wd(0,4),(u,p)=>cam(p,1.7,1.8,()=>{bg();glow(540,760,900,.16);floor(MY,D1,D4);swabMan(u,1)},MX+90*MSC,MY-400*MSC-130)],
[b(1),(u,p)=>cam(p,1.12,1.04,()=>{bg();glow(540,900,900,.14);const t0=wd(1,2)-b(1),k=E(t0,t0+.7,u),drum=wd(1,8)-b(1),bul=E(drum,drum+.25,u);
  earXray(200,860,980,{wax:mix(520,800,k),squash:k,swab:mix(300,700,k),bulge:bul});
  if(bul>0)at(540,560,0,E(drum,drum+.2,u),()=>txt('EARDRUM',0,0,120,G,'Dela','center',26));
  else if(u>t0)at(540,560,0,E(t0,t0+.2,u),()=>txt('DEEPER',0,0,120,W,'Dela','center',26))})],
[()=>wd(1,7),(u,p)=>cam(p,1.55,1.65,()=>{bg();glow(540,900,900,.14);const bul=E(.2,.45,u);
  earXray(200,860,980,{wax:800,squash:1,swab:700,bulge:bul});
  at(700,700,0,E(.15,.35,u),()=>txt('EARDRUM',0,0,62,G,'Dela','center',16))},700,900)],
[b(2),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.15);floor(1250,D1,D4);
  at(540,520,0,E(0,.25,u),()=>{txt('34',0,0,240,G,'Dela','center',30);txt('KIDS A DAY',0,170,90,W,'Dela','center',22)});
  for(let i=0;i<7;i++){const z=E(.2+i*.12,.45+i*.12,u);if(z>0)man(150+i*130,1250,.42*z,{eyes:'closed',mouth:'sad',aR:[60,-150],bR:1})}
  if(u>wd(2,9)-b(2)){rr(400,880,280,110,18,W,K,8);txt('ER',540,936,80,K,'Dela')}})],
[b(3),(u,p)=>cam(p,1.12,1.04,()=>{bg();glow(540,900,900,.14);const k=E(.3,1.6,u);earXray(200,860,980,{wax:mix(760,560,k),arrows:E(.6,1,u)});
  if(u>wd(3,4)-b(3))at(540,560,0,E(wd(3,4)-b(3),wd(3,4)-b(3)+.2,u),()=>fit('SELF-CLEANING',0,0,110,900,W))})],
[b(4),(u,p)=>cam(p,1.12,1.03,()=>{bg();glow(540,900,900,.14);const k=E(0,1.6,u);earXray(200,860,980,{wax:mix(560,180,k),arrows:1});
  if(u>.25)at(540,560,0,E(.25,.45,u),()=>txt('OUT',0,0,130,W,'Dela','center',26))})],
[()=>wd(4,7),(u,p)=>cam(p,1.12,1.05,()=>{bg();glow(540,900,900,.14);const k=E(.2,.9,u);earXray(200,860,980,{wax:mix(180,800,k),squash:k,swab:mix(-80,700,k),bulge:E(.8,1,u)});
  at(540,560,0,E(.1,.3,u),()=>txt('BACK IN',0,0,120,G,'Dela','center',26))})],
[b(5),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,760,900,.16);floor(MY,D1,D4);
  man(MX,MY,MSC,{eyes:'happy',mouth:'smile',look:.4,aR:[90,120],aL:[-52,140]});circ(MX+92*MSC,MY-416*MSC,12,G,K,4);
  const k=E(.1,.35,u);if(k>0)at(780,1120,0,k,()=>{swab(0,0,-.5,220);line([[-40,-150],[200,90]],28,K);line([[-40,90],[200,-150]],28,K);line([[-40,-150],[200,90]],16,G);line([[-40,90],[200,-150]],16,G)});
  at(540,500,0,E(.2,.4,u),()=>fit('LEAVE THE INSIDE',0,0,100,900,W))})],
]}
