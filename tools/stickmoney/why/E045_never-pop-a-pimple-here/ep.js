const TITLE=['NEVER POP A','PIMPLE RIGHT HERE'],KEY=/never|pop|pimple|here|rarely|infection|brain|danger|triangle|veins|drain|eyes|vein|space|rare|warm|cloth|fingers/i;
const FX=540,FY=1010,FR=380,K1=FR/300,PX=FX-62*K1,PY=FY+95*K1;
const P=(lx,ly)=>[FX+lx*K1,FY+ly*K1];
function squeeze(u,k){finger(PX-70+30*k,PY+40,.35,420);finger(PX+70-30*k,PY+40,-.35,420)}
function brain(a=1){g.globalAlpha=a;const [bx,by]=P(0,-175);ell(bx,by,150*K1,80*K1,null,W,7);for(let i=-2;i<=2;i++)line([[bx+i*50*K1,by-60*K1],[bx+i*44*K1,by+60*K1]],5,W);g.globalAlpha=1}
function veinPath(){return [P(-62,95),P(-70,30),P(-70,-25),P(-40,-55),P(0,-65)]}
function drawPath(Q,k,w=14,col=G){const n=Q.length-1,m=k*n;const pts=[Q[0]];for(let i=1;i<=n;i++){if(i<=m)pts.push(Q[i]);else{const f=m-(i-1);if(f>0)pts.push([mix(Q[i-1][0],Q[i][0],f),mix(Q[i-1][1],Q[i][1],f)]);break}}if(pts.length>1)line(pts,w,col)}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
return[
[0,(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.16);const w=E(.75,.9,u);bigFace(FX,FY,FR,{pimple:1-.4*w,wince:w});squeeze(u,E(.1,.8,u));if(w>0)burst(110,PY-120,56,w,'!')},540,960)],
[()=>wd(0,4),(u,p)=>cam(p,1.45,1.52,()=>{bg();glow(540,900,900,.16);bigFace(FX,FY,FR,{pimple:.6,wince:1});squeeze(u,1)},PX+20,PY-170)],
[b(1),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.14);bigFace(FX,FY,FR,{xray:1,pimple:.7});brain(.8);
  const t0=wd(1,5)-b(1);for(let i=0;i<6;i++){const f=E(t0,t0+1.4,u-i*.12);if(f<=0)continue;const q=[mix(PX,FX,f),mix(PY,FY-175*K1,f)];circ(q[0]+S(i*7+u*6)*14,q[1],12,G,K,4)}
  if(u>wd(1,2)-b(1))at(540,520,0,E(wd(1,2)-b(1),wd(1,2)-b(1)+.2,u),()=>txt('RARELY',0,0,110,W,'Dela','center',24))})],
[()=>wd(1,5),(u,p)=>cam(p,1.3,1.38,()=>{bg();glow(540,900,900,.14);bigFace(FX,FY,FR,{xray:1,pimple:.7});brain(.8);
  for(let i=0;i<6;i++){const f=E(0,1.2,u-i*.1);if(f<=0)continue;const q=[mix(PX,FX,f),mix(PY,FY-175*K1,f)];circ(q[0]+S(i*7+u*6)*14,q[1],12,G,K,4)}
  at(540,560,0,1,()=>txt('INFECTION',0,0,64,G,'Dela','center',16))},540,960)],
[()=>wd(1,6),(u,p)=>cam(p,1.45,1.55,()=>{bg();glow(540,900,900,.14);bigFace(FX,FY,FR,{xray:1,pimple:.7});brain(1);
  for(let i=0;i<6;i++){const q=P(-40+i*16,-130+S(u*5+i)*10);circ(q[0],q[1],12,G,K,4)}
  at(540,610,0,E(.1,.3,u),()=>txt('BRAIN',0,0,80,G,'Dela','center',18))},540,820)],
[b(2),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.16);bigFace(FX,FY,FR,{tri:E(.2,.9,u),pimple:.7});
  if(u>wd(2,5)-b(2))at(540,470,0,E(wd(2,5)-b(2),wd(2,5)-b(2)+.2,u),()=>{fit('DANGER',0,-60,120,900,G);fit('TRIANGLE',0,60,120,900,G)})},540,960)],
[()=>wd(2,6),(u,p)=>cam(p,1.5,1.6,()=>{bg();glow(540,900,900,.16);bigFace(FX,FY,FR,{tri:1,pimple:.7})},FX,FY+40)],
[b(3),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.14);bigFace(FX,FY,FR,{xray:1,pimple:.7,tri:.4});brain(.6);const k=E(wd(3,3)-b(3),wd(3,8)-b(3)+.3,u);
  drawPath(veinPath(),k);drawPath(veinPath().map(q=>[2*FX-q[0],q[1]]),k);
  if(u>wd(3,3)-b(3))at(540,520,0,E(wd(3,3)-b(3),wd(3,3)-b(3)+.2,u),()=>txt('VEINS',0,0,120,G,'Dela','center',24))})],
[b(4),(u,p)=>cam(p,1.25,1.35,()=>{bg();glow(540,900,900,.14);bigFace(FX,FY,FR,{xray:1,pimple:.7});brain(1);drawPath(veinPath(),1);drawPath(veinPath().map(q=>[2*FX-q[0],q[1]]),1);
  const z=E(.2,.6,u),[sx,sy]=P(0,-70);ell(sx,sy,90*K1*z,34*K1*z,G,K,6);
  if(u>wd(4,8)-b(4))at(540,600,0,E(wd(4,8)-b(4),wd(4,8)-b(4)+.2,u),()=>txt('NEXT TO BRAIN',0,0,64,W,'Dela','center',16))},540,880)],
[b(5),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,900,900,.16);const t1=wd(5,5)-b(5),c=E(t1,t1+.3,u);bigFace(FX,FY,FR,{pimple:.7,happy:c>.5});
  if(c<=0)at(540,500,0,E(0,.25,u),()=>fit('VERY RARE',0,0,120,900,W));
  else{rr(PX-150,PY-80+(1-c)*300,240,150,30,D3,W,9);for(let i=0;i<3;i++)line([[PX-90+i*60,PY-110+(1-c)*300],[PX-80+i*60+S(u*5+i)*10,PY-170+(1-c)*300]],8,W);
   at(540,500,0,c,()=>fit('WARM CLOTH',0,0,120,900,G))}})],
]}
