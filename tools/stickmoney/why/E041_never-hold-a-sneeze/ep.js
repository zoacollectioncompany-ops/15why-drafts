const TITLE=['NEVER HOLD IN','A SNEEZE'],KEY=/never|sneeze|pop|blast|air|tore|throat|chest|rare|out$/i;
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;
return[
[0,(u,p)=>cam(p,1,1.07,()=>{bg();glow(540,800,850,.2);bust(540,760,1,{pres:mix(.75,1,p),lung:.9,cheek:1,pinch:1,eyes:'shut',mouth:'wavy',bulge:.3+.5*p,flow:1})})],
[b(1),(u,p)=>cam(p,1,1.05,()=>{room({win:830,lampY:200});const k=E(W0(1,3)-b(1)-.2,W0(1,3)-b(1)+.1,u);man(500,1250,1.6,{eyes:k>.5?'closed':'wide',mouth:k>.5?'flat':'o',look:0,nod:-.16*(1-k)*E(0,.6,u),aR:[mix(60,34,k),mix(120,-72,k)],bR:-1,aL:[-60,135],brow:k>.5?1:-1,top:e=>{if(k>.1){line([[8,-318],[88,-330],e],38,K);line([[8,-318],[88,-330],e],24);circ(e[0],e[1],22,W,K,8)}}});
  if(k<.5)txt('ah… ah…',800,400,84);})],
[()=>W0(1,7),(u,p)=>cam(p,1.04,1.12,()=>{bg();glow(540,800,850,.2);bust(540,760,1,{pres:E(0,.8,u),lung:.8,cheek:E(.1,.5,u),pinch:1,eyes:'shut',mouth:'flat',flow:1})})],
[b(2),(u,p)=>cam(p,1,1.05,()=>{const k=E(W0(2,4)-b(2),W0(2,4)-b(2)+.12,u);bg();glow(540,800,850,.2);bust(540,700,1.05,{pres:1,cheek:1-k,pinch:1-k*.35,eyes:k>.5?'wide':'shut',mouth:k>.5?'o':'wavy',bulge:k,leak:k*.28,lookY:1});burst(300,1010,190,k*(1+.04*S(u*9)),'POP!')})],
[b(3),(u,p)=>cam(p,1,1.05,()=>{room({win:850,lampY:200});const k=E(W0(3,5)-b(3)-.35,W0(3,5)-b(3)-.1,u);
  if(k>0){g.globalAlpha=.9;for(let i=0;i<60;i++){const q=((u*1.5+i/60)%1)*k,a=(i*.618%1-.5)*.8;circ(430+q*760*Math.cos(a),690+q*760*S(a),10+q*26,G)}g.globalAlpha=1}
  man(300,1250,1.55,{lean:mix(-.12,.3,k),eyes:'closed',mouth:k>.5?'grin':'o',look:1,aR:[mix(60,-30,k),130],aL:[-90,110]});
  if(k>.5)at(540,400,0,E(.5,1,k),()=>txt('BLAST OF AIR',0,0,104,W,'Dela','center',26))})],
[b(4),(u,p)=>cam(p,1,1.04,()=>{bg();glow(540,800,850,.2);bust(540,740,1,{pres:E(0,.6,u),cheek:.9,pinch:1,eyes:'shut',mouth:'flat',flow:1});const k=E(.25,.45,u);at(540,868,0,k,()=>{line([[-70,-70],[70,70]],50,K);line([[-70,70],[70,-70]],50,K);line([[-70,-70],[70,70]],28,G);line([[-70,70],[70,-70]],28,G)});txt('NO WAY OUT',540,360,100*Math.max(.01,k),W,'Dela','center',24)})],
[()=>W0(4,5),(u,p)=>cam(p,1.25,1.35,()=>{bg();glow(540,800,850,.2);bust(540,560,1.05,{pres:1,eyes:'wide',mouth:'o',lookY:1,bulge:1,leak:.05+.28*E(0,.5,u)})},540,850)],
[()=>W0(4,8),(u,p)=>cam(p,1.05,1.1,()=>{bg();glow(540,900,850,.2);bust(540,560,1.08,{pres:1,eyes:'wide',mouth:'wavy',lookY:1,brow:-1,bulge:1,leak:mix(.33,1,E(0,1.1,u))})})],
[b(5),(u,p)=>cam(p,1,1.05,()=>{room({win:850,lampY:200});const k=E(W0(5,5)-b(5)-.1,W0(5,5)-b(5)+.15,u);
  if(k>0)for(let i=0;i<44;i++){const q=((u*1.5+i/44)%1)*k,a=(i*.618%1-.5)*.8;circ(440+q*640*Math.cos(a),690+q*620*S(a),9+q*20,G)}
  man(320,1250,1.55,{lean:mix(0,.24,k),eyes:'happy',mouth:k>.5?'grin':'smile',look:.8,aR:[mix(60,-20,k),130],aL:[-80,120]});
  if(k<.5)txt('VERY RARE',540,360,110);else at(540,360,0,k,()=>txt('LET IT OUT',0,0,122,G,'Dela','center',26))})],
]}
