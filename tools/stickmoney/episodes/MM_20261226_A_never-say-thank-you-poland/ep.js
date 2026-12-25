const TITLE=['NEVER SAY THIS','IN POLAND'],KEY=/never|thank|thanks|90|200|110|zloty|tip|change|prosz|follow|keep/i;
CUR={s:'zł',n:'200'};
const TOUR={out:'tourist',flip:1,look:.4},SERV={out:'server',hair:'short',look:.4};
function mk(){const b=i=>L[i].s-.08,wd=(i,k)=>TM.words.filter(q=>q.line==i)[k].s-.06;W0=wd;
return[
// 0 bill already in both hands, the wrong word above it
[0,(u,p)=>cam(p,1.04,1,()=>{room();
  man(225,1250,1.2,{...SERV,mouth:'smile',aR:[165,30],aL:[-55,135]});
  man(870,1250,1.2,{...TOUR,eyes:'happy',mouth:'talk',aR:[165,20],aL:[-55,135]});
  bill(545,945+S(u*4)*5,370,-.05,{sh:1,shine:(u-.3)/.7});say(700,540,520,140,850,690,'THANK YOU!',68)})],
[()=>W0(0,4),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,880,850,.2);say(540,800,860,300,760,1180,'THANK YOU!',118);strike(540,800,820,E(.1,.4,u),150);bill(540,1160,420,-.06,{sh:1})})],
// 1 the bill for dinner
[b(1),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,820,850,.18);poly([[-100,1130],[1180,1130],[1180,2300],[-100,2300]],D3);line([[-100,1130],[1180,1130]],12);
  plate(210,1215,1);const k=E(0,.3,u);at(600,mix(980,800,k),.04,1,()=>{const P=[[-190,-330],[190,-330],[190,330]];for(let i=0;i<=8;i++)P.push([190-i*47.5,330+(i%2?26:0)]);P.push([-190,330]);poly(P,W,K,8);txt('RACHUNEK',0,-265,50,K);for(let i=0;i<4;i++){line([[-150,-180+i*70],[20-i%2*50,-180+i*70]],12,D4);line([[90,-180+i*70],[150,-180+i*70]],12,D4)}line([[-155,105],[155,105]],7,K);txt('90 zł',0,205,108,K)})})],
[()=>W0(1,4),(u,p)=>cam(p,1,1.06,()=>{room({win:800});const k=E(0,.5,u);
  man(260,1250,1.35,{...SERV,mouth:'smile',lookY:.4,aR:[150,60],aL:[-60,130]});man(870,1250,1.3,{...TOUR,mouth:'smile',aR:[mix(90,165,k),mix(110,50,k)]});
  bill(mix(760,570,k),mix(1000,935,k),330,.05,{sh:1});txt('200 zł',540,400,150,G,'Dela','center',20)})],
[()=>W0(1,8),(u,p)=>cam(p,1,1.08,()=>{bg();glow(540,1000,850,.2);man(560,1880,2.35,{out:'tourist',nosh:1,look:-.3,eyes:'happy',mouth:u>.5?'talk':'grin',nod:.1*S(u*5)});desk();say(330,520,460,170,480,690,'Thanks!',84,E(.45,.65,u))})],
// 2 he leaves with it
[b(2),(u,p)=>cam(p,1,1.04,()=>{room({win:500});
  man(mix(480,1000,p),1245,1.3,{...SERV,flip:0,walk:u*8,mouth:'smile',eyes:'happy',aR:[130,-40],bR:-1,top:e=>bill(e[0]+40,e[1]-46,230,.08+S(u*8)*.05)});
  man(210,1250,1.3,{out:'tourist',eyes:E(.5,.7,u)>.5?'wide':'happy',mouth:u>.6?'o':'smile',brow:u>.6?-1:null,look:.7,aR:[mix(60,165,E(.6,1,u)),mix(130,20,E(.6,1,u))]})})],
