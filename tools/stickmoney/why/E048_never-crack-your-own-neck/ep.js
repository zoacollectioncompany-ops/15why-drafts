const TITLE=['NEVER CRACK YOUR','OWN NECK LIKE THIS'],KEY=/never|crack|neck|rarely|tear|artery|brain|pop|left|numb|arteries|holes|bones|twisting|stretches|already|tomorrow|scrolling|toilet/i;
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
return[
[0,(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.16);const tw=E(.15,.75,u),w=E(.7,.85,u);cracker(540,1180,1.3,{tw:tw,wince:w});if(w>0){burst(830,640,56,w,'!');glow(560,900,140*w,.3);circ(560,900,16*w,G,K,4)}},540,960)],
[()=>wd(0,4),(u,p)=>cam(p,1.35,1.42,()=>{bg();glow(540,1000,900,.16);cracker(540,1180,1.3,{tw:1,wince:1});glow(560,900,140,.3);circ(560,900,16,G,K,4)},540,620)],
[b(1),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);const t0=wd(1,4)-b(1);neckX(540,1190,1.1,{tw:E(0,.6,u)*(1-E(t0+.4,t0+.9,u)),tear:E(t0,t0+.3,u)});
  if(u>wd(1,2)-b(1))at(540,320,0,E(wd(1,2)-b(1),wd(1,2)-b(1)+.2,u),()=>fit('VERY RARELY',0,0,100,900,W))})],
[()=>wd(1,4),(u,p)=>cam(p,1.4,1.48,()=>{bg();glow(540,1000,900,.14);neckX(540,1190,1.1,{tear:E(0,.3,u)+.0001})},440,1080)],
[()=>wd(1,8),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);neckX(540,1190,1.1,{tear:1,clot:E(0,.6,u)});at(540,320,0,1,()=>fit('TO THE BRAIN',0,0,100,900,G))})],
[b(2),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.16);const t1=wd(2,4)-b(2),t2=wd(2,8)-b(2);cracker(540,1180,1.3,{tw:E(0,.3,u)*(1-E(t1,t1+.2,u))+E(t1,t1+.1,u)*.3,wince:u>t1,numb:E(t2-.2,t2+.4,u)});
  if(u>t1&&u<t2)burst(800,620,100,E(t1,t1+.15,u),'POP');if(u>t2)at(800,560,0,E(t2,t2+.2,u),()=>txt('NUMB',0,0,90,G,'Dela','center',20))})],
[()=>wd(2,8),(u,p)=>{cam(p,1.25,1.3,()=>{bg();glow(540,1000,900,.16);cracker(540,1180,1.3,{wince:1,numb:1})},660,1000);at(820,420,0,1,()=>txt('NUMB',0,0,90,G,'Dela','center',20))}],
[b(3),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);const t3=wd(3,3)-b(3);neckX(540,1190,1.1,{art:E(t3,t3+1.2,u)});
  if(u>wd(3,6)-b(3))at(540,320,0,E(wd(3,6)-b(3),wd(3,6)-b(3)+.2,u),()=>fit('THROUGH THE BONES',0,0,90,940,W))})],
[()=>wd(3,6),(u,p)=>cam(p,1.5,1.6,()=>{bg();glow(540,1000,900,.14);neckX(540,1190,1.1,{art:1})},440,1080)],
[b(4),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);const tw=S(u*5)*E(0,.3,u)*(1-E(wd(4,3)-b(4)-.2,wd(4,3)-b(4),u)),t4=wd(4,4)-b(4);neckX(540,1190,1.1,{tw:tw,tear:E(t4,t4+.3,u)});
  if(u<t4)at(540,320,0,E(0,.2,u),()=>fit('STRETCHED',0,0,110,900,W));else at(540,320,0,E(t4,t4+.2,u),()=>fit('ALREADY THERE',0,0,100,940,G))})],
[()=>wd(4,4),(u,p)=>{cam(p,1.35,1.42,()=>{bg();glow(540,1000,900,.14);neckX(540,1190,1.1,{tear:1})},440,1080)}],
[b(5),(u,p)=>cam(p,1,1.02,()=>tomorrow(u,['SCROLLING','ON THE TOILET']))],
[()=>wd(5,3),(u,p)=>cam(p,1.04,1.07,()=>tomorrow(1,['SCROLLING','ON THE TOILET']),540,900)],
]}
