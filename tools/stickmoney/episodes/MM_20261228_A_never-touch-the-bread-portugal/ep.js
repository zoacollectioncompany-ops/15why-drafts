const TITLE=['NEVER TOUCH THIS','IN PORTUGAL'],KEY=/never|bread|butter|olives|bill|couvert|free|euro|euros|five|two|three|pay|no|thanks|follow|touch/i;
CUR={s:'€',n:'5'};
const TOUR={out:'tourist',flip:1,look:.4},SERV={out:'server',hair:'short',look:.4};
// small couvert pieces
function loaf(x,y,s){at(x,y,0,s,()=>{ell(0,0,95,48,W,K,7);for(const k of[-40,0,40])line([[k-14,-26],[k+14,20]],7,D4)})}
function olives(x,y,s){at(x,y,0,s,()=>{ell(0,18,92,30,W,K,7);for(const[a,b]of[[-40,0],[0,-8],[40,2],[-18,-22],[22,-24]])ell(a,b,22,16,D3,K,5)})}
function butter(x,y,s){at(x,y,0,s,()=>{poly([[-62,-20],[50,-20],[66,22],[-46,22]],W,K,7);poly([[-62,-20],[-46,22],[-46,40],[-62,0]],D4,K,5)})}
function tag(x,y,s,t,k=1){if(k>0)at(x,y,-.06,s*k,()=>{const r=t.length>2?170:110;poly([[-30,-50],[r,-50],[r,50],[-30,50],[-70,0]],G,K,7);circ(-36,0,9,K);fit(t,(r-30)/2+10,4,56,r-10,K)})}
function coin(x,y,r,k=1){if(k>0)at(x,y,0,k,()=>{circ(0,0,r,G,GD,r*.12);circ(0,0,r*.72,null,GD,r*.06);txt('€',0,r*.04,r*.9,GD)})}
// tabletop close-up with the three pieces; e: eaten amount 0..1
function tabletop(o={}){bg();glow(540,820,850,.18);poly([[-100,1050],[1180,1050],[1180,2300],[-100,2300]],D3);line([[-100,1050],[1180,1050]],12);
 loaf(300,1170,1.9);olives(790,1160,1.6);butter(560,1300,1.5)}
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;
return[
// 0 the couvert on the table, hand reaching for the bread, a green price already on it
[0,(u,p)=>cam(p,1.04,1,()=>{tabletop();const k=E(0,.9,u);
  line([[1250,700],[mix(1000,420,k),mix(900,1110,k)]],28);circ(mix(1000,420,k),mix(900,1110,k),26,W);
  tag(250,930,1.3,'€1');tag(700,930,1.3,'€2–3')})],
// 1 they appear
[b(1),(u,p)=>cam(p,1,1.04,()=>{room({win:800});table(560,1070,640);
  man(260,1250,1.25,{...SERV,mouth:'smile',eyes:'happy',lean:.1,aR:[100,20],bR:-1,top:e=>loaf(e[0]+40,e[1]-10,.5)});
  man(860,1250,1.25,{...TOUR,mouth:'smile',eyes:'dot',aR:[90,90]});
  if(u>.35)olives(500,1015,.5);if(u>.55)butter(640,1015,.5);at(540,330,0,E(.2,.4,u),()=>txt("DIDN'T ORDER",0,0,88,W,'Dela','center',20))})],
[()=>W0(1,16),(u,p)=>cam(p,1,1.07,()=>{bg();glow(540,1000,850,.2);man(560,1880,2.3,{out:'tourist',nosh:1,look:-.2,eyes:'happy',mouth:u*6%1<.5?'talk':'grin',aR:[150,60],top:e=>loaf(e[0]+20,e[1]-20,.6)});desk();loaf(300,1280,.9);olives(800,1290,.9)})],
// 2 the bill
[b(2),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);poly([[-100,1130],[1180,1130],[1180,2300],[-100,2300]],D3);line([[-100,1130],[1180,1130]],12);
  const k=E(0,.3,u);at(560,mix(980,820,k),.04,1,()=>{const P=[[-210,-340],[210,-340],[210,340]];for(let i=0;i<=8;i++)P.push([210-i*52.5,340+(i%2?26:0)]);P.push([-210,340]);poly(P,W,K,8);txt('CONTA',0,-270,56,K);
   txt('COUVERT',-175,-150,38,K,'Dela','left');txt('€5',175,-150,48,GD,'Dela','right');for(let i=0;i<3;i++){line([[-165,-50+i*70],[10-i%2*50,-50+i*70]],12,D4);line([[90,-50+i*70],[165,-50+i*70]],12,D4)}line([[-170,190],[170,190]],7,K)})})],
// 3 not free
[b(3),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);say(540,620,820,300,300,880,'COUVERT',130,E(0,.25,u),'“koo-VEHR”');
  const k=E(W0(3,7)-b(3)-.1,W0(3,7)-b(3)+.2,u);if(k>0)at(540,1100,0,k,()=>{rr(-300,-100,600,200,40,W,K,8);txt('FREE',0,6,110,K);strike(0,0,520,E(.3,1,k),70)})})],
// 4 the prices
[b(4),(u,p)=>{const t=u,s=b(4),w=i=>W0(4,i)-s;cam(p,1,1.04,()=>{tabletop();
  tag(250,960,1.2,'€1',E(w(0)-.1,w(0)+.15,t));tag(770,1320,1.2,'€1',E(w(5)-.1,w(5)+.15,t));tag(700,930,1.2,'€2–3',E(w(7)-.1,w(7)+.15,t));
  const z=E(w(11)-.1,w(11)+.2,t);if(z>0){at(540,420,0,z,()=>txt('UP TO',0,-70,80,W,'Dela','center',18));bill(540,560,380,-.04,{sh:1,shine:(t-w(11))/2});at(540,710,0,z,()=>txt('€5',0,0,110,G,'Dela','center',20))}})}],
// 5 untouched = free
[b(5),(u,p)=>cam(p,1,1.05,()=>{room({win:800});table(560,1070,640);loaf(420,1012,.5);olives(560,1015,.5);butter(700,1012,.5);
  man(860,1250,1.25,{...TOUR,mouth:'smile',eyes:'dot',aR:[40,140],aL:[-40,140]});man(230,1250,1.2,{...SERV,mouth:'smile'});
  at(540,380,0,E(.45,.65,u),()=>{coin(-230,0,70);txt('= €0',60,6,110,G,'Dela','center',20)})})],
// 6 no thanks, it goes back
[b(6),(u,p)=>cam(p,1,1.05,()=>{room({win:800});table(560,1070,640);const k=E(1.3,2.3,u);
  man(860,1250,1.25,{...TOUR,mouth:'talk',eyes:'happy',aR:[165,10]});
  man(mix(320,-200,k),1250,1.2,{...SERV,flip:k>0?1:0,walk:k>0?u*9:null,mouth:'smile',eyes:'happy',aR:[130,-40],bR:-1,top:e=>{loaf(e[0]+20,e[1]-40,.45);olives(e[0]+20,e[1]-10,.4)}});
  say(760,500,520,170,840,700,'NO THANKS!',80,E(0,.15,u))})],
[b(7),(u,p)=>follow(u,p,['CHINA','PORTUGAL'])],
]}
