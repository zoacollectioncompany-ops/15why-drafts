const TITLE=['NEVER LICK A','METAL POLE'],KEY=/never|lick|metal|pole|winter|frozen|54|percent|tore|heat|fast|freezes|ice|glues|pull|warm|water/i;
// mouth position of man(x,y,s,{lean,look:1})
function mouth(x,y,s,l){const sh=[S(l)*170,-150-Math.cos(l)*170],hd=[sh[0]+S(l)*100,sh[1]-Math.cos(l)*100],r=l*.5,mx=30*Math.cos(r)-46*S(r),my=30*S(r)+46*Math.cos(r);return[x+s*(hd[0]+mx),y+s*(hd[1]+my)]}
const MX=380,MS=1.45,ML=.3,PX=700;
function street(u,o={}){bg();glow(560,700,900,.16);floor(1250,D1,D4);post(PX,560,1250);snow(u);
 const len=o.len??1,[mx,my]=mouth(MX,1250,MS,ML);
 man(MX,1250,MS,{lean:ML,look:1,eyes:o.eyes||'closed',mouth:len>0?'o':(o.mouth||'grin'),brow:o.brow,aR:o.aR||[60,130],aL:[-50,140]});
 if(len>0)tongueOut(mx-6,my+4,(PX-28-mx+6)*len,44);
 if(len>0&&o.ice)ice(PX-34,PX-24,my+4,1);return[mx,my]}
function close(u,o={}){bg();glow(540,900,900,.16);slab(540,1060,860,300,1);bigTongue(540,1060,580,180,o.lift||0,{cold:o.cold||0})}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
return[
[0,(u,p)=>cam(p,1,1.06,()=>street(u),560,760)],
[()=>wd(0,4),(u,p)=>cam(p,1.5,1.58,()=>street(u,{ice:1}),600,640)],
[b(1),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,800,900,.16);floor(1250,D1,D4);
  const k=E(wd(1,3)-b(1)-.2,wd(1,3)-b(1)+.4,u);slab(560,1000,700,200,1);snow(u,24,.35);
  line([[540,260],[540,1000-mix(260,0,k)-120]],26,W);rr(400,1000-mix(260,0,k)-140,280,30,10,D3,W,8);bigTongue(540,1000,360,110,mix(260,0,k));
  man(160,1250,1.05,{look:1,eyes:'dot',mouth:'flat',aR:[150,-40],bR:-1});
  if(u>wd(1,2)-b(1))txt('NORWAY',560,470,96,W,'Dela','center',24)})],
[()=>wd(1,4),(u,p)=>cam(p,1.35,1.45,()=>{bg();glow(540,800,900,.16);floor(1250,D1,D4);slab(560,1000,700,200,1);snow(u,24,.35);
  line([[540,260],[540,880]],26,W);rr(400,860,280,30,10,D3,W,8);bigTongue(540,1000,360,110,0)},540,900)],
[b(2),(u,p)=>cam(p,1,1.03,()=>{bg();glow(540,800,900,.14);
  at(540,560,0,E(0,.25,u),()=>txt('54%',0,0,250,G,'Dela','center',30));
  const tear=wd(2,9)-b(2);
  for(let i=0;i<10;i++){const x=180+(i%5)*180,y=i<5?920:1130,z=E(.1+i*.06,.3+i*.06,u);if(z<=0)continue;at(x,y,0,z,()=>{bigTongue(0,30,140,64);if(i<5&&u>.9+i*.12)line([[-50,-34],[-25,-12],[-5,-36],[15,-12],[40,-34]],9,W)})}})],
[()=>wd(2,9),(u,p)=>cam(p,1,1.05,()=>{close(u,{lift:E(0,.45,u)*210});const z=E(.05,.3,u);if(z>0){poly([[440,1062],[470,1030],[510,1046],[550,1026],[590,1044],[630,1062]],GL,K,6);at(540,1062-E(0,.45,u)*210-8,0,1,()=>line([[-100,0],[-70,-24],[-30,-6],[10,-28],[50,-8],[90,-26]],9,W))}})],
[b(3),(u,p)=>cam(p,1,1.05,()=>{const c=E(.2,1,p)*.45;close(u,{cold:c});for(let i=0;i<6;i++){const x=330+i*84;air([[x,990],[x,1060],[x+S(i)*40,1330]],5,T+i*.17,13,E(0,.3,u),.9)}
  if(u>wd(3,4)-b(3))at(540,520,0,E(wd(3,4)-b(3),wd(3,4)-b(3)+.2,u),()=>txt('HEAT',0,0,140,G,'Dela','center',26))})],
[b(4),(u,p)=>cam(p,1.02,1.1,()=>{const k=E(wd(4,2)-b(4),wd(4,2)-b(4)+.9,u),gl=E(wd(4,6)-b(4),wd(4,6)-b(4)+.15,u);
  close(u,{cold:.45,lift:gl*Math.abs(S(u*18))*7});ice(270,810,1060,k);
  if(k>.05)at(540,520,0,E(0,.3,k),()=>txt('ICE',0,0,150,W,'Dela','center',26))},540,1000)],
[b(5),(u,p)=>cam(p,1,1.04,()=>{const t0=b(5),pullT=wd(5,3)-t0,useT=wd(5,5)-t0,k=E(useT+.35,useT+1.1,u);
  const [mx,my]=street(u,{len:1-k,eyes:k>.6?'happy':'closed',mouth:'grin',aR:u>useT?[150,-130]:[60,130]});
  if(u>pullT&&u<useT){const z=E(pullT,pullT+.15,u);at(mx-20,my+190,0,z*.75,()=>{poly([[-120,0],[-40,-55],[-40,-22],[90,-22],[90,22],[-40,22],[-40,55]],D3,W,8);line([[-80,-70],[70,70]],34,K);line([[-80,70],[70,-70]],34,K);line([[-80,-70],[70,70]],20,G);line([[-80,70],[70,-70]],20,G)});txt("DON'T PULL",540,420,108,W,'Dela','center',26)}
  if(u>useT){const cx=PX+150,cy=my-170,pr=E(useT,useT+.25,u);at(cx,cy,-.9,1,()=>{poly([[-55,-75],[55,-75],[42,75],[-42,75]],D2,W,10);line([[55,-25],[90,-25],[90,25],[46,25]],12)});if(pr>0&&k<1){const lx=cx-75,ly=cy-20;line([[lx,ly],[lx-20,mix(ly,my+5,pr)]],14,W);for(let i=0;i<4;i++){const ph=(u*2+i/4)%1;circ(PX-30+S(i*5)*18,my+10+ph*120,8,W)}}txt('WARM WATER',540,420,108,G,'Dela','center',26)}})],
]}
