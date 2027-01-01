const TITLE=['NEVER CROSS YOUR','LEGS LIKE THIS'],KEY=/never|cross|legs|rarely|pinch|nerve|foot|drops|drop|wraps|bone|knee|presses|flat|warning|tingling|top|uncross|pressure/i;
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;
return[
[0,(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.16);const w=E(.7,.85,u);sitter(430,1130,1.35,{drop:w,wince:w,press:w});if(w>0)burst(850,760,56,w,'!')},540,960)],
[()=>wd(0,3),(u,p)=>cam(p,1.3,1.38,()=>{bg();glow(540,1000,900,.16);sitter(430,1130,1.35,{drop:1,wince:1,press:1})},620,600)],
[b(1),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);const t0=wd(1,2)-b(1);legX(620,1060,.82,{wrap:1,press:E(0,.6,u)});
  if(u>t0)at(540,500,0,E(t0,t0+.2,u),()=>txt('RARELY',0,0,110,W,'Dela','center',24))})],
[()=>wd(1,5),(u,p)=>cam(p,1.35,1.45,()=>{bg();glow(540,1000,900,.14);legX(620,1060,.82,{wrap:1,press:1,flat:E(0,.5,u)});
  at(540,560,0,1,()=>txt('NERVE',0,0,80,G,'Dela','center',18))},540,900)],
[()=>wd(1,8),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);bigFoot(420,1250,1.1,{drop:E(0,.6,u)})},540,960)],
[b(2),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);const k=E(.1,.5,u);bigFoot(420,1250,1.1,{drop:1});
  line([[760,1300],[760,1020]],22,W);poly([[710,1040],[810,1040],[760,960]],W);if(k>0){g.globalAlpha=k;line([[680,1080],[840,1240]],22,G);line([[840,1080],[680,1240]],22,G);g.globalAlpha=1}
  if(u>wd(2,3)-b(2))at(540,520,0,E(wd(2,3)-b(2),wd(2,3)-b(2)+.2,u),()=>fit('FOOT DROP',0,0,120,900,G))})],
[b(3),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);const t1=wd(3,4)-b(3);legX(620,1060,.82,{wrap:E(t1,t1+1.2,u)});
  if(u>wd(3,8)-b(3))at(540,500,0,E(wd(3,8)-b(3),wd(3,8)-b(3)+.2,u),()=>txt('BELOW KNEE',0,0,90,W,'Dela','center',20))})],
[()=>wd(3,7),(u,p)=>cam(p,1.4,1.5,()=>{bg();glow(540,1000,900,.14);legX(620,1060,.82,{wrap:1})},560,830)],
[b(4),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.14);const t2=wd(4,3)-b(4),pr=E(t2-.2,t2+.5,u);legX(620,1060,.82,{wrap:1,press:pr,flat:E(t2+.3,t2+.9,u)});
  if(pr>.5)at(540,500,0,E(t2+.2,t2+.4,u),()=>txt('PRESSED',0,0,110,G,'Dela','center',24))})],
[b(5),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,1000,900,.16);const t3=wd(5,6)-b(5),c=E(t3,t3+.5,u);
  if(c<=0){bigFoot(420,1250,1.1,{drop:.2,tingle:E(wd(5,2)-b(5)-.2,wd(5,2)-b(5)+.2,u)});at(540,500,0,E(0,.25,u),()=>fit('TINGLING',0,0,120,900,G))}
  else{sitter(430,1230,1.35,{uncross:c,happy:c>.6});at(540,440,0,c,()=>fit('UNCROSS',0,0,130,900,W))}})],
]}