// 3 not a thief
[b(3),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,900,900,.16);man(450,1740,2.05,{...SERV,nosh:1,mouth:'talk',brow:-.5,look:.1,aL:[-150,-20],bL:1,aR:[130,40],bR:-1,top:e=>bill(e[0]+30,e[1]-30,190,.1)});desk()})],
[()=>W0(3,6),(u,p)=>cam(p,1,1.06,()=>{room({win:800});man(300,1250,1.35,{...SERV,eyes:'happy',mouth:'smile',aR:[150,20],bR:-1,top:e=>bill(e[0]+10,e[1]-40,210,-.1)});
  man(850,1250,1.3,{...TOUR,eyes:'wide',mouth:'flat',brow:-1,look:.1,aR:[mix(50,20,E(.2,.5,u)),mix(130,30,E(.2,.5,u))]});at(840,470,0,E(.35,.6,u),()=>txt('ME?',0,0,104))})],
// 4 what it means
[b(4),(u,p)=>cam(p,1,1.05,()=>{bg();glow(540,820,850,.18);say(540,640,820,270,300,900,'DZIĘKUJĘ',118,E(0,.25,u),'“thank you”');
  const k=E(W0(4,8)-b(4)-.1,W0(4,8)-b(4)+.2,u);if(k>0){txt('=',540,900,150);at(540,1100,0,k,()=>{rr(-440,-110,880,220,40,G,K,8);fit('KEEP THE CHANGE',0,6,82,800,K)})}})],
// 5 the maths
[b(5),(u,p)=>cam(p,1,1.05,()=>{room({win:540});const k=E(.7,1.2,u);man(250,1250,1.25,{...SERV,eyes:'happy',mouth:'grin',aR:[60,110]});man(850,1250,1.25,{...TOUR,eyes:k>.5?'wide':'dot',brow:k>.5?1:null,mouth:k>.5?'sad':'flat',tear:k>.9});
  g.globalAlpha=1-k;bill(550,960,360,-.04,{sh:1});g.globalAlpha=1;if(k>0){bill(mix(550,470,k),mix(960,930,k),300,-.12*k,{sh:1,cur:{s:'zł',n:'100'}});bill(mix(550,600,k),mix(960,1040,k),240,.1*k,{sh:1,cur:{s:'zł',n:'10'}})}
  txt('200 − 90',540,345,96,W,'Dela','center',20);const z=E(1.1,1.35,u);if(z>0)at(540,490,0,z,()=>txt('110 zł TIP',0,0,124,G,'Dela','center',24))})],
// 6 the right word
[b(6),(u,p)=>cam(p,1,1.06,()=>{bg();glow(540,1000,850,.2);man(560,1900,2.2,{out:'tourist',nosh:1,look:-.2,mouth:'talk',eyes:'dot'});desk();say(540,530,840,330,560,850,'PROSZĘ',150,E(.25,.45,u),'“PRO-sheh”')})],
[()=>W0(6,6),(u,p)=>cam(p,1,1.05,()=>{room({win:540});const k=E(.1,.8,u);man(250,1250,1.3,{...SERV,eyes:'happy',mouth:'smile',lean:.12*k,aR:[165,40]});man(860,1250,1.3,{...TOUR,eyes:k>.7?'happy':'dot',mouth:'grin',aR:[160,30],aL:[-60,130]});
  bill(mix(420,560,k),930,290,-.1,{sh:1,cur:{s:'zł',n:'100'}});bill(mix(440,585,k),1035,240,.08,{sh:1,cur:{s:'zł',n:'10'}});const z=E(.9,1.1,u);if(z>0)at(540,430,0,z,()=>txt('+110 zł',0,0,140,G,'Dela','center',24))})],
[b(7),(u,p)=>cam(p,1,1.05,()=>{room({win:250});man(250,1250,1.3,{...SERV,eyes:'happy',mouth:'grin',aR:[70,120]});man(850,1250,1.3,{...TOUR,eyes:'happy',mouth:'talk',nod:.12*E(.2,.5,u),aR:[90,60],top:e=>bill(e[0]+30,e[1]-30,170,.1,{mir:1,cur:{s:'zł',n:'100'}})});say(660,480,640,170,830,640,'THANK YOU!',84,E(0,.2,u))})],
[b(8),(u,p)=>follow(u,p,['JAPAN','POLAND'])],
]}
