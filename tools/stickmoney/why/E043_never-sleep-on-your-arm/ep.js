const TITLE=['NEVER SLEEP ON','YOUR ARM LIKE THIS'],KEY=/never|asleep|arm|31|office|chair|wrist|lift|nerve|bone|pressed|hours|stops|signals|saturday|night|palsy|heals|weeks|months/i;
const CX=600,CY=1180,CS=1.25,TOP=[CX-150*CS,CY-330*CS];
function office(u,o={}){bg();glow(560,760,900,.15);floor(CY+230,D1,D4);
 rr(800,CY-260,260,30,10,D3,W,8);line([[830,CY-230],[830,CY+230]],14);line([[1030,CY-230],[1030,CY+230]],14);rr(860,CY-470,170,140,14,D2,W,9);line([[945,CY-330],[945,CY-262]],12);
 chair(CX,CY,CS);sleeper(CX,CY,CS,{nerve:o.nerve??1,press:o.press??(.7+.3*S(u*6)),z:o.z??1})}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
return[
[0,(u,p)=>cam(p,1,1.05,()=>office(u),560,900)],
[()=>wd(0,5),(u,p)=>cam(p,1.32,1.4,()=>office(u,{z:0}),TOP[0]+120,TOP[1]-20)],
[b(1),(u,p)=>cam(p,1.05,1.0,()=>{office(u,{press:0,nerve:0});const k=E(wd(1,2)-b(1),wd(1,2)-b(1)+.2,u);if(k>0)at(540,330,0,k,()=>txt('AGE 31',0,0,120,W,'Dela','center',24));
  if(u>wd(1,7)-b(1))txt('OFFICE CHAIR',540,460,84,G,'Dela','center',22)},540,880)],
[b(2),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.15);const tr=E(.15,.5,u)*(1-E(.6,.9,u));hand(780,960,1.25-.18*tr);
  if(tr>0)line([[860,1180],[860,1060-60*tr]],12,D4),poly([[835,1070-60*tr],[885,1070-60*tr],[860,1030-60*tr]],D4);
  at(540,520,0,E(0,.2,u),()=>txt('WRIST DROP',0,0,120,G,'Dela','center',26))})],
[b(3),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.15);const k=E(.2,1.6,u);armXray(90,990,960,k);
  if(u>wd(3,3)-b(3))at(540,560,0,E(wd(3,3)-b(3),wd(3,3)-b(3)+.2,u),()=>txt('NERVE',0,0,130,G,'Dela','center',26));
  if(u>wd(3,8)-b(3))txt('ARM BONE',540,1250,76,W,'Dela','center',20)})],
[()=>wd(3,7),(u,p)=>cam(p,1.5,1.6,()=>office(u,{z:0}),TOP[0]+60,TOP[1]+200)],
[b(4),(u,p)=>cam(p,1,1.03,()=>{bg();glow(540,900,900,.15);const pr=E(0,.5,u),P=armXray(90,990,960,1,{press:pr});signals(P,u,mix(1,.5,E(.6,1.4,u)));
  if(u>wd(4,4)-b(4))at(540,520,0,E(wd(4,4)-b(4),wd(4,4)-b(4)+.2,u),()=>txt('HOURS',0,0,120,W,'Dela','center',24))})],
[()=>wd(4,6),(u,p)=>cam(p,1.2,1.3,()=>{bg();glow(540,900,900,.15);const P=armXray(90,990,960,1,{press:1});signals(P,u,.5);
  at(540,520,0,E(0,.2,u),()=>txt('NO SIGNAL',0,0,120,G,'Dela','center',24));const x=P[96][0],y=P[96][1];line([[x-40,y-40],[x+40,y+40]],16,W);line([[x-40,y+40],[x+40,y-40]],16,W)},540,900)],
[b(5),(u,p)=>cam(p,1,1.05,()=>{office(u,{press:0,nerve:.6});const k=E(0,.25,u);at(540,330,0,k,()=>{fit('SATURDAY NIGHT',0,-40,104,880,W);fit('PALSY',0,90,130,880,G)})},540,800)],
[()=>wd(5,0)+1.95,(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.16);const k=E(.4,2.2,u);hand(760,1000,mix(1.25,0,k));
  for(let i=0;i<4;i++){const z=E(.3+i*.35,.5+i*.35,u);if(z>0)at(200+i*150,640,0,z,()=>{rr(-55,-60,110,120,14,W,K,6);rr(-55,-60,110,30,10,G,K,6);txt(String(7*(i+1)),0,18,44,K,'Dela')})}
  fit(u<1.0?'WEEKS':'WEEKS TO MONTHS',540,480,u<1?120:96,900,G)})],
]}
