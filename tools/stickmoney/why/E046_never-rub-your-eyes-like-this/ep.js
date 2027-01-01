const TITLE=['NEVER RUB YOUR','EYES LIKE THIS'],KEY=/never|rub|eyes|thin|front|eye|keratoconus|dome|thins|bulges|cone|blur|glow|glasses|chronic|rubbing|risk|itchy|doctor/i;
const FX=540,FY=1010,FR=380,K1=FR/300;
const EY=[[FX-105*K1,FY-40*K1],[FX+105*K1,FY-40*K1]];
function rubbing(u,k=1){for(let j=0;j<2;j++){const [ex,ey]=EY[j],q=j?1:-1,ox=Math.cos(u*11+j)*26*k,oy=S(u*11+j)*20*k;fist(ex+ox,ey+oy+10,1,q*-.18)}}
function lights(u,b){const P=[[260,760],[520,640],[800,800],[380,1060],[700,1120],[560,880]];P.forEach(([x,y],i)=>{const r=26+S(u*2+i)*3;
 for(let k=4;k>0;k--){g.globalAlpha=.18*b;circ(x,y,r+k*30*b,k%2?G:W)}g.globalAlpha=1;circ(x,y,r,W);
 if(b>.3){g.globalAlpha=.6*b;for(let a=0;a<6;a++){const an=a*PI/3+.2;line([[x,y],[x+Math.cos(an)*120*b,y+S(an)*120*b]],5,W)}g.globalAlpha=1}})}
function glasses(x,y,s,a=1){g.globalAlpha=a;at(x,y,0,s,()=>{circ(-150,0,110,null,W,14);circ(150,0,110,null,W,14);line([[-40,-10],[40,-10]],14,W);line([[-260,-20],[-330,-60]],14,W);line([[260,-20],[330,-60]],14,W)});g.globalAlpha=1}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
return[
[0,(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.16);const w=E(.7,.85,u);bigFace(FX,FY,FR,{wince:w});rubbing(u,E(0,.3,u)+.3);if(w>0)burst(150,700,56,w,'!')},540,960)],
[()=>wd(0,3),(u,p)=>cam(p,1.4,1.5,()=>{bg();glow(540,900,900,.16);bigFace(FX,FY,FR,{wince:1});rubbing(u+.6,1)},FX,FY-90)],
[b(1),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,900,900,.14);const t0=wd(1,4)-b(1),k=E(t0,t0+1.2,u);eyeSide(480,1000,260,{thin:k});
  const push=Math.max(0,S(u*9))*30;fist(860+push*-1,1000,1,-PI/2+.2);
  if(u>t0)at(540,560,0,E(t0,t0+.2,u),()=>txt('THINNER',0,0,110,G,'Dela','center',24))})],
[()=>wd(1,7),(u,p)=>cam(p,1.45,1.55,()=>{bg();glow(540,900,900,.14);eyeSide(480,1000,260,{thin:1});fist(860-Math.max(0,S(u*9))*30,1000,1,-PI/2+.2)},760,1000)],
[b(2),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.14);eyeSide(480,1020,260,{thin:1,cone:E(.3,1.2,u)*.25});
  if(u>wd(2,4)-b(2))at(540,520,0,E(wd(2,4)-b(2),wd(2,4)-b(2)+.2,u),()=>fit('KERATOCONUS',0,0,100,960,W))})],
[b(3),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,900,900,.14);const t1=wd(3,7)-b(3),c=.25+.75*E(t1-.6,t1+.9,u);eyeSide(440,1020,250,{thin:1,cone:c});
  if(u>wd(3,4)-b(3))at(540,500,0,E(wd(3,4)-b(3),wd(3,4)-b(3)+.2,u),()=>txt(c>.6?'CONE':'DOME',0,0,120,G,'Dela','center',24))})],
[()=>wd(3,10),(u,p)=>cam(p,1.4,1.5,()=>{bg();glow(540,900,900,.14);eyeSide(440,1020,250,{thin:1,cone:1})},700,1020)],
[b(4),(u,p)=>cam(p,1,1.04,()=>{bg();lights(u,E(.1,1.2,u));const gl=wd(4,6)-b(4);if(u>gl){const a=E(gl,gl+.25,u);glasses(540,1000,1.2,a);
  if(u>wd(4,7)-b(4)){const k=E(wd(4,7)-b(4),wd(4,7)-b(4)+.2,u);g.globalAlpha=k;line([[280,800],[800,1200]],26,G);line([[800,800],[280,1200]],26,G);g.globalAlpha=1}}
  if(u<gl)at(540,500,0,E(.2,.4,u),()=>txt('BLUR',0,0,120,W,'Dela','center',24))})],
[b(5),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.16);const t2=wd(5,6)-b(5),c=E(t2,t2+.3,u);
  if(c<=0){bigFace(FX,FY,FR,{wince:.6});rubbing(u,.7);at(540,500,0,E(wd(5,4)-b(5),wd(5,4)-b(5)+.2,u),()=>fit('KNOWN RISK',0,0,120,900,G))}
  else{bigFace(FX,FY,FR,{happy:1});at(540,500,0,c,()=>{fit('ASK AN',0,-60,110,900,W);fit('EYE DOCTOR',0,60,110,900,G)})}})],
]}
